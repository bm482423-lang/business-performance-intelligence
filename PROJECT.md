# PROJECT.md: ponto de situação

Ler este ficheiro primeiro, seja no Claude ou no Codex. Atualizar no fim de cada sessão.

## Onde ficámos

- **Fase atual:** fases 5 e 6 escritas. Falta o último passo no Power BI e publicar.
- **Próximo passo:** no Power BI, aplicar as alterações pendentes, ver as páginas Clientes e Stock (têm quadros novos), guardar e gravar de novo como `BPI.pbix`. O .pbix atual ainda é o da fase 4. Depois, trocar as imagens de `evidencias/fase-4` por imagens novas. Publicar só com autorização do bruno, depois de escolher a licença.
- **Para mudar o relatório:** fechar o Power BI, alterar `src/relatorio` ou `powerbi/medidas.dax` e correr `reabrir_powerbi.ps1`. No fim, guardar de novo como .pbix.
- **Última atualização:** 25/12/2026.

## Estado

| | |
|---|---|
| Feito e testado | Fases 1 a 4. O projeto refaz-se numa pasta nova com os mesmos números (`evidencias/fase-6.txt`). RFM e ABC refeitos em Python a partir do `core`, iguais. A decomposição soma a queda do lucro. 35 testes. DAX igual ao SQL em 222 comparações e em 10 segmentos e classes |
| Feito, por testar | Aspeto dos quadros RFM (Clientes) e ABC (Stock) no Power BI. Reabrir o `BPI.pbix`. Filtros de trimestre, canal e categoria escolhidos com o rato. Leitor de ecrã e teclado |
| Pendente | Licença, publicação no GitHub e gravação do vídeo |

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
- [Relatório executivo](docs/RELATORIO_EXECUTIVO.md), [resumo em inglês](docs/SUMMARY_EN.md), [guião do vídeo](docs/GUIAO_VIDEO.md)
- [Estudo de caso](docs/ESTUDO_DE_CASO.md)
- [Dicionário de KPIs](docs/KPIS.md)
- Lições: [fase 1](docs/aprendizagem/fase-1.md), [fase 2](docs/aprendizagem/fase-2.md), [fase 3](docs/aprendizagem/fase-3.md), [fase 4](docs/aprendizagem/fase-4.md), [fase 5](docs/aprendizagem/fase-5.md), [fase 6](docs/aprendizagem/fase-6.md)
