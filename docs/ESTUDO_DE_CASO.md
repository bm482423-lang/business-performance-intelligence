# Estudo de caso: vendemos mais e ganhámos menos

*Empresa fictícia, dados gerados por computador. As consultas estão em `sql/04_analises/04_estudo_de_caso.sql` e os resultados em `evidencias/fase-5.txt`. O número entre parênteses é o da consulta.*

## O problema

Em 2025 a receita subiu 9,4 %, para 2 398 167 €. O lucro líquido caiu 26,2 %, de 168 207 € para 124 084 €. São menos 44 122 € (1).

## Para onde foi o lucro

Decompus a diferença produto a produto. A soma das parcelas dá exatamente a queda do lucro (2).

| Fator | Efeito no lucro |
|---|---:|
| Preço de tabela mais alto | +72 145 € |
| Mais unidades vendidas | +44 722 € |
| Produtos novos ou que deixaram de se vender | +33 807 € |
| Composição das vendas | -1 581 € |
| Devoluções | -3 537 € |
| Custos centrais | -5 917 € |
| Despesas das lojas e do online | -32 765 € |
| Investimento em campanhas | -44 394 € |
| Descontos | -48 176 € |
| Custo dos produtos | -72 117 € |
| Menos IRC | +13 692 € |
| **Total** | **-44 122 €** |

O crescimento existiu. O problema foi o que custou vender: descontos e campanhas tiraram 92 571 € e a subida do custo dos produtos anulou a subida dos preços.

## Quatro casos que os dados mostram

**1. A campanha Semana Louca deu prejuízo.** Teve 35 % de desconto e custou 42 846 €. As vendas com esse desconto deixaram 6 074 € de lucro bruto. A diferença é de -36 773 € (5). Só esta campanha deu 51 268 € dos 85 495 € de descontos do ano (4).

Nos mesmos dias de 2024 venderam-se menos 1 272 unidades, mas ganhou-se mais: 71 869 € de lucro bruto, contra 31 506 € (6).

**2. Casa e Cozinha perdeu margem.** Passou de 44,0 % para 35,1 % (8). O custo tirou 34 112 € e o preço só devolveu 10 670 € (3). A margem está fora do habitual desde março de 2025 (11).

**3. A loja de Setúbal está a cair.** A receita desceu 16,7 % e o resultado direto passou de 17 366 € para 6 548 € (9). No terceiro trimestre cresceu 32 pontos menos do que a loja típica (11).

**4. O Fornecedor 001 atrasa-se.** Só 20,8 % das entregas chegaram a tempo, contra 59,7 % em 2024. O prazo médio subiu de 10,0 para 12,9 dias. A taxa de rutura dos seus produtos passou de 1,92 % para 2,39 %, enquanto a dos outros ficou quase igual (10). O efeito nas vendas parece pequeno, mas os dados não registam a procura perdida.

## O que recomendo

| Decisão | Impacto estimado por ano, antes de IRC | Risco | Alternativa |
|---|---|---|---|
| Não repetir a Semana Louca neste formato | +36 773 €, se nenhuma dessas vendas acontecesse sem a campanha | Perder clientes que vieram pelo desconto | Repetir com 15 % a 20 % de desconto e um limite de investimento, num grupo de lojas, e comparar com as restantes |
| Subir 5 % o preço em Casa e Cozinha | +17 495 €, se o volume não mudar | Perder volume. O ganho desaparece se cair 12,5 % | Renegociar o custo com os fornecedores |
| Investigar Setúbal antes de decidir | Por calcular | Agir sem conhecer a causa | Rever horário, equipa, concorrência e renda |
| Exigir um plano ao Fornecedor 001 | Por calcular | Ficar dependente de um fornecedor | Encomendar mais cedo ou ter um segundo fornecedor |

As duas primeiras somam 54 268 €. Depois de IRC a 20 % são cerca de 43 414 €, quase toda a queda do lucro. É uma conta de impacto sobre 2025 e não uma previsão.

**Não fecharia Setúbal com base nestes números.** Depois de repartir os custos da sede, a loja parece perder 2 496 €. Mas fechá-la não elimina esses custos: a empresa ficava sem os 6 548 € que a loja ainda contribui.

**Clientes a recuperar.** Há 1 368 clientes em risco: já compraram com frequência e pararam. Nos três anos compraram 918 499 €, antes de devoluções (12). Sugiro começar por um contacto de baixo custo e medir quantos voltam.

**Stock a rever.** Os 311 produtos da classe C fazem 5 % da receita e ocupam 44 615 € de stock médio, 10 % do total (12).

## O que estes números não provam

- A decomposição diz quanto pesou cada fator. Não diz porque é que o custo subiu ou porque é que Setúbal perde vendas.
- A ordem dos fatores (quantidade, composição, preço, desconto, custo) é uma convenção. Outra ordem repartia de forma diferente os efeitos que se cruzam.
- Os 36 773 € partem da hipótese mais favorável à campanha: que nenhuma dessas vendas existiria sem ela. Parte dos clientes teria comprado sem desconto. Se o lucro bruto desses dias tivesse crescido como de janeiro a abril (6, 7), a campanha teria custado mais 46 826 € em lucro bruto, além do investimento. Também é uma comparação e não uma prova. Compras futuras de clientes ganhos com a campanha não estão contadas.
- Preço e volume são tratados como independentes, porque os dados não mostram como os clientes reagem.
- As anomalias usam uma regra estatística. Com centenas de séries, algumas aparecem por acaso: das 7 de fornecedores, só as 4 do Fornecedor 001 se repetem.
- O segmento RFM e a classe ABC são de 31/12/2025. Um cliente novo tem poucas compras e por isso não aparece logo entre os melhores.
