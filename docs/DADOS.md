# Dados: origem, regras e dicionário

**Origem:** dados sintéticos, gerados por `src/gerador` com a semente 20260101. Não representam nenhuma empresa ou pessoa. Os nomes são inventados.
**Licença:** a escolher antes de publicar o projeto.
**Período:** 01/01/2023 a 31/12/2025. **Valores:** euros, sem IVA.

## Como são gerados

1. **Dimensões** (`dimensoes.py`): produtos, lojas, clientes, fornecedores. Poucos produtos vendem muito e a maioria vende pouco.
2. **Procura** (`vendas.py`): que vendas os clientes querem fazer. Depende do mês, do dia da semana, da área da loja e das campanhas.
3. **Stock** (`stock.py`): simula cada dia. Só há venda se houver stock. A procura perdida não fica registada, tal como numa empresa real.
4. **Finanças** (`financas.py`): custos de campanha, despesas, IRC e orçamento.
5. **Escrita** (`escrita.py`): CSV, o orçamento em Excel, e os erros plantados.

## Simplificações assumidas

- Os erros plantados são linhas a mais. As linhas certas nunca são estragadas, e por isso sabemos o total exato que tem de sair. Na vida real também há linhas certas com valores errados, que são mais difíceis de detetar.
- O custo de cada campanha é calculado a partir da receita que obteve. O ROAS não pode ser usado para concluir que investir mais faz vender mais.
- O orçamento é o do ano anterior mais 6 %. Em 2023, sem ano anterior, é o próprio ano menos 3 %.
- O orçamento de logística do online acompanha as vendas reais, por isso o seu desvio diz pouco.
- O custo de cada produto é igual em todos os locais e muda só no início do mês. O stock é avaliado a esse custo.
- O IRC é a taxa geral sobre o resultado do ano, dividida por 12 meses iguais. Não inclui derramas nem benefícios.
- O prazo real de entrega varia ao acaso em torno do acordado. Por isso cerca de 40 % das encomendas chegam depois da data prevista, mesmo com bons fornecedores.
- A taxa de IVA é informativa. Não entra em nenhum cálculo.

## Dicionário

Chaves primárias a **negrito**. Definições exatas em `sql/01_schema/03_core.sql`.

| Tabela | Uma linha é | Colunas |
|---|---|---|
| `categorias` | Uma categoria | **id_categoria**, nome_categoria, departamento |
| `fornecedores` | Um fornecedor | **id_fornecedor**, nome_fornecedor, pais, prazo_acordado_dias (dias entre encomenda e entrega) |
| `produtos` | Um produto | **id_produto**, nome_produto, id_categoria, id_fornecedor, preco_tabela e custo_base (valores de janeiro de 2023), taxa_iva, data_lancamento |
| `canais` | Um canal | **id_canal** (1 loja física, 2 online), nome_canal |
| `locais` | Uma loja, o online ou a sede | **id_local**, nome_local, tipo_local, cidade, regiao, area_m2 |
| `colaboradores` | Um colaborador de loja | **id_colaborador**, nome_colaborador, id_local, funcao, data_admissao |
| `clientes` | Um cliente | **id_cliente**, nome_cliente, escalao_etario, distrito, data_registo, id_canal_aquisicao |
| `tipos_despesa` | Um tipo de despesa | **id_tipo_despesa**, nome_tipo, grupo (Direta, Central, Imposto) |
| `campanhas` | Uma campanha | **id_campanha**, nome_campanha, id_categoria (vazio = todas), data_inicio, data_fim, desconto_pct |
| `campanha_custos` | Campanha, canal e mês | **id_campanha, id_canal, mes**, custo |
| `vendas` | Uma venda | **id_venda**, data_venda, id_local, id_canal, id_cliente (vazio = não identificado), id_colaborador (vazio no online) |
| `vendas_linhas` | Um produto numa venda | **id_venda, num_linha**, id_produto, quantidade, preco_unitario (antes do desconto), desconto_pct, custo_unitario, id_campanha, e os calculados valor_bruto, valor_liquido, custo_total |
| `devolucoes` | Um produto devolvido | **id_devolucao**, id_venda, num_linha, data_devolucao, quantidade, motivo, e os calculados valor_devolvido, custo_devolvido |
| `encomendas` | Um produto pedido a um fornecedor | **id_encomenda**, id_fornecedor, id_local, id_produto, data_encomenda, data_prevista, data_rececao (vazio = em trânsito), quantidade_pedida, quantidade_recebida, custo_unitario |
| `movimentos_stock` | Uma entrada ou saída | **id_movimento**, data_movimento, id_local, id_produto, tipo, quantidade (positiva entra, negativa sai), referencia (V = venda, E = encomenda) |
| `saldos_stock` | Produto, local e fim de mês | **data_saldo, id_local, id_produto**, quantidade_final, dias_rutura (dias do mês que acabaram sem stock), custo_unitario |
| `despesas` | Tipo, local e mês | **mes, id_local, id_tipo_despesa**, valor, valor_orcado |
| `orcamento` | Categoria, local e mês | **mes, id_local, id_categoria**, receita_orcada, lucro_bruto_orcado |

## Regras de qualidade

Em `sql/02_quality/01_regras.sql`. Cada problema fica em `quality.registo_erros`, com a linha do ficheiro, a regra e a decisão.

| Regra | Tabelas | Decisão |
|---|---|---|
| duplicado | vendas, linhas, clientes, produtos, devoluções, movimentos | Fica a primeira linha |
| campo_obrigatorio | vendas, linhas, produtos, movimentos | Rejeitada |
| data_invalida, fora_do_periodo | vendas | Rejeitada |
| quantidade_invalida, preco_invalido | linhas | Rejeitada |
| chave_inexistente | vendas, linhas | Rejeitada |
| linha_sem_venda, venda_sem_linhas | linhas, vendas, devoluções | Rejeitada |
| devolucao_excede_venda, devolucao_antes_da_venda | devoluções | Rejeitada |
| distrito_em_falta | clientes | Aceite como "Desconhecido", com aviso |

## Problemas de negócio plantados

<details><summary>Contém as respostas. Tenta primeiro descobri-los na análise.</summary>

1. O custo da categoria Casa e Cozinha sobe 16 % em março de 2025 e o preço não acompanha.
2. A loja de Setúbal perde procura a partir de meados de 2024.
3. A campanha "Semana Louca" de 2025 tem 35 % de desconto e custo alto, e dá prejuízo.
4. O Fornecedor 001 passa a entregar mais tarde em 2025.
5. O online cresce mais depressa do que as lojas.

</details>
