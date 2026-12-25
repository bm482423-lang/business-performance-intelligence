# Relatório executivo 2025

*Empresa de retalho fictícia, com 15 lojas e um canal online. Dados gerados por computador. Valores sem IVA.*

## Conclusão

A empresa vendeu mais 9,4 % em 2025 e ganhou menos 26,2 %. O lucro líquido foi de 124 084 €, menos 44 122 € do que em 2024. As duas causas que mais pesam são uma campanha que deu prejuízo e o aumento do custo em Casa e Cozinha. Corrigir as duas pode valer cerca de 43 414 € por ano depois de IRC, com os pressupostos indicados abaixo.

## Resultados

| | 2024 | 2025 | Variação |
|---|---:|---:|---:|
| Receita líquida | 2 192 702 € | 2 398 167 € | +9,4 % |
| Lucro bruto | 852 500 € | 877 761 € | +3,0 % |
| Margem bruta | 38,9 % | 36,6 % | -2,3 pp |
| Despesas operacionais, com campanhas | 639 580 € | 722 656 € | +13,0 % |
| Lucro líquido | 168 207 € | 124 084 € | -26,2 % |
| Margem líquida | 7,7 % | 5,2 % | -2,5 pp |

A receita ficou 3,2 % acima do objetivo. O objetivo é de receita e por isso não avisou que o lucro estava a cair.

![Visão geral](../evidencias/relatorio/visao-geral.jpg)

## O que aconteceu

**Descontos e campanhas tiraram 92 571 € ao lucro.** A Semana Louca, de 10 de maio a 8 de junho, custou 42 846 € e deixou 6 074 € de lucro bruto. Nos mesmos dias de 2024 a empresa vendeu menos unidades e ganhou mais do dobro em lucro bruto.

**O custo dos produtos tirou 72 117 €.** Quase metade veio de Casa e Cozinha, onde a margem desceu de 44,0 % para 35,1 %. O preço subiu muito menos do que o custo.

**Setúbal perdeu 16,7 % da receita.** Das 15 lojas, foi a que mais caiu. Ainda contribui com 6 548 € por ano antes dos custos da sede.

**O online cresceu 27,0 %**, contra 4,0 % das lojas. Já faz 27,1 % da receita.

**O Fornecedor 001 entrega a tempo só 20,8 % das vezes.** Em 2024 eram 59,7 %.

## Recomendações

| Prioridade | Decisão | Impacto estimado antes de IRC | Pressuposto |
|---|---|---:|---|
| 1 | Não repetir a Semana Louca neste formato | +36 773 € | Nenhuma dessas vendas aconteceria sem a campanha |
| 2 | Subir 5 % o preço em Casa e Cozinha, começando por alguns produtos | +17 495 € | O volume não muda. O ganho desaparece se cair 12,5 % |
| 3 | Pedir um plano de entregas ao Fornecedor 001 | Por calcular | |
| 4 | Estudar as causas em Setúbal antes de decidir o futuro da loja | Por calcular | |
| 5 | Contactar os 1 368 clientes em risco, com um teste pequeno | Por calcular | |

Também sugiro juntar um objetivo de lucro bruto ao objetivo de receita.

## Limitações

- Os dados são inventados. O valor do projeto está no método e não nas conclusões sobre um mercado real.
- As recomendações 1 e 2 são contas de impacto sobre 2025. Não preveem a reação dos clientes.
- A análise mostra quanto pesa cada fator, mas não prova porque aconteceu.
- O IRC é uma estimativa simples, sem derramas nem benefícios fiscais.
- A procura perdida por falta de stock não fica registada, por isso o efeito dos atrasos pode estar subestimado.

## De onde vêm os números

Cada valor pode ser refeito com as consultas de `sql/04_analises`. O [estudo de caso](ESTUDO_DE_CASO.md) tem a decomposição completa do lucro e indica a consulta de cada número. Os KPIs do Power BI foram comparados com SQL independente: 222 comparações, nenhuma diferente.
