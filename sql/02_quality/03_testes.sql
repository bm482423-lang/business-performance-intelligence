-- Testes depois da limpeza. Cada linha diz quantas falhas encontrou; tem de dar 0.
CREATE OR REPLACE VIEW quality.v_testes AS
WITH contagem AS (   -- linhas recebidas, aceites e rejeitadas
    SELECT 'vendas' AS tabela, (SELECT count(*) FROM staging.vendas) AS recebidas, (SELECT count(*) FROM core.vendas) AS aceites
    UNION ALL SELECT 'vendas_linhas', (SELECT count(*) FROM staging.vendas_linhas), (SELECT count(*) FROM core.vendas_linhas)
    UNION ALL SELECT 'devolucoes', (SELECT count(*) FROM staging.devolucoes), (SELECT count(*) FROM core.devolucoes)
    UNION ALL SELECT 'clientes', (SELECT count(*) FROM staging.clientes), (SELECT count(*) FROM core.clientes)
    UNION ALL SELECT 'produtos', (SELECT count(*) FROM staging.produtos), (SELECT count(*) FROM core.produtos)
    UNION ALL SELECT 'movimentos_stock', (SELECT count(*) FROM staging.movimentos_stock), (SELECT count(*) FROM core.movimentos_stock)
), rejeitadas AS (
    SELECT tabela, count(DISTINCT linha) AS n FROM quality.registo_erros WHERE gravidade = 'ERRO' GROUP BY tabela
), stock AS (        -- stock acumulado pelos movimentos, no fim de cada mês
    SELECT id_local, id_produto, mes,
           sum(entradas) OVER (PARTITION BY id_local, id_produto ORDER BY mes) AS calculado
    FROM (
        SELECT id_local, id_produto, mes, sum(quantidade) AS entradas
        FROM (
            SELECT id_local, id_produto, date_trunc('month', data_movimento)::date AS mes, quantidade
            FROM core.movimentos_stock
            UNION ALL   -- garante uma linha por mês, mesmo sem movimentos
            SELECT id_local, id_produto, date_trunc('month', data_saldo)::date, 0 FROM core.saldos_stock
        ) AS a
        GROUP BY id_local, id_produto, mes
    ) AS b
)
SELECT 'recebidas = aceites + rejeitadas' AS teste,
       (SELECT count(*) FROM contagem c LEFT JOIN rejeitadas r USING (tabela)
        WHERE c.recebidas <> c.aceites + COALESCE(r.n, 0)) AS falhas
UNION ALL
SELECT 'stock inicial + movimentos = stock final',
       (SELECT count(*) FROM core.saldos_stock s
        LEFT JOIN stock k ON k.id_local = s.id_local AND k.id_produto = s.id_produto
                         AND k.mes = date_trunc('month', s.data_saldo)::date
        WHERE k.calculado IS DISTINCT FROM s.quantidade_final)
UNION ALL
SELECT 'unidades vendidas = saídas de stock por venda',
       (SELECT count(*) FROM (
            SELECT v.id_local, l.id_produto, sum(l.quantidade) AS q
            FROM core.vendas_linhas l JOIN core.vendas v USING (id_venda) GROUP BY 1, 2) a
        FULL JOIN (
            SELECT id_local, id_produto, -sum(quantidade) AS q
            FROM core.movimentos_stock WHERE tipo = 'VENDA' GROUP BY 1, 2) b USING (id_local, id_produto)
        WHERE a.q IS DISTINCT FROM b.q)
UNION ALL
SELECT 'unidades devolvidas = entradas de stock por devolução',
       (SELECT count(*) FROM (SELECT (SELECT sum(quantidade) FROM core.devolucoes) AS a,
                                     (SELECT sum(quantidade) FROM core.movimentos_stock WHERE tipo = 'DEVOLUCAO') AS b) x
        WHERE a IS DISTINCT FROM b)
UNION ALL
SELECT 'devolvido nunca excede o vendido',
       (SELECT count(*) FROM (SELECT id_venda, num_linha, sum(quantidade) AS q FROM core.devolucoes GROUP BY 1, 2) d
        JOIN core.vendas_linhas l USING (id_venda, num_linha) WHERE d.q > l.quantidade)
UNION ALL
SELECT 'todas as vendas têm linhas',
       (SELECT count(*) FROM core.vendas v WHERE NOT EXISTS (SELECT 1 FROM core.vendas_linhas l WHERE l.id_venda = v.id_venda))
UNION ALL
SELECT 'canal coerente com o local',
       (SELECT count(*) FROM core.vendas v JOIN core.locais l USING (id_local)
        WHERE (l.tipo_local = 'Online') <> (v.id_canal = 2) OR l.tipo_local = 'Sede')
UNION ALL
SELECT 'cliente registado antes de comprar',
       (SELECT count(*) FROM core.vendas v JOIN core.clientes c USING (id_cliente) WHERE v.data_venda < c.data_registo);
