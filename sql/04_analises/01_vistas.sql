-- Consultas reutilizáveis, guardadas como vistas. Leem a estrela.
-- Exemplo:  SELECT * FROM mart.v_resultado_lojas WHERE ano = 2025 ORDER BY resultado_direto;

-- 1. Receita e lucro bruto por mês, local e categoria. Serve de base às outras.
CREATE OR REPLACE VIEW mart.v_resultado_mensal AS
SELECT d.ano, d.num_mes, x.id_local, x.id_categoria, sum(x.receita) AS receita, sum(x.custo) AS custo,
       sum(x.receita - x.custo) AS lucro_bruto
FROM (
    SELECT f.data, f.id_local, p.id_categoria, f.valor_liquido AS receita, f.custo_total AS custo
    FROM mart.fct_vendas f JOIN mart.dim_produto p USING (id_produto)
    UNION ALL
    SELECT f.data, f.id_local, p.id_categoria, -f.valor_devolvido, -f.custo_devolvido
    FROM mart.fct_devolucoes f JOIN mart.dim_produto p USING (id_produto)
) x JOIN mart.dim_data d USING (data)
GROUP BY 1, 2, 3, 4;

-- 2. Demonstração de resultados por ano
CREATE OR REPLACE VIEW mart.v_demonstracao_resultados AS
WITH r AS (SELECT ano, sum(receita) AS receita, sum(custo) AS custo FROM mart.v_resultado_mensal GROUP BY ano),
d AS (SELECT dd.ano, sum(valor) FILTER (WHERE grupo_despesa = 'Direta') AS diretas,
             sum(valor) FILTER (WHERE grupo_despesa = 'Central') AS centrais,
             sum(valor) FILTER (WHERE grupo_despesa = 'Imposto') AS irc
      FROM mart.fct_despesas f JOIN mart.dim_data dd USING (data) JOIN mart.dim_tipo_despesa USING (id_tipo_despesa) GROUP BY 1),
c AS (SELECT dd.ano, sum(custo) AS campanhas FROM mart.fct_campanha_custos JOIN mart.dim_data dd USING (data) GROUP BY 1)
SELECT ano, receita, custo AS custo_vendas, receita - custo AS lucro_bruto, diretas, centrais, campanhas,
       receita - custo - diretas - centrais - campanhas AS resultado_operacional, irc,
       receita - custo - diretas - centrais - campanhas - irc AS lucro_liquido,
       round(100 * (receita - custo) / receita, 1) AS margem_bruta_pct,
       round(100 * (receita - custo - diretas - centrais - campanhas - irc) / receita, 1) AS margem_liquida_pct
FROM r JOIN d USING (ano) JOIN c USING (ano);

-- 3. Resultado por local. Os custos centrais e as campanhas são repartidos pela
--    receita. É um critério de gestão, não um custo medido em cada loja.
CREATE OR REPLACE VIEW mart.v_resultado_lojas AS
WITH r AS (SELECT ano, id_local, sum(receita) AS receita, sum(lucro_bruto) AS lucro_bruto FROM mart.v_resultado_mensal GROUP BY 1, 2),
d AS (SELECT dd.ano, id_local, sum(valor) AS diretas FROM mart.fct_despesas JOIN mart.dim_data dd USING (data)
      JOIN mart.dim_tipo_despesa USING (id_tipo_despesa) WHERE grupo_despesa = 'Direta' GROUP BY 1, 2)
SELECT r.ano, l.local, r.receita, r.lucro_bruto, d.diretas, r.lucro_bruto - d.diretas AS resultado_direto,
       round((dr.centrais + dr.campanhas) * r.receita / dr.receita, 2) AS custos_repartidos,
       r.lucro_bruto - d.diretas - round((dr.centrais + dr.campanhas) * r.receita / dr.receita, 2) AS resultado_apos_reparticao
FROM r JOIN d USING (ano, id_local) JOIN mart.dim_local l USING (id_local) JOIN mart.v_demonstracao_resultados dr USING (ano);

-- 4. Desempenho por categoria, com o ano anterior ao lado
CREATE OR REPLACE VIEW mart.v_categorias AS
SELECT ano, c.categoria, sum(receita) AS receita, sum(lucro_bruto) AS lucro_bruto,
       round(100 * sum(lucro_bruto) / NULLIF(sum(receita), 0), 1) AS margem_pct,
       round(100 * (sum(receita) / lag(sum(receita)) OVER w - 1), 1) AS crescimento_pct,
       round(100 * sum(lucro_bruto) / NULLIF(sum(receita), 0) - lag(100 * sum(lucro_bruto) / NULLIF(sum(receita), 0)) OVER w, 1) AS variacao_margem_pp
FROM mart.v_resultado_mensal JOIN mart.dim_categoria c USING (id_categoria)
GROUP BY ano, c.categoria
WINDOW w AS (PARTITION BY c.categoria ORDER BY ano);

-- 5. Retorno das campanhas. Mostra atribuição, não prova de causa.
CREATE OR REPLACE VIEW mart.v_campanhas AS
SELECT c.campanha, v.receita AS receita_atribuida, v.lucro AS lucro_bruto_atribuido, k.custo AS investimento,
       round(v.receita / NULLIF(k.custo, 0), 2) AS roas, round(100 * (v.lucro - k.custo) / NULLIF(k.custo, 0), 1) AS roi_pct
FROM mart.dim_campanha c
JOIN (SELECT id_campanha, sum(valor_liquido) AS receita, sum(valor_liquido - custo_total) AS lucro FROM mart.fct_vendas GROUP BY 1) v USING (id_campanha)
JOIN (SELECT id_campanha, sum(custo) AS custo FROM mart.fct_campanha_custos GROUP BY 1) k USING (id_campanha);

-- 6. Fornecedores: prazos e pontualidade, só com encomendas já entregues
CREATE OR REPLACE VIEW mart.v_fornecedores AS
SELECT d.ano, f.fornecedor, count(*) AS entregas, round(avg(r.prazo_real_dias), 1) AS prazo_real,
       round(avg(r.prazo_previsto_dias), 1) AS prazo_previsto, round(100.0 * avg(r.a_tempo), 1) AS a_tempo_pct
FROM mart.fct_rececoes r JOIN mart.dim_data d USING (data) JOIN mart.dim_fornecedor f USING (id_fornecedor)
WHERE r.entregue = 1 GROUP BY 1, 2;
