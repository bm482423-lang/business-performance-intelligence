-- STAGING: os dados tal como chegam. Tudo em texto e sem regras, para nada
-- ser recusado ou corrigido antes de ficar registado.
-- "linha" é o número da linha no ficheiro de origem (sem contar o cabeçalho).
DROP SCHEMA IF EXISTS staging CASCADE;
CREATE SCHEMA staging;

CREATE TABLE staging.categorias (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_categoria text, nome_categoria text, departamento text);
CREATE TABLE staging.fornecedores (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_fornecedor text, nome_fornecedor text, pais text, prazo_acordado_dias text);
CREATE TABLE staging.produtos (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_produto text, nome_produto text, id_categoria text, id_fornecedor text,
    preco_tabela text, custo_base text, taxa_iva text, data_lancamento text);
CREATE TABLE staging.canais (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_canal text, nome_canal text);
CREATE TABLE staging.locais (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_local text, nome_local text, tipo_local text, cidade text, regiao text, area_m2 text);
CREATE TABLE staging.colaboradores (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_colaborador text, nome_colaborador text, id_local text, funcao text, data_admissao text);
CREATE TABLE staging.clientes (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_cliente text, nome_cliente text, escalao_etario text, distrito text,
    data_registo text, id_canal_aquisicao text);
CREATE TABLE staging.tipos_despesa (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_tipo_despesa text, nome_tipo text, grupo text);
CREATE TABLE staging.campanhas (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_campanha text, nome_campanha text, id_categoria text,
    data_inicio text, data_fim text, desconto_pct text);
CREATE TABLE staging.campanha_custos (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_campanha text, id_canal text, mes text, custo text);
CREATE TABLE staging.vendas (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_venda text, data_venda text, id_local text, id_canal text, id_cliente text, id_colaborador text);
CREATE TABLE staging.vendas_linhas (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_venda text, num_linha text, id_produto text, quantidade text, preco_unitario text,
    desconto_pct text, custo_unitario text, id_campanha text);
CREATE TABLE staging.devolucoes (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_devolucao text, id_venda text, num_linha text, data_devolucao text, quantidade text, motivo text);
CREATE TABLE staging.encomendas (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_encomenda text, id_fornecedor text, id_local text, id_produto text, data_encomenda text,
    data_prevista text, data_rececao text, quantidade_pedida text, quantidade_recebida text, custo_unitario text);
CREATE TABLE staging.movimentos_stock (linha bigint GENERATED ALWAYS AS IDENTITY,
    id_movimento text, data_movimento text, id_local text, id_produto text,
    tipo text, quantidade text, referencia text);
CREATE TABLE staging.saldos_stock (linha bigint GENERATED ALWAYS AS IDENTITY,
    data_saldo text, id_local text, id_produto text, quantidade_final text,
    dias_rutura text, custo_unitario text);
CREATE TABLE staging.despesas (linha bigint GENERATED ALWAYS AS IDENTITY,
    mes text, id_local text, id_tipo_despesa text, valor text, valor_orcado text);
CREATE TABLE staging.orcamento (linha bigint GENERATED ALWAYS AS IDENTITY,
    mes text, id_local text, id_categoria text, receita_orcada text, lucro_bruto_orcado text);
