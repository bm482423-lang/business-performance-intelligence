# Business Performance Intelligence

Uma empresa de retalho vendeu mais 9,4 % em 2025 e ganhou menos 26,2 %. Este projeto descobre porquê, com PostgreSQL, SQL, Power BI e DAX.

A empresa é fictícia: 15 lojas, um canal online e três anos de dados gerados por código, com semente fixa. Não representa nenhuma empresa ou pessoa real.

*[English summary](docs/SUMMARY_EN.md)*

![Visão geral do dashboard](evidencias/relatorio/visao-geral.jpg)

## O que descobri

- Uma campanha com 35 % de desconto custou 42 846 € e deixou 6 074 € de lucro bruto.
- Em Casa e Cozinha o custo subiu e o preço quase não acompanhou. A margem caiu de 44,0 % para 35,1 %.
- A loja de Setúbal perdeu 16,7 % da receita, mas ainda contribui para pagar os custos da sede. Fechá-la baixava o lucro.

| Finanças | Clientes |
|---|---|
| ![Finanças](evidencias/relatorio/financas.jpg) | ![Clientes](evidencias/relatorio/clientes.jpg) |

As outras páginas estão em `evidencias/relatorio`.

O raciocínio completo está no [estudo de caso](docs/ESTUDO_DE_CASO.md). Para a versão curta, há um [relatório executivo](docs/RELATORIO_EXECUTIVO.md).

## Como funciona

```
Gerador em Python  ->  CSV e Excel  ->  PostgreSQL                          ->  Power BI
(semente fixa)                          staging > quality > core > mart         84 medidas DAX, 7 páginas
```

| Parte | O que faz |
|---|---|
| `src/gerador` | Cria 110 344 vendas com sazonalidade, stock, devoluções e campanhas. Mistura erros de propósito |
| `sql/02_quality` | Encontra os erros, regista-os e deixa-os de fora. Nada é corrigido em silêncio |
| `sql/03_mart` | Esquema em estrela: 10 dimensões e 7 tabelas de factos |
| `sql/04_analises` | Consultas de rentabilidade, RFM, ABC, anomalias e decomposição do lucro |
| `powerbi` | O relatório (`BPI.pbix`) e o mesmo relatório em texto, para o Git |
| `tests` | Testes de dados e comparação entre DAX e SQL |

## Como sei que os números estão certos

- Cada KPI foi escrito duas vezes, em DAX e em SQL, a partir de tabelas diferentes. São 37 KPIs em 6 combinações de filtros: 222 comparações, nenhuma diferente. Em 43 o KPI não se aplica ao filtro e fica vazio dos dois lados.
- 35 testes automáticos verificam a carga, o stock, a estrela e as análises.
- A decomposição do lucro soma exatamente a queda real.

As provas estão em `evidencias`. O que ainda não foi testado está em [PROJECT.md](PROJECT.md).

## Ver ou reproduzir

Para ver, abre `powerbi/BPI.pbix` no Power BI Desktop. Já traz os dados.

Para refazer tudo do zero em Windows, segue a [instalação](docs/INSTALACAO.md). Funciona num PC com 4 GB de memória.

## Documentos

- [Dicionário de KPIs](docs/KPIS.md)
- [Dados, regras e simplificações](docs/DADOS.md)
- [Plano, arquitetura e modelo de dados](docs/PLANO.md)
- [Registo de decisões](DECISOES.md)
- [Fases](ROADMAP.md) e [guião do vídeo](docs/GUIAO_VIDEO.md)

Projeto de portefólio, desenvolvido com apoio de ferramentas de IA. Licença [MIT](LICENSE).
