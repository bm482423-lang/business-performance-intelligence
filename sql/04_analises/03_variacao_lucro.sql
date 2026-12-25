-- Porque mudou o lucro bruto de 2024 para 2025? Decompõe a diferença, produto a produto.
-- Ordem fixa: quantidade, composição, preço, desconto, custo. A soma dá exatamente a diferença.
-- Outra ordem repartiria de forma um pouco diferente os efeitos que se cruzam.
CREATE OR REPLACE VIEW mart.v_variacao_produto AS
WITH v AS (
    SELECT id_produto,
           sum(quantidade) FILTER (WHERE ano = 2024)::numeric AS q0, sum(quantidade) FILTER (WHERE ano = 2025)::numeric AS q1,
           sum(valor_bruto) FILTER (WHERE ano = 2024) AS b0, sum(valor_bruto) FILTER (WHERE ano = 2025) AS b1,
           sum(valor_liquido) FILTER (WHERE ano = 2024) AS l0, sum(valor_liquido) FILTER (WHERE ano = 2025) AS l1,
           sum(custo_total) FILTER (WHERE ano = 2024) AS c0, sum(custo_total) FILTER (WHERE ano = 2025) AS c1
    FROM mart.fct_vendas JOIN mart.dim_data USING (data) WHERE ano >= 2024 GROUP BY 1),
t AS (SELECT sum(q1) / sum(q0) AS g FROM v WHERE q0 > 0 AND q1 > 0)
SELECT id_produto,
       CASE WHEN q0 > 0 AND q1 > 0 THEN q0 * (g - 1) * (l0 - c0) / q0 ELSE 0 END AS quantidade,
       CASE WHEN q0 > 0 AND q1 > 0 THEN (q1 - q0 * g) * (l0 - c0) / q0 ELSE 0 END AS composicao,
       CASE WHEN q0 > 0 AND q1 > 0 THEN q1 * (b1 / q1 - b0 / q0) * (l0 / b0) ELSE 0 END AS preco,
       CASE WHEN q0 > 0 AND q1 > 0 THEN b1 * (l1 / b1 - l0 / b0) ELSE 0 END AS desconto,
       CASE WHEN q0 > 0 AND q1 > 0 THEN -q1 * (c1 / q1 - c0 / q0) ELSE 0 END AS custo,
       CASE WHEN q0 > 0 AND q1 > 0 THEN 0 ELSE COALESCE(l1 - c1, 0) - COALESCE(l0 - c0, 0) END AS entradas_saidas
FROM v CROSS JOIN t;

CREATE OR REPLACE VIEW mart.v_variacao_lucro AS
WITH d AS (SELECT sum(valor_devolvido - custo_devolvido) FILTER (WHERE ano = 2024) AS d0,
                  sum(valor_devolvido - custo_devolvido) FILTER (WHERE ano = 2025) AS d1
           FROM mart.fct_devolucoes JOIN mart.dim_data USING (data)),
dr AS (SELECT a.*, b.diretas AS diretas0, b.centrais AS centrais0, b.campanhas AS campanhas0, b.irc AS irc0
       FROM mart.v_demonstracao_resultados a, mart.v_demonstracao_resultados b WHERE a.ano = 2025 AND b.ano = 2024),
p AS (SELECT sum(quantidade) AS quantidade, sum(composicao) AS composicao, sum(preco) AS preco, sum(desconto) AS desconto,
             sum(custo) AS custo, sum(entradas_saidas) AS entradas_saidas FROM mart.v_variacao_produto)
SELECT ordem, fator, round(efeito, 2) AS efeito
FROM p, d, dr, LATERAL (VALUES
    (1, 'Mais unidades vendidas', quantidade), (2, 'Composição das vendas', composicao), (3, 'Preço de tabela', preco),
    (4, 'Descontos', desconto), (5, 'Custo dos produtos', custo), (6, 'Produtos novos ou sem vendas', entradas_saidas),
    (7, 'Devoluções', d0 - d1), (8, 'Despesas das lojas e online', diretas0 - diretas), (9, 'Custos centrais', centrais0 - centrais),
    (10, 'Campanhas', campanhas0 - campanhas), (11, 'IRC estimado', irc0 - irc)) AS f (ordem, fator, efeito);
