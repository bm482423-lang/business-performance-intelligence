# Plano do projeto Business Performance Intelligence

Data: 25/12/2026. Estado: plano aprovado pelo bruno em 25/12/2026. O texto abaixo é o original; o estado atual está em [PROJECT.md](../PROJECT.md).

Quando o PDF e a mensagem do bruno divergem, vale a mensagem.

## 1. Diagnóstico do PC (medido em 25/12/2026)

| Item | O que encontrei | Consequência |
|---|---|---|
| Sistema | Windows 10 Home 64 bits (19045) | Cumpre o mínimo do Power BI Desktop |
| Processador | Intel i7-4510U, 2 núcleos | Suficiente, uma tarefa pesada de cada vez |
| Memória | 3,89 GB no total, **0,38 GB livres** com o Claude aberto | **Risco principal** |
| Disco C: | SSD, 137 GB livres de 223 GB | Sem problema |
| Ecrã | **1366 x 768**, um monitor | **Abaixo do mínimo do Power BI (1440 x 900)** |
| Excel | Microsoft 365, com Power Pivot | Serve para validação e como plano B |
| .NET, Edge, WebView2 | Presentes e em versão suficiente | Sem problema |
| Python, PostgreSQL, Git, Power BI Desktop | **Não instalados** | Precisam de autorização |

O `python.exe` que o Windows mostra é só um atalho para a loja. Existem cópias de Python e Git dentro da pasta privada do Codex, mas não as vou usar: podem mudar ou desaparecer com uma atualização do Codex.

### Instalações propostas (todas gratuitas)

| Programa | Versão consultada | Transferência | Quando |
|---|---|---|---|
| Python | 3.13.17 | 29 MB | Fase 2 |
| PostgreSQL | 17.12 | 397 MB | Fase 2 |
| Git | 2.56.1 | 72 MB | Fase 2 |
| Power BI Desktop | dezembro de 2026 | 623 MB | Início da fase 2, só para testar se corre bem |

Total: cerca de 1,1 GB. Bibliotecas de Python: `numpy`, `psycopg`, `openpyxl` e `pytest`, num ambiente isolado dentro do projeto.

O DAX Studio não é obrigatório. Só o proponho se for preciso medir a velocidade das medidas.

### Skills

| Skill | Situação |
|---|---|
| find-skills, writing-plans, dataviz, xlsx, humanizer, caveman | Disponíveis |
| finance:variance-analysis, finance:financial-statements | Disponíveis |
| design:design-critique, design:accessibility-review | Disponíveis |
| **ECC** | **Não está disponível.** Uso as skills de planeamento e revisão que existem |
| SQL, PostgreSQL, Power BI, DAX | Nenhuma nas skills da conta. Ainda não procurei no catálogo público; instalar uma nova exige autorização |

## 2. O que pode bloquear

| # | Risco | O que faço | Se falhar |
|---|---|---|---|
| 1 | **Ecrã pequeno.** A Microsoft avisa que há controlos do Power BI que ficam fora do ecrã | Testar logo no início da fase 2, com a escala do Windows a 100 %. Um monitor ou uma televisão por HDMI, com pelo menos 1440 x 900, resolve | Usar outro PC só para a fase 4 |
| 2 | **Memória.** O Power BI pede 2 GB livres | Fechar o Claude, o Edge e o ChatGPT quando o Power BI estiver aberto. Modo Import. PostgreSQL ligado só durante a atualização | Ficar com o conjunto reduzido no PC e usar o completo noutro |
| 3 | **Ficheiro .pbix.** Não é um formato que eu possa escrever diretamente | Criar o projeto em formato de texto (PBIP), que o Power BI abre. O bruno abre, atualiza e guarda como .pbix | Passos manuais, um a um |
| 4 | **Palavra-passe do PostgreSQL** | É o bruno que a escolhe e escreve. Nunca fica nos ficheiros do projeto | Não se aplica |
| 5 | **GitHub** | O projeto fica local até haver autorização para publicar | Não se aplica |

Sobre o risco 3: o formato PBIP guarda o modelo, as medidas e as páginas em ficheiros de texto. A Microsoft suporta a edição externa destes ficheiros. Ainda não o testei neste PC, por isso trato-o como hipótese e não como garantia.

Plano B se o Power BI não correr de todo: provar o modelo e as medidas DAX no Power Pivot do Excel. Não substitui o dashboard, mas evita ficar parado.

## 3. Arquitetura

```text
Python (semente fixa) -> CSV e Excel -> PostgreSQL -> Power BI (Import) -> 7 páginas
                                         |  staging: dados tal como chegam
                                         |  quality: erros encontrados
                                         |  core:    tabelas relacionais limpas
                                         |  mart:    esquema em estrela
                                         +-> consultas SQL independentes -> conferem os KPIs
```

- **staging**: tudo entra como texto, sem corrigir nada.
- **quality**: cada linha com problema fica registada, com a regra que falhou e a decisão tomada.
- **core**: modelo relacional com chaves primárias e estrangeiras.
- **mart**: modelo em estrela, o único que o Power BI lê.

O Power Query fica com pouco trabalho: ligar, definir tipos e escolher colunas. As regras de negócio ficam no SQL, para existirem num só sítio.

## 4. Pastas

Raiz: `C:\Users\bruno\Desktop\projeto 2\business-performance-intelligence`

```text
business-performance-intelligence/
  PROJECT.md  README.md  ROADMAP.md  DECISOES.md
  config/      tamanhos (reduzido e completo) e semente
  data/        raw/ (gerado, fora do Git)   sample/ (amostra pequena)
  src/         gerador de dados e carregamento (Python)
  sql/         01_schema/  02_quality/  03_mart/  04_analises/  05_reconciliacao/
  powerbi/     projeto PBIP, tema, medidas DAX, passos manuais
  excel/       validação complementar
  tests/       testes automáticos
  docs/        plano, dicionário de dados, KPIs, relatório, aprendizagem/
  evidencias/  resultados dos testes, por data
```

## 5. Dados

Empresa fictícia de retalho. Período: 01/01/2023 a 31/12/2025, três anos fechados, para que as comparações anuais sejam justas.

| | Reduzido | Completo (PDF) |
|---|---|---|
| Vendas (transações) | 5 000 | 100 000 |
| Lojas físicas + online | 15 + 1 | 15 + 1 |
| Produtos | 200 | 1 000 |
| Clientes | 1 000 | 10 000 |
| Fornecedores | 20 | 50 |
| Anos | 3 | 3 |

O modelo e o código são os mesmos. Só muda o ficheiro de configuração.

Regras de geração: sazonalidade (Natal, saldos, fins de semana), promoções, custos que variam no tempo, devoluções, reposição de stock e atrasos de fornecedores. Parte das vendas em loja não tem cliente identificado, como na vida real.

**Problemas de negócio plantados.** Os dados terão alguns, por exemplo subida de custos numa categoria. Ficam descritos à parte, para se poder verificar se a análise os encontra. Os números do exemplo do PDF não serão reproduzidos.

**Erros de dados plantados.** O gerador introduz um número conhecido de erros (nulos, duplicados, datas impossíveis, preços negativos, chaves inexistentes). Assim é possível provar que os testes os apanham.

## 6. Modelo de dados

### Tabelas de factos

| Tabela | Uma linha representa | Linhas no completo (estimativa) |
|---|---|---|
| `fct_vendas` | Um produto numa venda | 250 000 |
| `fct_devolucoes` | Um produto devolvido | 12 000 |
| `fct_stock_mensal` | Um produto, num local, no fim de um mês | 350 000 |
| `fct_rececoes` | Um produto numa encomenda a fornecedor | 40 000 |
| `fct_despesas` | Um tipo de despesa, num local, num mês | 6 000 |
| `fct_orcamento` | Uma categoria, num local, num mês | 6 000 |
| `fct_campanha_custos` | Uma campanha, num canal, num mês | 200 |

### Dimensões

`dim_data`, `dim_produto`, `dim_categoria`, `dim_cliente`, `dim_local`, `dim_canal`, `dim_fornecedor`, `dim_campanha`, `dim_colaborador` e `dim_tipo_despesa`.

| | data | produto | categoria | cliente | local | canal | fornecedor | campanha | colaborador | tipo despesa |
|---|---|---|---|---|---|---|---|---|---|---|
| Vendas | sim | sim | via produto | sim | sim | sim | | sim | sim | |
| Devoluções | sim | sim | via produto | sim | sim | sim | | | | |
| Stock mensal | sim | sim | via produto | | sim | | | | | |
| Receções | sim | sim | via produto | | sim | | sim | | | |
| Despesas | sim | | | | sim | | | | | sim |
| Orçamento | sim | | sim | | sim | | | | | |
| Custos de campanha | sim | | | | | sim | | sim | | |

Regras do modelo:

- As relações são de um para muitos e filtram só num sentido, da dimensão para o facto. Os factos nunca se ligam entre si. Isto evita relações ambíguas e valores duplicados.
- `dim_categoria` está separada porque o orçamento é feito por categoria e não por produto. É um pequeno desvio à estrela pura, assumido e explicado.
- O número da venda fica dentro de `fct_vendas`, para contar encomendas e permitir o drill-through até à transação.
- Clientes por identificar usam uma linha própria, "Não identificado". Não são apagados nem contam para a retenção.
- O `core` guarda também os movimentos de stock. O Power BI recebe só os saldos mensais e os dias em rutura, para poupar memória.

### Regras de cálculo

| Tema | Decisão |
|---|---|
| IVA | Todos os valores de análise são sem IVA |
| Receita líquida | Vendas menos descontos menos devoluções |
| Data da devolução | Conta no dia da devolução, não no da venda |
| Lucro bruto | Receita líquida menos custo das mercadorias vendidas (já sem as devolvidas) |
| Resultado operacional | Lucro bruto menos despesas operacionais, incluindo campanhas |
| Lucro líquido | Resultado operacional menos IRC estimado. **Só ao nível da empresa** |
| Lojas | Mostra-se primeiro o resultado com custos diretos. Os custos centrais, repartidos pela receita, aparecem à parte |
| Divisão por zero | Resultado vazio, nunca zero |
| Períodos incompletos | Comparam-se só os mesmos dias, com aviso |
| ROAS | Receita atribuída a dividir pelo investimento publicitário. É atribuição e não prova de causa |
| CLV | Estimativa, com os pressupostos visíveis na página |

Limitação assumida: 100 000 vendas em três anos é pouco para 15 lojas reais. As despesas serão geradas à escala desse volume.

## 7. Páginas do Power BI

1. Visão geral executiva
2. Análise financeira
3. Vendas e desempenho comercial
4. Clientes
5. Stock e operações
6. Marketing e campanhas
7. Simulação de decisões

Além das sete, o PDF pede uma página de metodologia e o detalhe até à transação (drill-through). Ficam como páginas de apoio.

## 8. Fases e critérios de aceitação

| Fase | Entrega | Está concluída quando |
|---|---|---|
| 1. Diagnóstico | Este plano | O bruno disser que sim |
| 2. Dados | Gerador, base de dados, testes de qualidade | A mesma semente gera ficheiros iguais. **Todos** os erros plantados são apanhados e registados. Nenhuma chave fica por resolver no `core`. Stock inicial + movimentos = stock final em todos os casos. Passa no reduzido e depois no completo |
| 3. SQL e modelo | Estrela, consultas, dicionário de KPIs, DAX | Os totais do `mart` são iguais aos do `core`, ao cêntimo. Cada KPI tem definição completa, medida DAX e consulta SQL independente |
| 4. Power BI | Sete páginas, páginas de apoio, tema | Cada KPI confere com o SQL no total e em pelo menos três filtros: 0,01 € nos valores e 0,01 pontos percentuais nas percentagens. Filtros, navegação e drill-through testados um a um. Contraste mínimo de 4,5:1 no texto |
| 5. Análises | RFM, ABC, anomalias, What-if, estudo de caso | Cada conclusão aponta para uma consulta. Com as simulações a zero, os valores são iguais aos reais. Pressupostos e limites visíveis |
| 6. Portefólio | Relatório, README, resumo em inglês, guião | O projeto é refeito do zero só com as instruções. Não há segredos nos ficheiros. Publicação só com autorização |

Em todas as fases registo o tempo de carregamento e a memória usada, sem prometer valores antes de medir.

As consultas de reconciliação leem o `core` e não o `mart`. Se lessem as mesmas tabelas do Power BI, um erro na estrela passaria despercebido.

## 9. Plano detalhado da fase 2

| # | Tarefa | Ficheiros | Como se prova |
|---|---|---|---|
| 1 | Instalar os programas, um de cada vez | `docs/INSTALACAO.md` | Cada programa responde com a sua versão |
| 2 | Testar o Power BI vazio neste ecrã e com esta memória | `evidencias/` | O bruno confirma que consegue ver e fechar as janelas |
| 3 | Criar configuração e testes do gerador | `config/`, `tests/test_gerador.py` | Os testes falham antes de o gerador existir |
| 4 | Gerar dimensões e vendas | `src/gerador/` | Duas execuções dão ficheiros iguais |
| 5 | Gerar devoluções, stock, compras, despesas, orçamento e campanhas | `src/gerador/` | O stock fecha em todos os produtos e locais |
| 6 | Plantar os erros e guardar a lista de controlo | `src/gerador/erros.py` | O número de erros é igual ao configurado |
| 7 | Criar os esquemas e carregar o `staging` | `sql/01_schema/`, `src/carregar.py` | Linhas no ficheiro = linhas na tabela |
| 8 | Regras de qualidade e passagem ao `core` | `sql/02_quality/` | Linhas carregadas = aceites + rejeitadas. Erros plantados = erros apanhados |
| 9 | Repetir com 100 000 vendas | `evidencias/` | Os mesmos testes passam. Tempo e memória registados |
| 10 | Documentar dados e lição da fase | `docs/` | Dicionário cobre todas as colunas |

Configuração prevista do PostgreSQL para esta memória: `shared_buffers` 128 MB, `work_mem` 16 MB, 20 ligações no máximo, acesso só a partir deste PC e arranque manual.

## 10. Fontes

- [Requisitos do Power BI Desktop](https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop)
- [Formato de texto dos relatórios Power BI](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report)
- [Ligação do Power BI ao PostgreSQL](https://learn.microsoft.com/en-us/power-query/connectors/postgresql)
- [PostgreSQL para Windows](https://www.postgresql.org/download/windows/)
