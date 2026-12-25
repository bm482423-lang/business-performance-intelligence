-- Segmentos, como atributos das dimensões. São uma fotografia em 31/12/2025.

------------------------------------------------------------------ RFM (clientes)
-- R: dias desde a última compra. F: número de vendas. M: receita depois de devoluções.
-- Usa os três anos. Cada critério vale 1 a 5, por quintos. Clientes empatados têm a mesma nota,
-- o que não acontecia com ntile().
ALTER TABLE mart.dim_cliente
    ADD COLUMN segmento_rfm text NOT NULL DEFAULT 'Sem compras',
    ADD COLUMN dias_sem_comprar int, ADD COLUMN nota_r int, ADD COLUMN nota_f int, ADD COLUMN nota_m int;

WITH compras AS (
    SELECT id_cliente, DATE '2025-12-31' - max(data) AS dias, count(DISTINCT id_venda) AS vendas, sum(valor_liquido) AS valor
    FROM mart.fct_vendas WHERE id_cliente <> 0 GROUP BY 1),
devolvido AS (SELECT id_cliente, sum(valor_devolvido) AS valor FROM mart.fct_devolucoes GROUP BY 1),
notas AS (
    SELECT id_cliente, c.dias,
           LEAST(5, 1 + floor(5 * percent_rank() OVER (ORDER BY c.dias DESC)))::int AS r,
           LEAST(5, 1 + floor(5 * percent_rank() OVER (ORDER BY c.vendas)))::int AS f,
           LEAST(5, 1 + floor(5 * percent_rank() OVER (ORDER BY c.valor - COALESCE(d.valor, 0))))::int AS m
    FROM compras c LEFT JOIN devolvido d USING (id_cliente))
UPDATE mart.dim_cliente c
SET dias_sem_comprar = n.dias, nota_r = n.r, nota_f = n.f, nota_m = n.m,
    segmento_rfm = CASE
        WHEN n.r >= 4 AND n.f + n.m >= 8 THEN 'Melhores clientes'
        WHEN n.r >= 4 THEN 'Recentes, a desenvolver'
        WHEN n.r = 3 THEN 'Regulares'
        WHEN n.f + n.m >= 6 THEN 'Em risco'
        ELSE 'Inativos' END
FROM notas n WHERE n.id_cliente = c.id_cliente;
UPDATE mart.dim_cliente SET segmento_rfm = 'Não identificado' WHERE id_cliente = 0;

------------------------------------------------------------------ ABC (produtos)
-- Pela receita líquida de 2025. A: os que fazem os primeiros 80 %. B: até 95 %. C: os restantes.
-- O produto que passa o limite fica na classe de cima.
ALTER TABLE mart.dim_produto ADD COLUMN classe_abc text NOT NULL DEFAULT 'Sem vendas';

WITH receita AS (
    SELECT id_produto, sum(valor) AS valor FROM (
        SELECT id_produto, valor_liquido AS valor FROM mart.fct_vendas WHERE data >= DATE '2025-01-01'
        UNION ALL
        SELECT id_produto, -valor_devolvido FROM mart.fct_devolucoes WHERE data >= DATE '2025-01-01') x
    GROUP BY 1 HAVING sum(valor) > 0),
acumulado AS (
    SELECT id_produto, (sum(valor) OVER (ORDER BY valor DESC, id_produto) - valor) / sum(valor) OVER () AS antes FROM receita)
UPDATE mart.dim_produto p
SET classe_abc = CASE WHEN a.antes < 0.80 THEN 'A' WHEN a.antes < 0.95 THEN 'B' ELSE 'C' END
FROM acumulado a WHERE a.id_produto = p.id_produto;
