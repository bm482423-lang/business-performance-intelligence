# PROJECT.md: ponto de situação

Ler este ficheiro primeiro, seja no Claude ou no Codex. Atualizar no fim de cada sessão.

## Onde ficámos

- **Fase atual:** 4 terminada e testada. Segue-se a 5.
- **Próximo passo:** fase 5. Criar RFM e ABC em SQL, na estrela, e mostrá-los nas páginas Clientes e Stock. Depois anomalias, simulações e estudo de caso.
- **Para mudar o relatório:** fechar o Power BI, alterar `src/relatorio` ou `powerbi/medidas.dax` e correr `reabrir_powerbi.ps1`. No fim, guardar de novo como .pbix.
- **Última atualização:** 25/12/2026.

## Estado

| | |
|---|---|
| Feito e testado | Fases 1 a 4. SQL com 31 testes. 37 KPIs em 6 contextos: 222 comparações entre DAX e SQL, nenhuma diferente. Páginas, filtro de loja, navegação, dica, detalhe e simulação vistos no Power BI (`evidencias/fase-4.txt`) |
| Feito, por testar | Reabrir o `BPI.pbix`. Filtros de trimestre, canal e categoria escolhidos com o rato. Leitor de ecrã e teclado |
| Pendente | Fases 5 e 6 (RFM e ABC ainda não estão nas páginas) |

## Objetivo

Projeto de Business Intelligence para portefólio, para vagas de início de carreira de Business Analyst, Data Analyst ou BI Analyst. O bruno tem de o conseguir explicar sem ajuda da IA. Foco em SQL, modelo de dados, Power BI e DAX.

## Regras

- Português de Portugal e linguagem simples.
- Independente do Retail AI Intelligence e do Executive Decision Intelligence Engine: não os alterar nem copiar nada deles.
- Não criar uma aplicação web.
- Pedir autorização antes de instalar, fazer downloads grandes, gastar dinheiro, usar contas ou credenciais, publicar ou apagar.
- Só dados fictícios, ou públicos com licença adequada.
- Cada KPI do Power BI confere com uma consulta SQL independente.
- Erros nos dados são registados, nunca corrigidos em silêncio.
- Nada é dado como feito sem teste. Não inventar percentagens de progresso.
- Correlação não é causa. Mostrar os pressupostos das estimativas.
- No fim de cada fase: explicação curta, exemplo, exercício e três perguntas de entrevista.
- PC com 4 GB de memória: uma tarefa pesada de cada vez.

## Documentos

- [Plano completo](docs/PLANO.md)
- [Dados, regras e dicionário](docs/DADOS.md)
- [Fases](ROADMAP.md)
- [Decisões](DECISOES.md)
- [Instalação e carregamento](docs/INSTALACAO.md)
- [Dicionário de KPIs](docs/KPIS.md)
- Lições: [fase 1](docs/aprendizagem/fase-1.md), [fase 2](docs/aprendizagem/fase-2.md), [fase 3](docs/aprendizagem/fase-3.md), [fase 4](docs/aprendizagem/fase-4.md)
