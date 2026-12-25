-- Valores de referência dos KPIs, calculados a partir do CORE.
-- O Power BI lê o MART. Como são caminhos diferentes, um erro na estrela
-- ou numa medida DAX aparece aqui como diferença.
--
-- Uso:  SELECT * FROM quality.kpis_core(2025, NULL, NULL, NULL);
-- NULL num filtro significa "todos". Um KPI vazio significa "não se aplica".
DROP VIEW IF EXISTS quality.v_kpis_referencia;
DROP FUNCTION IF EXISTS quality.kpis_core;
CREATE FUNCTION quality.kpis_core(p_ano int, p_local int, p_categoria int, p_canal int)
RETURNS TABLE (kpi text, valor numeric) LANGUAGE sql STABLE AS $$
WITH anos AS (        -- período pedido e período homólogo
    SELECT 'atual' AS periodo, make_date(COALESCE(p_ano, 2023), 1, 1) AS de, make_date(COALESCE(p_ano, 2025), 12, 31) AS ate
    UNION ALL
    SELECT 'anterior', make_date(p_ano - 1, 1, 1), make_date(p_ano - 1, 12, 31) WHERE p_ano > 2023
), vendas AS (
    SELECT a.periodo, v.id_venda, v.id_cliente, l.quantidade, l.valor_liquido, l.valor_bruto, l.custo_total, l.id_campanha
    FROM core.vendas_linhas l
    JOIN core.vendas v USING (id_venda)
    JOIN core.produtos p USING (id_produto)
    JOIN anos a ON v.data_venda BETWEEN a.de AND a.ate
    WHERE (p_local IS NULL OR v.id_local = p_local) AND (p_canal IS NULL OR v.id_canal = p_canal)
      AND (p_categoria IS NULL OR p.id_categoria = p_categoria)
), devol AS (
    SELECT a.periodo, v.id_cliente, d.valor_devolvido, d.custo_devolvido
    FROM core.devolucoes d
    JOIN core.vendas_linhas l USING (id_venda, num_linha)
    JOIN core.vendas v USING (id_venda)
    JOIN core.produtos p USING (id_produto)
    JOIN anos a ON d.data_devolucao BETWEEN a.de AND a.ate
    WHERE (p_local IS NULL OR v.id_local = p_local) AND (p_canal IS NULL OR v.id_canal = p_canal)
      AND (p_categoria IS NULL OR p.id_categoria = p_categoria)
), base AS (
    SELECT periodo,
           COALESCE(sum(valor_liquido), 0) - (SELECT COALESCE(sum(valor_devolvido), 0) FROM devol d WHERE d.periodo = v.periodo) AS receita,
           COALESCE(sum(custo_total), 0) - (SELECT COALESCE(sum(custo_devolvido), 0) FROM devol d WHERE d.periodo = v.periodo) AS cmv,
           sum(valor_liquido) AS receita_antes_dev, sum(valor_bruto) AS bruto, sum(quantidade) AS unidades,
           count(DISTINCT id_venda) AS encomendas, count(DISTINCT id_cliente) AS clientes,
           count(DISTINCT id_venda) FILTER (WHERE id_cliente IS NOT NULL) AS encomendas_id,
           sum(valor_liquido) FILTER (WHERE id_campanha IS NOT NULL) AS receita_atribuida,
           sum(valor_liquido - custo_total) FILTER (WHERE id_campanha IS NOT NULL) AS lucro_atribuido,
           sum(valor_liquido - custo_total) FILTER (WHERE id_cliente IS NOT NULL)
             - (SELECT COALESCE(sum(valor_devolvido - custo_devolvido), 0) FROM devol d
                WHERE d.periodo = v.periodo AND d.id_cliente IS NOT NULL) AS lucro_id
    FROM vendas v GROUP BY periodo
), atual AS (SELECT * FROM base WHERE periodo = 'atual'), anterior AS (SELECT * FROM base WHERE periodo = 'anterior'
), desp AS (         -- as despesas não existem por categoria nem por canal
    SELECT sum(d.valor) FILTER (WHERE t.grupo = 'Direta') AS diretas,
           sum(d.valor) FILTER (WHERE t.grupo = 'Central') AS centrais,
           sum(d.valor) FILTER (WHERE t.grupo = 'Imposto') AS imposto
    FROM core.despesas d JOIN core.tipos_despesa t USING (id_tipo_despesa) JOIN anos a ON a.periodo = 'atual' AND d.mes BETWEEN a.de AND a.ate
    WHERE (p_local IS NULL OR d.id_local = p_local) AND p_categoria IS NULL AND p_canal IS NULL
), camp AS (         -- os custos de campanha não existem por local nem por categoria
    SELECT sum(c.custo) AS custo
    FROM core.campanha_custos c JOIN anos a ON a.periodo = 'atual' AND c.mes BETWEEN a.de AND a.ate
    WHERE (p_canal IS NULL OR c.id_canal = p_canal) AND p_local IS NULL AND p_categoria IS NULL
), novos AS (        -- primeira compra de quem se registou desde 2023; só no total e por ano
    SELECT count(*) AS n
    FROM (SELECT v.id_cliente, min(v.data_venda) AS primeira FROM core.vendas v
          JOIN core.clientes c USING (id_cliente) WHERE c.data_registo >= DATE '2023-01-01' GROUP BY 1) x
    JOIN anos a ON a.periodo = 'atual' AND x.primeira BETWEEN a.de AND a.ate
    WHERE p_local IS NULL AND p_categoria IS NULL AND p_canal IS NULL
), ret AS (          -- clientes do ano anterior que voltaram a comprar
    SELECT count(*) FILTER (WHERE voltou)::numeric / NULLIF(count(*), 0) AS taxa
    FROM (SELECT x.id_cliente, EXISTS (SELECT 1 FROM vendas y WHERE y.periodo = 'atual' AND y.id_cliente = x.id_cliente) AS voltou
          FROM (SELECT DISTINCT id_cliente FROM vendas WHERE periodo = 'anterior' AND id_cliente IS NOT NULL) x) z
), stock AS (        -- média dos fins de mês; não se aplica por canal
    SELECT avg(valor) AS medio, count(*) AS meses, sum(rutura)::numeric / NULLIF(sum(observados), 0) AS taxa_rutura
    FROM (SELECT s.data_saldo, sum(s.quantidade_final * s.custo_unitario) AS valor, sum(s.dias_rutura) AS rutura,
                 sum(s.data_saldo - GREATEST(date_trunc('month', s.data_saldo)::date, p.data_lancamento) + 1) AS observados
          FROM core.saldos_stock s JOIN core.produtos p USING (id_produto)
          JOIN anos a ON a.periodo = 'atual' AND s.data_saldo BETWEEN a.de AND a.ate
          WHERE (p_local IS NULL OR s.id_local = p_local) AND (p_categoria IS NULL OR p.id_categoria = p_categoria)
            AND p_canal IS NULL
          GROUP BY s.data_saldo) m
), forn AS (
    SELECT avg(e.data_rececao - e.data_encomenda) AS prazo,
           count(*) FILTER (WHERE e.data_rececao <= e.data_prevista)::numeric / NULLIF(count(*), 0) AS a_tempo
    FROM core.encomendas e JOIN core.produtos p USING (id_produto)
    JOIN anos a ON a.periodo = 'atual' AND e.data_encomenda BETWEEN a.de AND a.ate
    WHERE e.data_rececao IS NOT NULL AND (p_local IS NULL OR e.id_local = p_local)
      AND (p_categoria IS NULL OR p.id_categoria = p_categoria) AND p_canal IS NULL
), orc AS (
    SELECT sum(o.receita_orcada) AS receita
    FROM core.orcamento o JOIN anos a ON a.periodo = 'atual' AND o.mes BETWEEN a.de AND a.ate
    WHERE (p_local IS NULL OR o.id_local = p_local) AND (p_categoria IS NULL OR o.id_categoria = p_categoria) AND p_canal IS NULL
), tudo AS (
    SELECT a.*, a.receita - a.cmv AS lucro_bruto, n.receita AS receita_ant, d.diretas, d.imposto, c.custo AS campanhas,
           -- despesas operacionais só com a empresa inteira: incluem custos centrais e campanhas
           CASE WHEN p_local IS NULL THEN d.diretas + d.centrais + c.custo END AS desp_op,
           no.n AS novos, r.taxa AS retencao, s.medio AS stock_medio, s.meses, s.taxa_rutura, f.prazo, f.a_tempo, o.receita AS orcada
    FROM atual a LEFT JOIN anterior n ON true CROSS JOIN desp d CROSS JOIN camp c CROSS JOIN novos no
    CROSS JOIN ret r CROSS JOIN stock s CROSS JOIN forn f CROSS JOIN orc o
)
SELECT k.kpi, k.valor::numeric FROM tudo t CROSS JOIN LATERAL (VALUES
    ('Receita líquida', t.receita),
    ('Custo das vendas', t.cmv),
    ('Lucro bruto', t.lucro_bruto),
    ('Margem bruta %', t.lucro_bruto / NULLIF(t.receita, 0)),
    ('Despesas operacionais', t.desp_op),
    ('Resultado operacional', t.lucro_bruto - t.desp_op),
    ('Lucro líquido', CASE WHEN p_local IS NULL THEN t.lucro_bruto - t.desp_op - t.imposto END),
    ('Margem líquida %', CASE WHEN p_local IS NULL THEN (t.lucro_bruto - t.desp_op - t.imposto) / NULLIF(t.receita, 0) END),
    ('Resultado direto', t.lucro_bruto - t.diretas),
    ('Retorno sobre custos %', CASE WHEN p_local IS NULL THEN (t.lucro_bruto - t.desp_op - t.imposto) / NULLIF(t.cmv + t.desp_op, 0) END),
    ('Crescimento receita %', (t.receita - t.receita_ant) / NULLIF(t.receita_ant, 0)),
    ('Unidades vendidas', t.unidades),
    ('Encomendas', t.encomendas),
    ('Ticket médio', t.receita / NULLIF(t.encomendas, 0)),
    ('Desconto médio %', (t.bruto - t.receita_antes_dev) / NULLIF(t.bruto, 0)),
    ('Taxa de devolução %', (t.receita_antes_dev - t.receita) / NULLIF(t.receita_antes_dev, 0)),
    ('Clientes ativos', t.clientes),
    ('Frequência', t.encomendas_id::numeric / NULLIF(t.clientes, 0)),
    ('Novos clientes', CASE WHEN p_local IS NULL AND p_categoria IS NULL AND p_canal IS NULL THEN t.novos END),
    ('Retenção %', t.retencao),
    ('CLV estimado', t.lucro_id / NULLIF(t.clientes, 0) / NULLIF(1 - t.retencao, 0)),
    ('Stock médio', t.stock_medio),
    ('Rotação de stock', t.cmv / NULLIF(t.stock_medio, 0) * 12 / t.meses),
    ('Cobertura dias', 365 / NULLIF(t.cmv / NULLIF(t.stock_medio, 0) * 12 / t.meses, 0)),
    ('GMROI', t.lucro_bruto / NULLIF(t.stock_medio, 0) * 12 / t.meses),
    ('Taxa de rutura %', t.taxa_rutura),
    ('Prazo médio de entrega', t.prazo),
    ('Entregas a tempo %', t.a_tempo),
    ('Investimento em campanhas', t.campanhas),
    ('Receita atribuída', t.receita_atribuida),
    ('ROAS', t.receita_atribuida / NULLIF(t.campanhas, 0)),
    ('ROI campanhas %', (t.lucro_atribuido - t.campanhas) / NULLIF(t.campanhas, 0)),
    ('Custo de aquisição', CASE WHEN p_canal IS NULL THEN t.campanhas / NULLIF(t.novos, 0) END),
    ('Receita orçada', t.orcada),
    ('Desvio orçamental', t.receita - t.orcada),
    ('Desvio orçamental %', (t.receita - t.orcada) / NULLIF(t.orcada, 0)),
    ('Cumprimento do objetivo %', t.receita / NULLIF(t.orcada, 0))
) AS k(kpi, valor)
$$;

-- Contextos em que cada KPI é comparado com o Power BI
CREATE OR REPLACE VIEW quality.v_kpis_referencia AS
SELECT c.contexto, k.kpi, k.valor
FROM (VALUES ('Total', NULL::int, NULL::int, NULL::int, NULL::int),
             ('2025', 2025, NULL, NULL, NULL),
             ('2024', 2024, NULL, NULL, NULL),
             ('2025 + Setúbal', 2025, 5, NULL, NULL),
             ('2025 + Casa e Cozinha', 2025, NULL, 1, NULL),
             ('2024 + Online (canal)', 2024, NULL, NULL, 2)) AS c(contexto, ano, id_local, id_categoria, id_canal)
CROSS JOIN LATERAL quality.kpis_core(c.ano, c.id_local, c.id_categoria, c.id_canal) k;
