-- Regras de qualidade. Cada bloco procura um tipo de problema no staging
-- e escreve-o em quality.registo_erros. Nada é alterado nem apagado.
-- ERRO  = a linha não passa para o core.
-- AVISO = a linha passa, mas fica registado o que se assumiu.
TRUNCATE quality.registo_erros RESTART IDENTITY;

-- 1. Duplicados: a mesma chave aparece mais do que uma vez. Fica a primeira.
INSERT INTO quality.registo_erros (tabela, linha, chave, regra, gravidade, detalhe, decisao)
SELECT tabela, linha, chave, 'duplicado', 'ERRO', 'Repete a linha ' || primeira, 'Rejeitada; fica a primeira'
FROM (
    SELECT 'clientes' AS tabela, linha, id_cliente AS chave,
           row_number() OVER w AS n, first_value(linha) OVER w AS primeira
    FROM staging.clientes WINDOW w AS (PARTITION BY id_cliente ORDER BY linha)
    UNION ALL
    SELECT 'produtos', linha, id_produto, row_number() OVER w, first_value(linha) OVER w
    FROM staging.produtos WINDOW w AS (PARTITION BY id_produto ORDER BY linha)
    UNION ALL
    SELECT 'vendas', linha, id_venda, row_number() OVER w, first_value(linha) OVER w
    FROM staging.vendas WINDOW w AS (PARTITION BY id_venda ORDER BY linha)
    UNION ALL
    SELECT 'vendas_linhas', linha, id_venda || '-' || num_linha, row_number() OVER w, first_value(linha) OVER w
    FROM staging.vendas_linhas WINDOW w AS (PARTITION BY id_venda, num_linha ORDER BY linha)
    UNION ALL
    SELECT 'devolucoes', linha, id_devolucao, row_number() OVER w, first_value(linha) OVER w
    FROM staging.devolucoes WINDOW w AS (PARTITION BY id_devolucao ORDER BY linha)
    UNION ALL
    SELECT 'movimentos_stock', linha, id_movimento, row_number() OVER w, first_value(linha) OVER w
    FROM staging.movimentos_stock WINDOW w AS (PARTITION BY id_movimento ORDER BY linha)
) AS d
WHERE n > 1;

-- 2. Campos obrigatórios vazios
INSERT INTO quality.registo_erros (tabela, linha, chave, regra, gravidade, detalhe, decisao)
SELECT 'vendas', linha, id_venda, 'campo_obrigatorio', 'ERRO', 'Falta a data, o local ou o canal', 'Rejeitada'
FROM staging.vendas WHERE data_venda IS NULL OR id_local IS NULL OR id_canal IS NULL
UNION ALL
SELECT 'vendas_linhas', linha, id_venda || '-' || num_linha, 'campo_obrigatorio', 'ERRO',
       'Falta o produto, a quantidade, o preço ou o custo', 'Rejeitada'
FROM staging.vendas_linhas
WHERE id_produto IS NULL OR quantidade IS NULL OR preco_unitario IS NULL OR custo_unitario IS NULL
UNION ALL
SELECT 'produtos', linha, id_produto, 'campo_obrigatorio', 'ERRO', 'Falta a categoria, o preço ou o custo', 'Rejeitada'
FROM staging.produtos WHERE id_categoria IS NULL OR preco_tabela IS NULL OR custo_base IS NULL
UNION ALL
SELECT 'movimentos_stock', linha, id_movimento, 'campo_obrigatorio', 'ERRO', 'Falta a data ou a quantidade', 'Rejeitada'
FROM staging.movimentos_stock WHERE data_movimento IS NULL OR quantidade IS NULL;

-- 3. Datas que não existem e datas fora do período 2023-2025
INSERT INTO quality.registo_erros (tabela, linha, chave, regra, gravidade, detalhe, decisao)
SELECT 'vendas', linha, id_venda,
       CASE WHEN quality.para_data(data_venda) IS NULL THEN 'data_invalida' ELSE 'fora_do_periodo' END,
       'ERRO', 'Data recebida: ' || data_venda, 'Rejeitada'
FROM staging.vendas
WHERE data_venda IS NOT NULL
  AND (quality.para_data(data_venda) IS NULL
       OR quality.para_data(data_venda) NOT BETWEEN DATE '2023-01-01' AND DATE '2025-12-31');

-- 4. Quantidades e preços incoerentes
INSERT INTO quality.registo_erros (tabela, linha, chave, regra, gravidade, detalhe, decisao)
SELECT 'vendas_linhas', linha, id_venda || '-' || num_linha, 'quantidade_invalida', 'ERRO',
       'Quantidade recebida: ' || quantidade, 'Rejeitada'
FROM staging.vendas_linhas
WHERE quantidade IS NOT NULL AND COALESCE(quality.para_inteiro(quantidade), 0) <= 0
UNION ALL
SELECT 'vendas_linhas', linha, id_venda || '-' || num_linha, 'preco_invalido', 'ERRO',
       'Preço recebido: ' || preco_unitario, 'Rejeitada'
FROM staging.vendas_linhas
WHERE preco_unitario IS NOT NULL AND COALESCE(quality.para_numero(preco_unitario), 0) <= 0;

-- 5. Chaves que apontam para algo que não existe
INSERT INTO quality.registo_erros (tabela, linha, chave, regra, gravidade, detalhe, decisao)
SELECT 'vendas', v.linha, v.id_venda, 'chave_inexistente', 'ERRO', 'Local ' || v.id_local || ' não existe', 'Rejeitada'
FROM staging.vendas v
WHERE v.id_local IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM staging.locais l WHERE l.id_local = v.id_local)
UNION ALL
SELECT 'vendas', v.linha, v.id_venda, 'chave_inexistente', 'ERRO', 'Cliente ' || v.id_cliente || ' não existe', 'Rejeitada'
FROM staging.vendas v
WHERE v.id_cliente IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM staging.clientes c WHERE c.id_cliente = v.id_cliente)
UNION ALL
SELECT 'vendas_linhas', l.linha, l.id_venda || '-' || l.num_linha, 'chave_inexistente', 'ERRO',
       'Produto ' || l.id_produto || ' não existe', 'Rejeitada'
FROM staging.vendas_linhas l
WHERE l.id_produto IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM staging.produtos p WHERE p.id_produto = l.id_produto)
UNION ALL
SELECT 'vendas_linhas', l.linha, l.id_venda || '-' || l.num_linha, 'linha_sem_venda', 'ERRO',
       'A venda ' || l.id_venda || ' não existe', 'Rejeitada'
FROM staging.vendas_linhas l
WHERE NOT EXISTS (SELECT 1 FROM staging.vendas v WHERE v.id_venda = l.id_venda);

-- 6. Vendas sem nenhuma linha (só entre as que não têm já outro erro)
INSERT INTO quality.registo_erros (tabela, linha, chave, regra, gravidade, detalhe, decisao)
SELECT 'vendas', v.linha, v.id_venda, 'venda_sem_linhas', 'ERRO', 'Não tem produtos', 'Rejeitada'
FROM staging.vendas v
WHERE NOT EXISTS (SELECT 1 FROM staging.vendas_linhas l WHERE l.id_venda = v.id_venda)
  AND NOT EXISTS (SELECT 1 FROM quality.registo_erros e WHERE e.tabela = 'vendas' AND e.linha = v.linha);

-- 7. Devoluções que não batem certo com a venda
INSERT INTO quality.registo_erros (tabela, linha, chave, regra, gravidade, detalhe, decisao)
SELECT 'devolucoes', d.linha, d.id_devolucao,
       CASE WHEN l.id_venda IS NULL THEN 'linha_sem_venda'
            WHEN quality.para_inteiro(d.quantidade) > quality.para_inteiro(l.quantidade) THEN 'devolucao_excede_venda'
            ELSE 'devolucao_antes_da_venda' END,
       'ERRO', 'Devolvido ' || d.quantidade || ' em ' || d.data_devolucao
               || '; vendido ' || COALESCE(l.quantidade, '?') || ' em ' || COALESCE(v.data_venda, '?'), 'Rejeitada'
FROM staging.devolucoes d
LEFT JOIN (SELECT DISTINCT ON (id_venda, num_linha) * FROM staging.vendas_linhas ORDER BY id_venda, num_linha, linha) l
       ON l.id_venda = d.id_venda AND l.num_linha = d.num_linha
LEFT JOIN (SELECT DISTINCT ON (id_venda) * FROM staging.vendas ORDER BY id_venda, linha) v
       ON v.id_venda = d.id_venda
WHERE l.id_venda IS NULL
   OR quality.para_inteiro(d.quantidade) > quality.para_inteiro(l.quantidade)
   OR quality.para_data(d.data_devolucao) < quality.para_data(v.data_venda);

-- 8. Avisos: a linha é aceite, mas a falha fica visível
INSERT INTO quality.registo_erros (tabela, linha, chave, regra, gravidade, detalhe, decisao)
SELECT 'clientes', linha, id_cliente, 'distrito_em_falta', 'AVISO', 'Distrito vazio na origem',
       'Aceite com distrito "Desconhecido"'
FROM staging.clientes c
WHERE distrito IS NULL
  AND NOT EXISTS (SELECT 1 FROM quality.registo_erros e WHERE e.tabela = 'clientes' AND e.linha = c.linha);
