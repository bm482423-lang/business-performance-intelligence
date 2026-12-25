# Registo de decisões

As decisões 1 a 12 foram aprovadas pelo bruno em 25/12/2026, com o plano. As seguintes são técnicas e reversíveis.

| # | Decisão | Porquê | Alternativa rejeitada |
|---|---|---|---|
| 1 | Projeto numa subpasta própria de `projeto 2` | Separado dos outros projetos e pronto para o Git | Usar uma pasta já existente |
| 2 | PostgreSQL instalado no Windows | Gasta menos memória | Docker, pesado para 4 GB |
| 3 | PostgreSQL 17 | Versão estável; o projeto não precisa de novidades da 18 | Versão 18 |
| 4 | Power BI em modo Import | Permite desligar o PostgreSQL depois de atualizar | DirectQuery, que exige os dois sempre ligados |
| 5 | Criar o relatório em formato PBIP e guardar como .pbix | É texto, por isso pode ser escrito e comparado no Git | Construir tudo à mão no Power BI |
| 6 | Dados de 2023 a 2025 | Três anos fechados, comparações justas | Incluir 2026, ainda incompleto |
| 7 | Stock por mês no Power BI, movimentos no `core` | Stock diário daria até 17,5 milhões de linhas (1 000 produtos x 16 locais x 1 096 dias) | Saldo diário |
| 8 | `dim_categoria` separada | O orçamento é por categoria | Repetir o orçamento por produto, o que duplicaria valores |
| 9 | Regras de negócio no SQL, não no Power Query | Uma só versão de cada regra, fácil de testar | Dividir as regras pelas duas ferramentas |
| 10 | Reconciliação feita a partir do `core` | É independente da estrela que o Power BI lê | Comparar o Power BI com o próprio `mart` |
| 11 | Lucro líquido só ao nível da empresa | O IRC é da empresa. Reparti-lo por loja daria falsa precisão | IRC por loja |
| 12 | Não usar o Python e o Git internos do Codex | Podem mudar com uma atualização | Aproveitar essas cópias |
| 13 | Continuar sem a skill ECC (decisão do bruno, 25/12/2026) | Planeamento e revisão estão cobertos por outras skills | Instalar o pacote |
| 14 | Erros plantados são linhas a mais | Sabe-se o total exato esperado depois da limpeza | Estragar linhas certas |
| 15 | Utilizador próprio `bpi` na base de dados | A palavra-passe do bruno nunca fica guardada | Usar o utilizador `postgres` |
| 16 | Gerar 12 % de procura a mais | Parte perde-se por falta de stock; garante pelo menos 100 000 vendas | Número exato de vendas |
| 17 | As medidas ficam vazias quando um filtro não se aplica | Evita mostrar o total da empresa como se fosse de um produto | Mostrar sempre um valor |
| 18 | Retorno sobre custos em vez do ROI clássico | Não há dados do capital investido | Inventar um valor de capital |
| 19 | Novo cliente = primeira compra de quem se registou desde 2023 | Quem já era cliente não conta como novo | Primeira compra nos dados |
| 20 | O modelo do Power BI é gerado por `src/modelo_pbi.py` | As relações vêm das chaves da base de dados, sem cópias à mão | Criar relações no Power BI |
| 21 | As páginas são geradas por `src/relatorio` | Ficam em texto, repetem o mesmo estilo e podem ser refeitas | Desenhar tudo à mão no Power BI |
| 22 | Um só ano escolhido de cada vez, com 2025 à partida | As comparações com o ano anterior ficam sempre certas | Permitir vários anos |
| 23 | O detalhe das transações mostra vendas antes de devoluções | Uma devolução não se liga a uma linha da lista sem a repetir | Repartir as devoluções pelas linhas |
| 24 | Na simulação, preço e volume são independentes | Não há dados para estimar como os clientes reagem ao preço | Inventar uma elasticidade |
| 25 | O `BPI.pbix` fica no Git, com os dados | São 7,3 MB de dados fictícios e abre sem base de dados | Só o projeto em texto, que obriga a instalar o PostgreSQL |
| 26 | RFM e ABC são atributos fixos em 31/12/2025 | Uma só versão, fácil de explicar e de conferir | Recalcular em DAX a cada filtro, mais pesado e difícil de testar |
| 27 | Anomalias pela mediana e desvio absoluto mediano, limite 3,5 | Um valor extremo não esconde os outros | Média e desvio-padrão |
| 28 | Lojas comparadas com a loja física típica do mesmo trimestre | O online cresce muito mais e distorcia a média da empresa | Comparar com o total da empresa |
| 29 | Encomendas dos últimos 60 dias fora da análise de atrasos | Das mais recentes só se conhecem as que chegaram depressa | Usar todas |
| 30 | Licença MIT e nota sobre o apoio de IA no README | Escolha do bruno em 25/12/2026 | Sem licença |
| 31 | Lições e guião do vídeo fora do repositório público | São preparação pessoal | Publicar tudo |
