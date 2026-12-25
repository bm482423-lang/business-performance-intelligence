-- Consultas do estudo de caso (docs/ESTUDO_DE_CASO.md). Correr uma a uma no pgAdmin.

-- 1. Resultados de 2024 e 2025
SELECT * FROM mart.v_demonstracao_resultados WHERE ano >= 2024 ORDER BY ano;

-- 2. O que fez mudar o lucro líquido. A soma dá a diferença exata.
SELECT * FROM mart.v_variacao_lucro ORDER BY ordem;

-- 3. O efeito do custo e do desconto, por categoria
SELECT c.categoria, round(sum(v.custo)) AS custo, round(sum(v.desconto)) AS desconto, round(sum(v.preco)) AS preco
FROM mart.v_variacao_produto v JOIN mart.dim_produto p USING (id_produto) JOIN mart.dim_categoria c USING (id_categoria)
GROUP BY 1 ORDER BY 2;

-- 4. Descontos dados em campanhas
SELECT d.ano, c.campanha, round(sum(f.valor_desconto)) AS desconto, round(100 * sum(f.valor_desconto) / sum(f.valor_bruto), 1) AS desconto_pct
FROM mart.fct_vendas f JOIN mart.dim_data d USING (data) JOIN mart.dim_campanha c USING (id_campanha)
WHERE d.ano >= 2024 GROUP BY 1, 2 ORDER BY 1, 3 DESC;

-- 5. Retorno das campanhas de 2025
SELECT * FROM mart.v_campanhas WHERE campanha LIKE '%2025' ORDER BY roi_pct;

-- 6. Semana Louca (10/05 a 08/06): os mesmos dias em cada ano, antes de devoluções
SELECT d.ano, sum(f.quantidade) AS unidades, round(sum(f.valor_liquido)) AS receita, round(sum(f.valor_liquido - f.custo_total)) AS lucro_bruto
FROM mart.fct_vendas f JOIN mart.dim_data d USING (data)
WHERE d.num_mes * 100 + extract(day FROM d.data) BETWEEN 510 AND 608 GROUP BY 1 ORDER BY 1;

-- 7. Ritmo do ano antes da campanha: lucro bruto de janeiro a abril
SELECT d.ano, round(sum(f.valor_liquido - f.custo_total)) AS lucro_bruto
FROM mart.fct_vendas f JOIN mart.dim_data d USING (data) WHERE d.num_mes <= 4 GROUP BY 1 ORDER BY 1;

-- 8. Casa e Cozinha por ano
SELECT * FROM mart.v_categorias WHERE categoria = 'Casa e Cozinha' ORDER BY ano;

-- 9. Loja Setúbal por ano
SELECT * FROM mart.v_resultado_lojas WHERE local = 'Loja Setúbal' ORDER BY ano;

-- 10. Fornecedor 001: pontualidade e rutura dos seus produtos
SELECT * FROM mart.v_fornecedores WHERE fornecedor = 'Fornecedor 001' ORDER BY ano;
SELECT d.ano, p.fornecedor_habitual = 'Fornecedor 001' AS do_fornecedor_001, round(100.0 * sum(s.dias_rutura) / sum(s.dias_observados), 2) AS rutura_pct
FROM mart.fct_stock_mensal s JOIN mart.dim_data d USING (data) JOIN mart.dim_produto p USING (id_produto) GROUP BY 1, 2 ORDER BY 2, 1;

-- 11. Anomalias assinaladas
SELECT sinal, onde, ano, periodo, unidade, valor, distancia FROM mart.v_anomalias WHERE anomalia ORDER BY sinal, onde, ano, periodo;

-- 12. Segmentos RFM e classes ABC
SELECT c.segmento_rfm, count(DISTINCT c.id_cliente) AS clientes, round(sum(f.valor_liquido)) AS vendas_3_anos
FROM mart.dim_cliente c LEFT JOIN mart.fct_vendas f USING (id_cliente) GROUP BY 1 ORDER BY 3 DESC NULLS LAST;
SELECT p.classe_abc, count(DISTINCT p.id_produto) AS produtos, round(sum(s.valor_stock) / 12) AS stock_medio
FROM mart.dim_produto p JOIN mart.fct_stock_mensal s USING (id_produto) WHERE s.data >= DATE '2025-01-01' GROUP BY 1 ORDER BY 1;
