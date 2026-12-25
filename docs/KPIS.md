# Dicionário de KPIs

As medidas DAX estão em `powerbi/medidas.dax`. Os valores de referência vêm de `quality.kpis_core`, em `sql/05_reconciliacao/01_kpis_core.sql`, que lê o `core` e não a estrela. Os resultados estão em `evidencias/kpis_referencia.csv`.

## Regras que valem para todos

- **Valores:** em euros, sem IVA.
- **Divisão por zero ou falta de dados:** o resultado fica vazio. Nunca aparece zero.
- **Filtro que não se aplica:** o KPI fica vazio. Não há, por exemplo, lucro líquido de um produto, porque as despesas não existem por produto.
- **Comparação com o ano anterior:** vazia se o período incluir 2023, que não tem ano anterior.
- **Devoluções:** contam na data da devolução. No início de 2023 faltam as devoluções de vendas de 2022, que não existem nos dados.

Filtros: **D** data, **L** local, **C** canal, **P** produto e categoria, **Cl** cliente, **Ca** campanha.

## Financeiros

| KPI | O que diz | Fórmula | Fonte (estrela) | Unidade | Filtros | Limitações |
|---|---|---|---|---|---|---|
| Receita líquida | O que a empresa faturou de facto | Vendas com desconto − devoluções | Vendas, Devoluções | € | D L C P Cl | Com filtro de campanha, as devoluções não são filtradas; usar a Receita atribuída |
| Custo das vendas | O que custou o que se vendeu | Custo vendido − custo devolvido | Vendas, Devoluções | € | D L C P Cl | Usa o custo do mês da venda, não o de cada lote |
| Lucro bruto | O que sobra depois de pagar a mercadoria | Receita líquida − custo das vendas | Vendas, Devoluções | € | D L C P Cl | |
| Margem bruta % | Lucro bruto por cada 100 € de receita | Lucro bruto / receita líquida | Vendas, Devoluções | % | D L C P Cl | Não se somam nem se fazem médias de margens |
| Despesas diretas | Custo de manter cada local aberto | Rendas + pessoal + energia + logística | Despesas | € | D L | Mensal: não usar com dias soltos |
| Despesas operacionais | Todas as despesas, exceto o imposto | Diretas + centrais + campanhas | Despesas, Custos de campanha | € | D | Só empresa inteira |
| Resultado operacional | Lucro antes de IRC | Lucro bruto − despesas operacionais | Várias | € | D | Só empresa inteira |
| Lucro líquido | Lucro depois do imposto estimado | Resultado operacional − IRC | Várias | € | D | IRC é estimado e repartido por 12 meses iguais. Não inclui juros |
| Margem líquida % | Lucro líquido por cada 100 € de receita | Lucro líquido / receita líquida | Várias | % | D | |
| Retorno sobre custos % | Lucro por cada 100 € gastos | Lucro líquido / (custo das vendas + despesas operacionais) | Várias | % | D | Substitui o ROI clássico: não há dados do capital investido |
| Resultado direto | O que cada loja contribui | Lucro bruto − despesas diretas | Vendas, Devoluções, Despesas | € | D L | Não inclui custos da sede |
| Resultado após repartição | Resultado da loja com a sua parte da sede | Resultado direto − custos centrais e campanhas repartidos pela receita | Várias | € | D L | A repartição é um critério. Fechar uma loja não eliminaria esses custos |

## Comerciais

| KPI | O que diz | Fórmula | Fonte | Unidade | Filtros | Limitações |
|---|---|---|---|---|---|---|
| Crescimento receita % | Variação face ao ano anterior | (Receita − receita homóloga) / receita homóloga | Vendas, Devoluções | % | D L C P Cl | Inclui o efeito dos preços |
| Unidades vendidas | Quantidade vendida | Soma das quantidades | Vendas | unidades | D L C P Cl Ca | Antes de devoluções |
| Encomendas | Número de vendas | Contagem de vendas diferentes | Vendas | vendas | D L C P Cl Ca | Somar por categoria conta a mesma venda várias vezes |
| Ticket médio | Valor médio de cada venda | Receita líquida / encomendas | Vendas, Devoluções | € | D L C P Cl | Uma venda toda devolvida continua a contar como encomenda |
| Desconto médio % | Peso dos descontos | Descontos / valor antes de descontos | Vendas | % | D L C P Cl Ca | |
| Taxa de devolução % | Peso das devoluções | Valor devolvido / vendas do período | Vendas, Devoluções | % | D L C P Cl | Parte das devoluções é de vendas do mês anterior |

## Clientes

Só contam clientes identificados. Cerca de 27 % das vendas não têm cliente.

| KPI | O que diz | Fórmula | Fonte | Unidade | Filtros | Limitações |
|---|---|---|---|---|---|---|
| Clientes ativos | Quem comprou no período | Clientes diferentes com compra | Vendas | clientes | D L C P Ca | |
| Frequência | Compras por cliente | Encomendas identificadas / clientes ativos | Vendas | encomendas | D L C P | Depende do tamanho do período |
| Novos clientes | Quem comprou pela primeira vez | Primeira compra de quem se registou desde 2023 | Cliente | clientes | D | |
| Retenção % | Quem voltou | Clientes do ano anterior que compraram este ano / clientes do ano anterior | Vendas | % | D (um ano inteiro) L C P | |
| CLV estimado | Lucro bruto esperado de um cliente | Lucro bruto anual por cliente / (1 − retenção) | Vendas, Devoluções | € | D (um ano inteiro) L C P | **Estimativa.** Supõe margem e retenção constantes e não desconta o valor do dinheiro no tempo |
| RFM | Segmentos de clientes | Ver "Segmentos", mais abaixo | Vendas | segmento | | |

## Operações

| KPI | O que diz | Fórmula | Fonte | Unidade | Filtros | Limitações |
|---|---|---|---|---|---|---|
| Stock médio | Dinheiro parado em stock | Média dos valores no fim de cada mês | Stock mensal | € ao custo | D L P | Não vê o que acontece a meio do mês |
| Rotação de stock | Quantas vezes por ano o stock se renova | Custo das vendas / stock médio × 12 / meses | Vendas, Stock mensal | vezes por ano | D L P | |
| Cobertura dias | Quanto tempo dura o stock | 365 / rotação | Vendas, Stock mensal | dias | D L P | Supõe vendas ao ritmo do período |
| GMROI | Lucro bruto por euro em stock | Lucro bruto / stock médio × 12 / meses | Vendas, Stock mensal | € por € | D L P | |
| Taxa de rutura % | Frequência com que falta produto | Dias sem stock / dias observados | Stock mensal | % | D L P | Não mede as vendas perdidas |
| Prazo médio de entrega | Tempo que o fornecedor demora | Média de dias entre encomenda e receção | Receções | dias | D L P, fornecedor | Só encomendas entregues |
| Entregas a tempo % | Pontualidade | Entregas até à data prevista / entregas | Receções | % | D L P, fornecedor | Um dia de atraso conta tanto como vinte |

## Marketing

A receita é atribuída a uma campanha quando a linha teve o desconto dessa campanha. **Atribuição não prova causa:** parte dessas vendas aconteceria sem campanha.

| KPI | O que diz | Fórmula | Fonte | Unidade | Filtros | Limitações |
|---|---|---|---|---|---|---|
| Investimento em campanhas | Gasto em campanhas | Soma do custo | Custos de campanha | € | D C Ca | Mensal |
| Receita atribuída | Vendas com desconto de campanha | Soma das vendas com campanha | Vendas | € | D L C P Ca | Antes de devoluções |
| ROAS | Receita por euro investido | Receita atribuída / investimento | Vendas, Custos de campanha | € por € | D C Ca | Ignora o custo da mercadoria: pode ser alto e haver prejuízo |
| ROI campanhas % | Retorno em lucro | (Lucro bruto atribuído − investimento) / investimento | Vendas, Custos de campanha | % | D C Ca | |
| Custo de aquisição | Custo de cada novo cliente | Investimento / novos clientes | Custos de campanha, Cliente | € | D | Limite superior: as campanhas também servem clientes antigos |

## Gestão

| KPI | O que diz | Fórmula | Fonte | Unidade | Filtros | Limitações |
|---|---|---|---|---|---|---|
| Receita orçada | Objetivo de receita | Soma do orçamento | Orçamento | € | D L, categoria | Mensal, não existe por produto |
| Desvio orçamental | Distância ao objetivo | Receita líquida − orçada | Vendas, Devoluções, Orçamento | € | D L, categoria | O orçamento é o ano anterior mais 6 % |
| Desvio orçamental % | O mesmo, em percentagem | Desvio / orçada | Idem | % | D L, categoria | |
| Cumprimento do objetivo % | Parte do objetivo atingida | Receita líquida / orçada | Idem | % | D L, categoria | |

## Segmentos

Calculados em SQL (`sql/03_mart/02_segmentos.sql`), como atributos do cliente e do produto. São de 31/12/2025, seja qual for o ano escolhido no filtro.

| Segmento RFM | Regra (notas de 1 a 5, por quintos, nos três anos) |
|---|---|
| Melhores clientes | R de 4 ou 5 e F + M de pelo menos 8 |
| Recentes, a desenvolver | R de 4 ou 5 e F + M abaixo de 8 |
| Regulares | R igual a 3 |
| Em risco | R de 1 ou 2 e F + M de pelo menos 6 |
| Inativos | R de 1 ou 2 e F + M abaixo de 6 |

R: última compra. F: número de vendas. M: receita depois de devoluções. Quem nunca comprou fica em "Sem compras".

Classe ABC: pela receita líquida de 2025. A são os produtos que fazem os primeiros 80 %, B até 95 %, C os restantes.

## Simulação

Estimativas, sem consulta de referência em SQL. Com tudo a zero são iguais aos valores reais.

| Medida | O que diz | Pressupostos |
|---|---|---|
| Receita simulada, Custo simulado, Lucro bruto simulado | Resultado com outro preço, custo, desconto ou volume | A mudança é igual em todos os produtos. A taxa de devolução não muda |
| Lucro líquido simulado | Lucro líquido com a mesma mudança | Despesas e campanhas iguais. IRC de 20 % em 2025 e 21 % antes |
| Impacto no lucro bruto | Diferença entre o simulado e o real | Preço e volume são independentes |
