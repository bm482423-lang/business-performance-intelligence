-- CORE: modelo relacional limpo, com tipos, chaves e regras.
-- Dinheiro em euros, sem IVA. Percentagens de 0 a 1.
DROP SCHEMA IF EXISTS core CASCADE;
CREATE SCHEMA core;

CREATE TABLE core.categorias (
    id_categoria integer PRIMARY KEY,
    nome_categoria text NOT NULL UNIQUE,
    departamento text NOT NULL);
CREATE TABLE core.fornecedores (
    id_fornecedor integer PRIMARY KEY,
    nome_fornecedor text NOT NULL,
    pais text NOT NULL,
    prazo_acordado_dias integer NOT NULL CHECK (prazo_acordado_dias > 0));
CREATE TABLE core.produtos (
    id_produto integer PRIMARY KEY,
    nome_produto text NOT NULL,
    id_categoria integer NOT NULL REFERENCES core.categorias,
    id_fornecedor integer NOT NULL REFERENCES core.fornecedores,
    preco_tabela numeric(12,2) NOT NULL CHECK (preco_tabela > 0),
    custo_base numeric(12,2) NOT NULL CHECK (custo_base > 0),
    taxa_iva numeric(4,2) NOT NULL,
    data_lancamento date NOT NULL);
CREATE TABLE core.canais (
    id_canal integer PRIMARY KEY,
    nome_canal text NOT NULL UNIQUE);
CREATE TABLE core.locais (
    id_local integer PRIMARY KEY,
    nome_local text NOT NULL UNIQUE,
    tipo_local text NOT NULL CHECK (tipo_local IN ('Loja', 'Online', 'Sede')),
    cidade text NOT NULL,
    regiao text NOT NULL,
    area_m2 integer CHECK (area_m2 > 0));
CREATE TABLE core.colaboradores (
    id_colaborador integer PRIMARY KEY,
    nome_colaborador text NOT NULL,
    id_local integer NOT NULL REFERENCES core.locais,
    funcao text NOT NULL,
    data_admissao date NOT NULL);
CREATE TABLE core.clientes (
    id_cliente integer PRIMARY KEY,
    nome_cliente text NOT NULL,
    escalao_etario text NOT NULL,
    distrito text NOT NULL,                       -- 'Desconhecido' quando falta na origem
    data_registo date NOT NULL,
    id_canal_aquisicao integer NOT NULL REFERENCES core.canais);
CREATE TABLE core.tipos_despesa (
    id_tipo_despesa integer PRIMARY KEY,
    nome_tipo text NOT NULL UNIQUE,
    grupo text NOT NULL CHECK (grupo IN ('Direta', 'Central', 'Imposto')));
CREATE TABLE core.campanhas (
    id_campanha integer PRIMARY KEY,
    nome_campanha text NOT NULL UNIQUE,
    id_categoria integer REFERENCES core.categorias,   -- vazio = todas as categorias
    data_inicio date NOT NULL,
    data_fim date NOT NULL,
    desconto_pct numeric(4,2) NOT NULL CHECK (desconto_pct BETWEEN 0 AND 1),
    CHECK (data_fim >= data_inicio));
CREATE TABLE core.campanha_custos (
    id_campanha integer NOT NULL REFERENCES core.campanhas,
    id_canal integer NOT NULL REFERENCES core.canais,
    mes date NOT NULL,
    custo numeric(12,2) NOT NULL CHECK (custo >= 0),
    PRIMARY KEY (id_campanha, id_canal, mes));

CREATE TABLE core.vendas (
    id_venda integer PRIMARY KEY,
    data_venda date NOT NULL,
    id_local integer NOT NULL REFERENCES core.locais,
    id_canal integer NOT NULL REFERENCES core.canais,
    id_cliente integer REFERENCES core.clientes,        -- vazio = cliente não identificado
    id_colaborador integer REFERENCES core.colaboradores);
CREATE TABLE core.vendas_linhas (
    id_venda integer NOT NULL REFERENCES core.vendas,
    num_linha integer NOT NULL,
    id_produto integer NOT NULL REFERENCES core.produtos,
    quantidade integer NOT NULL CHECK (quantidade > 0),
    preco_unitario numeric(12,2) NOT NULL CHECK (preco_unitario > 0),
    desconto_pct numeric(4,2) NOT NULL CHECK (desconto_pct BETWEEN 0 AND 1),
    custo_unitario numeric(12,2) NOT NULL CHECK (custo_unitario > 0),
    id_campanha integer REFERENCES core.campanhas,
    -- calculados pela base de dados, para a fórmula existir num só sítio
    valor_bruto numeric(12,2) GENERATED ALWAYS AS (quantidade * preco_unitario) STORED,
    valor_liquido numeric(12,2) GENERATED ALWAYS AS (round(quantidade * preco_unitario * (1 - desconto_pct), 2)) STORED,
    custo_total numeric(12,2) GENERATED ALWAYS AS (quantidade * custo_unitario) STORED,
    PRIMARY KEY (id_venda, num_linha));
CREATE TABLE core.devolucoes (
    id_devolucao integer PRIMARY KEY,
    id_venda integer NOT NULL,
    num_linha integer NOT NULL,
    data_devolucao date NOT NULL,
    quantidade integer NOT NULL CHECK (quantidade > 0),
    motivo text NOT NULL,
    valor_devolvido numeric(12,2) NOT NULL,             -- parte proporcional da linha vendida
    custo_devolvido numeric(12,2) NOT NULL,
    FOREIGN KEY (id_venda, num_linha) REFERENCES core.vendas_linhas);

CREATE TABLE core.encomendas (
    id_encomenda integer PRIMARY KEY,
    id_fornecedor integer NOT NULL REFERENCES core.fornecedores,
    id_local integer NOT NULL REFERENCES core.locais,
    id_produto integer NOT NULL REFERENCES core.produtos,
    data_encomenda date NOT NULL,
    data_prevista date NOT NULL,
    data_rececao date,                                  -- vazio = ainda em trânsito
    quantidade_pedida integer NOT NULL CHECK (quantidade_pedida > 0),
    quantidade_recebida integer NOT NULL CHECK (quantidade_recebida >= 0),
    custo_unitario numeric(12,2) NOT NULL CHECK (custo_unitario > 0),
    CHECK (data_rececao >= data_encomenda));
CREATE TABLE core.movimentos_stock (
    id_movimento integer PRIMARY KEY,
    data_movimento date NOT NULL,
    id_local integer NOT NULL REFERENCES core.locais,
    id_produto integer NOT NULL REFERENCES core.produtos,
    tipo text NOT NULL CHECK (tipo IN ('INICIAL', 'RECECAO', 'VENDA', 'DEVOLUCAO', 'QUEBRA', 'PERDA')),
    quantidade integer NOT NULL,                        -- positivo entra, negativo sai
    referencia text);
CREATE TABLE core.saldos_stock (
    data_saldo date NOT NULL,                           -- último dia do mês
    id_local integer NOT NULL REFERENCES core.locais,
    id_produto integer NOT NULL REFERENCES core.produtos,
    quantidade_final integer NOT NULL CHECK (quantidade_final >= 0),
    dias_rutura integer NOT NULL CHECK (dias_rutura BETWEEN 0 AND 31),
    custo_unitario numeric(12,2) NOT NULL,
    PRIMARY KEY (data_saldo, id_local, id_produto));

CREATE TABLE core.despesas (
    mes date NOT NULL,
    id_local integer NOT NULL REFERENCES core.locais,
    id_tipo_despesa integer NOT NULL REFERENCES core.tipos_despesa,
    valor numeric(12,2) NOT NULL,
    valor_orcado numeric(12,2) NOT NULL,
    PRIMARY KEY (mes, id_local, id_tipo_despesa));
CREATE TABLE core.orcamento (
    mes date NOT NULL,
    id_local integer NOT NULL REFERENCES core.locais,
    id_categoria integer NOT NULL REFERENCES core.categorias,
    receita_orcada numeric(12,2) NOT NULL,
    lucro_bruto_orcado numeric(12,2) NOT NULL,
    PRIMARY KEY (mes, id_local, id_categoria));
