-- MART: esquema em estrela. É a única parte que o Power BI lê.
-- Dimensões = quem, o quê, onde, quando. Factos = o que aconteceu.
-- A chave 0 existe para "não se aplica" ou "não identificado", para nenhuma
-- linha de um facto ficar sem dimensão e desaparecer dos filtros.
DROP SCHEMA IF EXISTS mart CASCADE;
CREATE SCHEMA mart;

------------------------------------------------------------------ DIMENSÕES
CREATE TABLE mart.dim_data AS
SELECT d::date AS data,
       extract(year FROM d)::int AS ano,
       extract(quarter FROM d)::int AS num_trimestre,
       'T' || extract(quarter FROM d)::int AS trimestre,
       extract(month FROM d)::int AS num_mes,
       (ARRAY['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'])[extract(month FROM d)::int] AS mes,
       extract(year FROM d)::int * 100 + extract(month FROM d)::int AS num_ano_mes,       -- para ordenar
       (ARRAY['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'])[extract(month FROM d)::int]
           || ' ' || extract(year FROM d)::int AS ano_mes,
       extract(isodow FROM d)::int AS num_dia_semana,
       (ARRAY['Seg','Ter','Qua','Qui','Sex','Sáb','Dom'])[extract(isodow FROM d)::int] AS dia_semana
FROM generate_series(DATE '2023-01-01', DATE '2025-12-31', INTERVAL '1 day') AS d;
ALTER TABLE mart.dim_data ADD PRIMARY KEY (data);

CREATE TABLE mart.dim_categoria AS SELECT id_categoria, nome_categoria AS categoria, departamento FROM core.categorias;
ALTER TABLE mart.dim_categoria ADD PRIMARY KEY (id_categoria);

-- O fornecedor aparece aqui só como texto. A ligação a dim_fornecedor é feita
-- pelas receções; se também passasse por aqui, haveria dois caminhos.
CREATE TABLE mart.dim_produto AS
SELECT p.id_produto, p.nome_produto AS produto, p.id_categoria, f.nome_fornecedor AS fornecedor_habitual,
       p.preco_tabela, p.data_lancamento
FROM core.produtos p JOIN core.fornecedores f USING (id_fornecedor);
ALTER TABLE mart.dim_produto ADD PRIMARY KEY (id_produto),
    ADD FOREIGN KEY (id_categoria) REFERENCES mart.dim_categoria;

-- data_aquisicao: primeira compra de quem se registou a partir de 2023.
-- Quem já era cliente antes não conta como novo.
CREATE TABLE mart.dim_cliente AS
SELECT c.id_cliente, c.nome_cliente AS cliente, c.escalao_etario, c.distrito, k.nome_canal AS canal_aquisicao,
       c.data_registo, p.primeira AS data_primeira_compra,
       CASE WHEN c.data_registo >= DATE '2023-01-01' THEN p.primeira END AS data_aquisicao
FROM core.clientes c
JOIN core.canais k ON k.id_canal = c.id_canal_aquisicao
LEFT JOIN (SELECT id_cliente, min(data_venda) AS primeira FROM core.vendas GROUP BY id_cliente) p USING (id_cliente)
UNION ALL
SELECT 0, 'Não identificado', 'Não identificado', 'Não identificado', 'Não identificado', NULL, NULL, NULL;
ALTER TABLE mart.dim_cliente ADD PRIMARY KEY (id_cliente);

CREATE TABLE mart.dim_local AS SELECT id_local, nome_local AS local, tipo_local, cidade, regiao, area_m2 FROM core.locais;
ALTER TABLE mart.dim_local ADD PRIMARY KEY (id_local);
CREATE TABLE mart.dim_canal AS SELECT id_canal, nome_canal AS canal FROM core.canais;
ALTER TABLE mart.dim_canal ADD PRIMARY KEY (id_canal);
CREATE TABLE mart.dim_fornecedor AS
SELECT id_fornecedor, nome_fornecedor AS fornecedor, pais, prazo_acordado_dias FROM core.fornecedores;
ALTER TABLE mart.dim_fornecedor ADD PRIMARY KEY (id_fornecedor);

CREATE TABLE mart.dim_campanha AS
SELECT id_campanha, nome_campanha AS campanha, regexp_replace(nome_campanha, ' \d{4}$', '') AS tipo_campanha,
       data_inicio, data_fim, desconto_pct
FROM core.campanhas
UNION ALL SELECT 0, 'Sem campanha', 'Sem campanha', NULL, NULL, 0;
ALTER TABLE mart.dim_campanha ADD PRIMARY KEY (id_campanha);

CREATE TABLE mart.dim_colaborador AS
SELECT id_colaborador, nome_colaborador AS colaborador, funcao FROM core.colaboradores
UNION ALL SELECT 0, 'Sem colaborador (online)', 'Não se aplica';
ALTER TABLE mart.dim_colaborador ADD PRIMARY KEY (id_colaborador);
CREATE TABLE mart.dim_tipo_despesa AS
SELECT id_tipo_despesa, nome_tipo AS tipo_despesa, grupo AS grupo_despesa FROM core.tipos_despesa;
ALTER TABLE mart.dim_tipo_despesa ADD PRIMARY KEY (id_tipo_despesa);

------------------------------------------------------------------ FACTOS
-- Uma linha = um produto numa venda
CREATE TABLE mart.fct_vendas AS
SELECT l.id_venda, l.num_linha, v.data_venda AS data, l.id_produto, COALESCE(v.id_cliente, 0) AS id_cliente,
       v.id_local, v.id_canal, COALESCE(l.id_campanha, 0) AS id_campanha, COALESCE(v.id_colaborador, 0) AS id_colaborador,
       l.quantidade, l.valor_bruto, l.valor_bruto - l.valor_liquido AS valor_desconto, l.valor_liquido, l.custo_total
FROM core.vendas_linhas l JOIN core.vendas v USING (id_venda);
ALTER TABLE mart.fct_vendas ADD PRIMARY KEY (id_venda, num_linha),
    ADD FOREIGN KEY (data) REFERENCES mart.dim_data, ADD FOREIGN KEY (id_produto) REFERENCES mart.dim_produto,
    ADD FOREIGN KEY (id_cliente) REFERENCES mart.dim_cliente, ADD FOREIGN KEY (id_local) REFERENCES mart.dim_local,
    ADD FOREIGN KEY (id_canal) REFERENCES mart.dim_canal, ADD FOREIGN KEY (id_campanha) REFERENCES mart.dim_campanha,
    ADD FOREIGN KEY (id_colaborador) REFERENCES mart.dim_colaborador;

-- Uma linha = um produto devolvido, na data da devolução
CREATE TABLE mart.fct_devolucoes AS
SELECT d.id_devolucao, d.id_venda, d.data_devolucao AS data, l.id_produto, COALESCE(v.id_cliente, 0) AS id_cliente,
       v.id_local, v.id_canal, d.motivo, d.quantidade, d.valor_devolvido, d.custo_devolvido
FROM core.devolucoes d JOIN core.vendas_linhas l USING (id_venda, num_linha) JOIN core.vendas v USING (id_venda);
ALTER TABLE mart.fct_devolucoes ADD PRIMARY KEY (id_devolucao),
    ADD FOREIGN KEY (data) REFERENCES mart.dim_data, ADD FOREIGN KEY (id_produto) REFERENCES mart.dim_produto,
    ADD FOREIGN KEY (id_cliente) REFERENCES mart.dim_cliente, ADD FOREIGN KEY (id_local) REFERENCES mart.dim_local,
    ADD FOREIGN KEY (id_canal) REFERENCES mart.dim_canal;

-- Uma linha = um produto, num local, no fim de um mês.
-- São fotografias: somam-se entre produtos e locais, mas nunca entre meses.
CREATE TABLE mart.fct_stock_mensal AS
SELECT s.data_saldo AS data, s.id_local, s.id_produto, s.quantidade_final,
       s.quantidade_final * s.custo_unitario AS valor_stock, s.dias_rutura,
       s.data_saldo - GREATEST(date_trunc('month', s.data_saldo)::date, p.data_lancamento) + 1 AS dias_observados
FROM core.saldos_stock s JOIN core.produtos p USING (id_produto);
ALTER TABLE mart.fct_stock_mensal ADD PRIMARY KEY (data, id_local, id_produto),
    ADD FOREIGN KEY (data) REFERENCES mart.dim_data, ADD FOREIGN KEY (id_produto) REFERENCES mart.dim_produto,
    ADD FOREIGN KEY (id_local) REFERENCES mart.dim_local;

-- Uma linha = um produto pedido a um fornecedor, na data da encomenda
CREATE TABLE mart.fct_rececoes AS
SELECT id_encomenda, data_encomenda AS data, id_fornecedor, id_local, id_produto,
       (data_rececao IS NOT NULL)::int AS entregue,
       (data_rececao <= data_prevista)::int AS a_tempo,                     -- vazio se ainda não chegou
       data_rececao - data_encomenda AS prazo_real_dias,
       data_prevista - data_encomenda AS prazo_previsto_dias,
       quantidade_pedida, quantidade_recebida, quantidade_recebida * custo_unitario AS valor_recebido
FROM core.encomendas;
ALTER TABLE mart.fct_rececoes ADD PRIMARY KEY (id_encomenda),
    ADD FOREIGN KEY (data) REFERENCES mart.dim_data, ADD FOREIGN KEY (id_fornecedor) REFERENCES mart.dim_fornecedor,
    ADD FOREIGN KEY (id_local) REFERENCES mart.dim_local, ADD FOREIGN KEY (id_produto) REFERENCES mart.dim_produto;

-- Factos mensais: ficam ligados ao primeiro dia do mês
CREATE TABLE mart.fct_despesas AS
SELECT mes AS data, id_local, id_tipo_despesa, valor, valor_orcado FROM core.despesas;
ALTER TABLE mart.fct_despesas ADD PRIMARY KEY (data, id_local, id_tipo_despesa),
    ADD FOREIGN KEY (data) REFERENCES mart.dim_data, ADD FOREIGN KEY (id_local) REFERENCES mart.dim_local,
    ADD FOREIGN KEY (id_tipo_despesa) REFERENCES mart.dim_tipo_despesa;
CREATE TABLE mart.fct_orcamento AS
SELECT mes AS data, id_local, id_categoria, receita_orcada, lucro_bruto_orcado FROM core.orcamento;
ALTER TABLE mart.fct_orcamento ADD PRIMARY KEY (data, id_local, id_categoria),
    ADD FOREIGN KEY (data) REFERENCES mart.dim_data, ADD FOREIGN KEY (id_local) REFERENCES mart.dim_local,
    ADD FOREIGN KEY (id_categoria) REFERENCES mart.dim_categoria;
CREATE TABLE mart.fct_campanha_custos AS SELECT mes AS data, id_campanha, id_canal, custo FROM core.campanha_custos;
ALTER TABLE mart.fct_campanha_custos ADD PRIMARY KEY (data, id_campanha, id_canal),
    ADD FOREIGN KEY (data) REFERENCES mart.dim_data, ADD FOREIGN KEY (id_campanha) REFERENCES mart.dim_campanha,
    ADD FOREIGN KEY (id_canal) REFERENCES mart.dim_canal;
