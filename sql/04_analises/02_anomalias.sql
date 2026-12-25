-- Anomalias: valores muito longe do habitual. Não dizem a causa, só onde olhar.
-- Regra igual para tudo: distância à mediana, medida em desvios robustos (MAD x 1,4826).
-- Assinala-se acima de 3,5. A mediana e o MAD quase não mexem com os próprios valores estranhos,
-- ao contrário da média e do desvio-padrão.
DROP VIEW IF EXISTS mart.v_anomalias;
CREATE VIEW mart.v_anomalias AS
WITH loja AS (
    SELECT ano, (num_mes + 2) / 3 AS trimestre, local, sum(receita) AS receita
    FROM mart.v_resultado_mensal JOIN mart.dim_local USING (id_local) WHERE tipo_local = 'Loja' GROUP BY 1, 2, 3),
crescimento AS (
    SELECT a.ano, a.trimestre, a.local, 100 * (a.receita / b.receita - 1) AS pct
    FROM loja a JOIN loja b ON b.local = a.local AND b.trimestre = a.trimestre AND b.ano = a.ano - 1),
lojas_tipicas AS (
    SELECT ano, trimestre, percentile_cont(0.5) WITHIN GROUP (ORDER BY pct::float) AS pct FROM crescimento GROUP BY 1, 2),
categoria AS (
    SELECT ano, num_mes, id_categoria, 100 * sum(lucro_bruto) / sum(receita) AS margem FROM mart.v_resultado_mensal GROUP BY 1, 2, 3),
sinais AS (
    -- Crescimento de cada loja física num trimestre, menos o da loja típica (pontos percentuais)
    SELECT 'Receita de loja'::text AS sinal, c.local AS onde, c.ano, c.trimestre AS periodo, 'pp face à loja típica'::text AS unidade,
           c.pct::float - t.pct AS valor
    FROM crescimento c JOIN lojas_tipicas t USING (ano, trimestre)
    UNION ALL
    -- Margem bruta de cada categoria num mês, menos a do mesmo mês do ano anterior
    SELECT 'Margem de categoria', c.categoria, a.ano, a.num_mes, 'pp face ao ano anterior', (a.margem - b.margem)::float
    FROM categoria a JOIN categoria b ON b.id_categoria = a.id_categoria AND b.num_mes = a.num_mes AND b.ano = a.ano - 1
    JOIN mart.dim_categoria c ON c.id_categoria = a.id_categoria
    UNION ALL
    -- Atraso médio de cada fornecedor num trimestre, em percentagem do prazo acordado, para comparar prazos
    -- curtos com longos. Ficam de fora as encomendas dos últimos 60 dias: das mais recentes só se conhecem
    -- as que chegaram depressa, e isso faria todos parecerem pontuais.
    SELECT 'Atraso de fornecedor', f.fornecedor, d.ano, d.num_trimestre, '% do prazo acordado',
           100 * avg(r.prazo_real_dias::float / r.prazo_previsto_dias - 1)
    FROM mart.fct_rececoes r JOIN mart.dim_data d USING (data) JOIN mart.dim_fornecedor f USING (id_fornecedor)
    WHERE r.entregue = 1 AND r.data <= DATE '2025-10-31' GROUP BY 2, 3, 4 HAVING count(*) >= 30),
centro AS (SELECT sinal, percentile_cont(0.5) WITHIN GROUP (ORDER BY valor::float) AS mediana FROM sinais GROUP BY 1),
desvio AS (SELECT sinal, mediana, 1.4826 * percentile_cont(0.5) WITHIN GROUP (ORDER BY abs(valor::float - mediana)) AS mad
           FROM sinais JOIN centro USING (sinal) GROUP BY 1, 2)
SELECT sinal, onde, ano, periodo, unidade, round(valor::numeric, 1) AS valor, round(mediana::numeric, 1) AS habitual,
       round(((valor::float - mediana) / mad)::numeric, 1) AS distancia, abs((valor::float - mediana) / mad) > 3.5 AS anomalia
FROM sinais JOIN desvio USING (sinal);
