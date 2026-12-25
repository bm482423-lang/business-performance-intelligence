-- Passa do staging para o core só as linhas sem ERRO, já com os tipos certos.
-- Se alguma linha má escapasse às regras, as chaves e os CHECK do core paravam tudo.
CREATE TEMP TABLE rejeitadas AS
SELECT DISTINCT tabela, linha FROM quality.registo_erros WHERE gravidade = 'ERRO';
CREATE UNIQUE INDEX ON rejeitadas (tabela, linha);
ANALYZE rejeitadas;

INSERT INTO core.categorias SELECT id_categoria::int, nome_categoria, departamento FROM staging.categorias;
INSERT INTO core.fornecedores
SELECT id_fornecedor::int, nome_fornecedor, pais, prazo_acordado_dias::int FROM staging.fornecedores;
INSERT INTO core.produtos
SELECT id_produto::int, nome_produto, id_categoria::int, id_fornecedor::int, preco_tabela::numeric,
       custo_base::numeric, taxa_iva::numeric, data_lancamento::date
FROM staging.produtos s
WHERE NOT EXISTS (SELECT 1 FROM rejeitadas r WHERE r.tabela = 'produtos' AND r.linha = s.linha);
INSERT INTO core.canais SELECT id_canal::int, nome_canal FROM staging.canais;
INSERT INTO core.locais SELECT id_local::int, nome_local, tipo_local, cidade, regiao, area_m2::int FROM staging.locais;
INSERT INTO core.colaboradores
SELECT id_colaborador::int, nome_colaborador, id_local::int, funcao, data_admissao::date FROM staging.colaboradores;
INSERT INTO core.clientes
SELECT id_cliente::int, nome_cliente, escalao_etario, COALESCE(distrito, 'Desconhecido'),
       data_registo::date, id_canal_aquisicao::int
FROM staging.clientes s
WHERE NOT EXISTS (SELECT 1 FROM rejeitadas r WHERE r.tabela = 'clientes' AND r.linha = s.linha);
INSERT INTO core.tipos_despesa SELECT id_tipo_despesa::int, nome_tipo, grupo FROM staging.tipos_despesa;
INSERT INTO core.campanhas
SELECT id_campanha::int, nome_campanha, id_categoria::int, data_inicio::date, data_fim::date, desconto_pct::numeric
FROM staging.campanhas;
INSERT INTO core.campanha_custos
SELECT id_campanha::int, id_canal::int, mes::date, custo::numeric FROM staging.campanha_custos;

INSERT INTO core.vendas
SELECT id_venda::int, data_venda::date, id_local::int, id_canal::int, id_cliente::int, id_colaborador::int
FROM staging.vendas s
WHERE NOT EXISTS (SELECT 1 FROM rejeitadas r WHERE r.tabela = 'vendas' AND r.linha = s.linha);
INSERT INTO core.vendas_linhas
SELECT id_venda::int, num_linha::int, id_produto::int, quantidade::int, preco_unitario::numeric,
       desconto_pct::numeric, custo_unitario::numeric, id_campanha::int
FROM staging.vendas_linhas s
WHERE NOT EXISTS (SELECT 1 FROM rejeitadas r WHERE r.tabela = 'vendas_linhas' AND r.linha = s.linha);
INSERT INTO core.devolucoes
SELECT s.id_devolucao::int, l.id_venda, l.num_linha, s.data_devolucao::date, s.quantidade::int, s.motivo,
       round(l.valor_liquido * s.quantidade::int / l.quantidade, 2), l.custo_unitario * s.quantidade::int
FROM staging.devolucoes s
JOIN core.vendas_linhas l ON l.id_venda = s.id_venda::int AND l.num_linha = s.num_linha::int
WHERE NOT EXISTS (SELECT 1 FROM rejeitadas r WHERE r.tabela = 'devolucoes' AND r.linha = s.linha);

INSERT INTO core.encomendas
SELECT id_encomenda::int, id_fornecedor::int, id_local::int, id_produto::int, data_encomenda::date,
       data_prevista::date, data_rececao::date, quantidade_pedida::int, quantidade_recebida::int, custo_unitario::numeric
FROM staging.encomendas;
INSERT INTO core.movimentos_stock
SELECT id_movimento::int, data_movimento::date, id_local::int, id_produto::int, tipo, quantidade::int, referencia
FROM staging.movimentos_stock s
WHERE NOT EXISTS (SELECT 1 FROM rejeitadas r WHERE r.tabela = 'movimentos_stock' AND r.linha = s.linha);
INSERT INTO core.saldos_stock
SELECT data_saldo::date, id_local::int, id_produto::int, quantidade_final::int, dias_rutura::int, custo_unitario::numeric
FROM staging.saldos_stock;
INSERT INTO core.despesas
SELECT mes::date, id_local::int, id_tipo_despesa::int, valor::numeric, valor_orcado::numeric FROM staging.despesas;
INSERT INTO core.orcamento
SELECT mes::date, id_local::int, id_categoria::int, receita_orcada::numeric, lucro_bruto_orcado::numeric
FROM staging.orcamento;

CREATE INDEX ON core.vendas (data_venda);
CREATE INDEX ON core.vendas (id_cliente);
CREATE INDEX ON core.vendas_linhas (id_produto);
CREATE INDEX ON core.movimentos_stock (id_local, id_produto, data_movimento);
DROP TABLE rejeitadas;
