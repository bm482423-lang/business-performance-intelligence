"""As sete páginas, mais metodologia, detalhe das transações e a dica (tooltip)."""
from .pecas import (AZUL, CINZA, ESPACO, LARANJA, LARGURA, MARGEM, SECUNDARIA, TINTA, VERDE, Pagina, dica, expr,
                    juntar, m, obj, sem_valor, serie)

FILTROS = [("Data.ano", "Ano"), ("Data.trimestre", "Trimestre"), ("Local.local", "Loja"), ("Canal.canal", "Canal"),
           ("Categoria.categoria", "Categoria")]
TOPO = 250                    # início dos gráficos, abaixo dos cartões
MEIO = (LARGURA - ESPACO) / 2
FORMATO_EIXO = {"valueAxis": [obj(labelDisplayUnits=1000, labelPrecision=0)]}
EIXO_ZERO = {"valueAxis": [obj(labelDisplayUnits=1000, labelPrecision=0, start=0)]}
ROTULOS = {"labels": [obj(show=True, fontSize=9, color=TINTA)]}


def escolha(ref, valor):
    """Valor escolhido à partida num filtro."""
    tabela, coluna = ref.split(".", 1)
    return {"filter": {"filter": {"Version": 2, "From": [{"Name": "t", "Entity": tabela, "Type": 0}], "Where": [
        {"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": coluna}}],
                              "Values": [[{"Literal": {"Value": f"{valor}L"}}]]}}}]}}}


def parametro(ref, valor):
    """Valor inicial de um parâmetro de simulação: a barra de um só valor usa uma comparação de igualdade."""
    tabela, coluna = ref.split(".", 1)
    return {"filter": {"filter": {"Version": 2, "From": [{"Name": "t", "Entity": tabela, "Type": 0}], "Where": [
        {"Condition": {"Comparison": {"ComparisonKind": 0, "Left": {"Column": {
            "Expression": {"SourceRef": {"Source": "t"}}, "Property": coluna}}, "Right": {"Literal": {"Value": f"{valor}D"}}}}}]}}}


def base(nome, titulo, separador, filtros=True):
    p = Pagina(nome, titulo, separador)
    p.texto("titulo", MARGEM, 0, 900, 46, [titulo], tamanho=18, negrito=True)
    p.junta("navegacao", MARGEM, 46, LARGURA, 32, "pageNavigator", objetos={
        "fill": [obj({"id": "default"}, show=True, fillColor="#FFFFFF"), obj({"id": "selected"}, show=True, fillColor="#0E3D7E")],
        "text": [obj({"id": "default"}, show=True, fontColor=TINTA, fontSize=10),
                 obj({"id": "selected"}, show=True, fontColor="#FFFFFF", fontSize=10, bold=True)],
        "outline": [obj({"id": "default"}, show=True, lineColor="#C5CCD5", weight=1)],
        "pages": [obj(showHiddenPages=False, showTooltipPages=False)]}, alt="Navegação entre páginas")
    if filtros:
        w = (LARGURA - (len(FILTROS) - 1) * ESPACO) / len(FILTROS)
        for i, (ref, rotulo) in enumerate(FILTROS):
            unico = ref == "Data.ano"
            p.junta(f"filtro{i + 1}", MARGEM + i * (w + ESPACO), 84, w, 64, "slicer", {"Values": [(ref, rotulo)]}, {
                "data": [obj(mode="Dropdown")], "selection": [obj(strictSingleSelect=unico, selectAllCheckboxEnabled=not unico)],
                "general": [{"properties": escolha(ref, 2025) if unico else {}}]}, alt=f"Filtro: {rotulo}",
                syncGroup={"groupName": rotulo, "fieldChanges": True, "filterChanges": True})
    return p


def linha_receita(p, x, y, w, h):
    """Receita por mês: este ano, ano anterior e objetivo."""
    a, b, c = m("Receita líquida"), m("Receita ano anterior"), m("Receita orçada")
    p.junta("mensal", x, y, w, h, "lineChart",
            {"Category": ["Data.mes"], "Y": [(a, "Receita"), (b, "Ano anterior"), (c, "Objetivo")]},
            juntar(serie(a, AZUL, strokeWidth=3, lineStyle="solid"), serie(b, CINZA, strokeWidth=2, lineStyle="solid"),
                   serie(c, LARANJA, strokeWidth=2, lineStyle="dashed"), EIXO_ZERO),
            "Receita líquida por mês (milhares de €)", ("Data.mes", "Ascending"))


def executiva():
    p = base("executiva", "Visão geral executiva", "Visão geral")
    p.cartoes(156, [("Receita líquida", "Receita líquida", "Nota receita"), ("Lucro bruto", "Lucro bruto", "Nota lucro bruto"),
                    ("Margem bruta", "Margem bruta %", "Nota margem bruta"), ("Lucro líquido", "Lucro líquido", "Nota lucro líquido"),
                    ("Cumprimento do objetivo", "Cumprimento do objetivo %", "Nota objetivo")])
    linha_receita(p, MARGEM, TOPO, 760, 246)
    p.junta("categorias", MARGEM + 768, TOPO, 464, 246, "clusteredBarChart",
            {"Category": ["Categoria.categoria"], "Y": [m("Variação margem bruta pp")]}, ROTULOS,
            "Variação da margem bruta face ao ano anterior (pp)", (m("Variação margem bruta pp"), "Ascending"), dica("dica"))
    p.junta("alertas", MARGEM, 504, 616, 204, "tableEx", {"Values": [("Alertas.alerta", "Alerta"), (m("Alerta detalhe"), "Casos principais")]},
            {"total": [obj(totals=False)], "values": [obj(wordWrap=True)],
             "columnWidth": [obj({"metadata": "Alertas.alerta"}, value=170), obj({"metadata": m("Alerta detalhe")}, value=420)]}, "Principais alertas")
    p.junta("lojas", MARGEM + 624, 504, 608, 204, "tableEx",
            {"Values": [("Local.local", "Loja"), (m("Receita líquida"), "Receita"), (m("Crescimento receita %"), "Crescimento"),
                        (m("Margem bruta %"), "Margem bruta"), (m("Desvio orçamental %"), "Desvio do objetivo")]}, None,
            "Lojas, da maior queda de receita para o maior crescimento", (m("Crescimento receita %"), "Ascending"))
    return p


def financeira():
    p = base("financeira", "Análise financeira", "Finanças")
    p.cartoes(156, [("Receita líquida", "Receita líquida"), ("Custo das vendas", "Custo das vendas"),
                    ("Despesas operacionais", "Despesas operacionais"), ("Resultado operacional", "Resultado operacional"),
                    ("Lucro líquido", "Lucro líquido"), ("Margem líquida", "Margem líquida %")])
    p.junta("cascata", MARGEM, 226, MEIO, 260, "waterfallChart", {"Category": ["Linhas DR.linha"], "Y": [m("DR cascata")]},
            {"sentimentColors": [obj(increaseFill=VERDE, decreaseFill=LARANJA, totalFill=AZUL)], **FORMATO_EIXO,
             "labels": [obj(show=True, fontSize=9, color=TINTA, labelDisplayUnits=1000, labelPrecision=0)]},
            "Da receita ao lucro líquido (milhares de €)", ("Linhas DR.linha", "Ascending"))
    p.junta("dr", MARGEM + MEIO + ESPACO, 226, MEIO, 260, "tableEx",
            {"Values": [("Linhas DR.linha", "Linha"), (m("DR valor"), "Período"), (m("DR ano anterior"), "Ano anterior"),
                        (m("DR variação"), "Variação"), (m("DR variação %"), "Variação %")]}, {"total": [obj(totals=False)]},
            "Demonstração de resultados", ("Linhas DR.linha", "Ascending"))
    p.junta("lojas", MARGEM, 494, 800, 214, "tableEx",
            {"Values": [("Local.local", "Loja"), (m("Receita líquida"), "Receita"), (m("Lucro bruto"), "Lucro bruto"),
                        (m("Despesas diretas"), "Despesas diretas"), (m("Resultado direto"), "Resultado direto"),
                        (m("Custos repartidos"), "Custos repartidos"), (m("Resultado após repartição"), "Após repartição")]}, None,
            "Resultado por loja, do mais baixo para o mais alto", (m("Resultado direto"), "Ascending"))
    p.texto("criterio", MARGEM + 808, 494, 424, 214, [
        ("Como se imputam os custos", True),
        "Resultado direto: lucro bruto menos rendas, pessoal, energia e logística da própria loja. É a base mais justa para comparar lojas.",
        "Custos repartidos: administração, sistemas e campanhas, divididos pela receita de cada loja. É um critério, não um custo medido.",
        "Lucro líquido: só existe para a empresa inteira. Fica vazio quando se escolhe loja, canal ou categoria.",
        "IRC: estimativa, em 12 partes iguais. Os valores não incluem IVA."], fundo=True)
    return p


def comercial():
    p = base("comercial", "Vendas e desempenho comercial", "Vendas")
    p.cartoes(156, [("Receita líquida", "Receita líquida"), ("Crescimento anual", "Crescimento receita %"), ("Encomendas", "Encomendas"),
                    ("Ticket médio", "Ticket médio"), ("Unidades vendidas", "Unidades vendidas"), ("Desconto médio", "Desconto médio %"),
                    ("Taxa de devolução", "Taxa de devolução %")])
    linha_receita(p, MARGEM, 226, 612, 236)
    p.junta("lojas", MARGEM + 620, 226, 612, 236, "clusteredBarChart", {"Category": ["Local.local"], "Y": [m("Crescimento receita %")]},
            ROTULOS, "Crescimento da receita por loja, do pior para o melhor", (m("Crescimento receita %"), "Ascending"), dica("dica"))
    p.junta("semana", MARGEM, 470, 300, 238, "clusteredColumnChart", {"Category": ["Data.dia_semana"], "Y": [m("Receita líquida")]},
            FORMATO_EIXO, "Receita por dia da semana (milhares de €)", ("Data.dia_semana", "Ascending"), dica("dica"))
    p.junta("categorias", MARGEM + 308, 470, 420, 238, "tableEx",
            {"Values": [("Categoria.categoria", "Categoria"), (m("Receita líquida"), "Receita"), (m("Crescimento receita %"), "Cresc."),
                        (m("Margem bruta %"), "Margem"), (m("Variação margem bruta pp"), "Var. (pp)")]}, None, "Categorias",
            (m("Receita líquida"), "Descending"))
    p.junta("produtos", MARGEM + 736, 470, 496, 238, "tableEx",
            {"Values": [("Produto.produto", "Produto"), (m("Lucro bruto"), "Lucro bruto"), (m("Margem bruta %"), "Margem"),
                        (m("Unidades vendidas"), "Unidades")]}, None, "Produtos, do mais rentável para o menos", (m("Lucro bruto"), "Descending"))
    return p


def clientes():
    p = base("clientes", "Clientes", "Clientes")
    p.cartoes(156, [("Clientes ativos", "Clientes ativos"), ("Novos clientes", "Novos clientes"), ("Encomendas por cliente", "Frequência"),
                    ("Retenção anual", "Retenção %"), ("CLV (estimado)", "CLV estimado"), ("Ticket médio", "Ticket médio")])
    p.junta("novos", MARGEM, 226, MEIO, 236, "clusteredColumnChart", {"Category": ["Data.mes"], "Y": [m("Novos clientes")]}, ROTULOS,
            "Novos clientes por mês", ("Data.mes", "Ascending"))
    p.junta("segmentos", MARGEM + MEIO + ESPACO, 226, MEIO, 236, "tableEx",
            {"Values": [("Cliente.segmento_rfm", "Segmento RFM"), (m("Número de clientes"), "Clientes"), (m("Receita líquida"), "Receita do período"),
                        (m("Peso na receita %"), "Peso"), (m("Receita nos três anos"), "Receita 2023-2025")]}, None,
            "Segmentos de clientes (RFM em 31/12/2025)", (m("Receita nos três anos"), "Descending"),
            filtros=sem_valor("Cliente.segmento_rfm", "Não identificado"))
    p.junta("lista", MARGEM, 470, 800, 238, "tableEx",
            {"Values": [("Cliente.cliente", "Cliente"), ("Cliente.segmento_rfm", "Segmento"), (m("Receita líquida"), "Receita"),
                        (m("Lucro bruto"), "Lucro bruto"), (m("Encomendas"), "Encomendas"), (m("Ticket médio"), "Ticket médio")]}, None,
            "Clientes identificados, do maior lucro bruto para o menor", (m("Lucro bruto"), "Descending"),
            filtros=sem_valor("Cliente.cliente", "Não identificado"))
    p.texto("hipoteses", MARGEM + 808, 470, 424, 238, [
        ("O que é medido e o que é estimado", True),
        "RFM: notas de 1 a 5 para a última compra, o número de compras e o valor, nos três anos. O segmento é o de 31/12/2025, seja qual for o ano escolhido.",
        "Só contam compras de clientes identificados.",
        "Retenção: dos clientes que compraram no ano anterior, quantos voltaram a comprar neste. Pede um ano inteiro.",
        "CLV (estimado): lucro bruto anual por cliente a dividir por (1 - retenção). Supõe margem e retenção constantes."], fundo=True)
    return p


def stock():
    p = base("stock", "Stock e operações", "Stock")
    p.cartoes(156, [("Stock médio (ao custo)", "Stock médio"), ("Rotação por ano", "Rotação de stock"), ("Cobertura (dias)", "Cobertura dias"),
                    ("Taxa de rutura", "Taxa de rutura %"), ("Prazo de entrega (dias)", "Prazo médio de entrega"), ("Entregas a tempo", "Entregas a tempo %")])
    p.junta("evolucao", MARGEM, 226, 390, 236, "clusteredColumnChart", {"Category": ["Data.mes"], "Y": [m("Stock médio")]}, FORMATO_EIXO,
            "Valor do stock no fim de cada mês (milhares de €)", ("Data.mes", "Ascending"))
    p.junta("rutura", MARGEM + 398, 226, 360, 236, "lineChart", {"Category": ["Data.mes"], "Y": [m("Taxa de rutura %")]}, {"valueAxis": [obj(start=0)]},
            "Taxa de rutura por mês", ("Data.mes", "Ascending"))
    p.junta("abc", MARGEM + 766, 226, 466, 236, "tableEx",
            {"Values": [("Produto.classe_abc", "Classe"), (m("Número de produtos"), "Produtos"), (m("Peso na receita %"), "Peso receita"),
                        (m("Stock médio"), "Stock médio"), (m("Cobertura dias"), "Cobertura"), (m("Taxa de rutura %"), "Rutura")]}, None,
            "Classes ABC (A = 80% da receita de 2025)", ("Produto.classe_abc", "Ascending"))
    p.junta("fornecedores", MARGEM, 470, MEIO, 238, "tableEx",
            {"Values": [("Fornecedor.fornecedor", "Fornecedor"), ("Fornecedor.prazo_acordado_dias", "Prazo acordado (dias)"),
                        (m("Prazo médio de entrega"), "Prazo real (dias)"), (m("Entregas a tempo %"), "A tempo")]}, None,
            "Fornecedores, do menos pontual para o mais pontual", (m("Entregas a tempo %"), "Ascending"))
    p.junta("excesso", MARGEM + MEIO + ESPACO, 470, MEIO, 238, "tableEx",
            {"Values": [("Produto.produto", "Produto"), ("Produto.classe_abc", "ABC"), (m("Stock médio"), "Stock médio"), (m("Cobertura dias"), "Cobertura (dias)"),
                        (m("Taxa de rutura %"), "Rutura"), (m("GMROI"), "GMROI")]}, None,
            "Produtos com mais stock parado (cobertura em dias)", (m("Cobertura dias"), "Descending"))
    return p


def marketing():
    p = base("marketing", "Marketing e campanhas", "Marketing")
    p.cartoes(156, [("Investimento", "Investimento em campanhas"), ("Receita atribuída", "Receita atribuída"), ("ROAS", "ROAS"),
                    ("ROI das campanhas", "ROI campanhas %"), ("Aquisição (máximo)", "Custo de aquisição"), ("Desconto médio", "Desconto médio %")])
    a, b = m("Investimento em campanhas"), m("Lucro bruto atribuído")
    p.junta("comparacao", MARGEM, 226, MEIO, 266, "clusteredBarChart",
            {"Category": ["Campanha.campanha"], "Y": [(a, "Investimento"), (b, "Lucro bruto atribuído")]},
            juntar(serie(a, LARANJA), serie(b, AZUL), {"labels": [obj(show=True, fontSize=8, color=TINTA, labelDisplayUnits=1)]}), "Investimento e lucro bruto atribuído, por campanha", (a, "Descending"))
    p.junta("canais", MARGEM + MEIO + ESPACO, 226, MEIO, 266, "clusteredColumnChart",
            {"Category": ["Data.mes"], "Y": [(a, "Investimento"), (b, "Lucro bruto atribuído")]},
            juntar(serie(a, LARANJA), serie(b, AZUL), FORMATO_EIXO), "Investimento e lucro bruto atribuído, por mês (milhares de €)", ("Data.mes", "Ascending"))
    p.junta("tabela", MARGEM, 500, 800, 208, "tableEx",
            {"Values": [("Campanha.campanha", "Campanha"), (a, "Investimento"), (m("Receita atribuída"), "Receita atribuída"),
                        (m("Desconto médio %"), "Desconto"), (m("ROAS"), "ROAS"), (m("ROI campanhas %"), "ROI")]}, None,
            "Campanhas, do pior ROI para o melhor", (m("ROI campanhas %"), "Ascending"),
            filtros=sem_valor("Campanha.campanha", "Sem campanha"))
    p.texto("limites", MARGEM + 808, 500, 424, 208, [
        ("Como ler esta página", True),
        "Receita atribuída são as vendas feitas com desconto de campanha. Não prova que a campanha causou a venda: parte dos clientes teria comprado na mesma.",
        "Um ROAS acima de 1 não chega para ganhar dinheiro. O ROI usa o lucro bruto e por isso é mais exigente.",
        "O custo de aquisição é um máximo, porque as campanhas também servem clientes antigos."], fundo=True)
    return p


def simulacao():
    p = base("simulacao", "Simulação de decisões", "Simulação")
    w = (LARGURA - 3 * ESPACO) / 4
    for i, (tabela, coluna, titulo) in enumerate((("Cenário preço", "Preço (%)", "Preço de venda (%)"), ("Cenário custo", "Custo (%)", "Custo por unidade (%)"),
                                                  ("Cenário desconto", "Desconto (pp)", "Desconto (pontos percentuais)"), ("Cenário volume", "Volume (%)", "Volume vendido (%)"))):
        p.junta(f"parametro{i + 1}", MARGEM + i * (w + ESPACO), 156, w, 102, "slicer", {"Values": [(f"{tabela}.{coluna}", titulo)]},
                {"data": [obj(mode="Single", numericStart=0)], "general": [{"properties": parametro(f"{tabela}.{coluna}", 0)}]}, alt=f"Parâmetro: {titulo}")
    p.cartoes(264, [("Margem bruta atual", "Margem bruta %"), ("Margem bruta simulada", "Margem bruta simulada %"),
                    ("Impacto no lucro bruto", "Impacto no lucro bruto"), ("Lucro líquido simulado", "Lucro líquido simulado")])
    p.junta("quadro", MARGEM, 334, 760, 136, "tableEx",
            {"Values": [("Cenários.cenário", "Cenário"), (m("Cenário receita"), "Receita"), (m("Cenário custo das vendas"), "Custo das vendas"),
                        (m("Cenário lucro bruto"), "Lucro bruto"), (m("Cenário lucro líquido"), "Lucro líquido")]},
            {"total": [obj(totals=False)]}, "Atual e simulado", ("Cenários.cenário", "Ascending"))
    a, b = m("Lucro bruto"), m("Lucro bruto simulado")
    p.junta("categorias", MARGEM, 478, 760, 230, "clusteredColumnChart",
            {"Category": ["Categoria.categoria"], "Y": [(a, "Atual"), (b, "Simulado")]}, juntar(serie(a, CINZA), serie(b, AZUL), FORMATO_EIXO),
            "Lucro bruto por categoria: atual e simulado (milhares de €)", (a, "Descending"))
    p.texto("pressupostos", MARGEM + 768, 334, 464, 374, [
        ("Pressupostos", True),
        "Os quatro parâmetros são independentes. Se subires o preço, o modelo não baixa o volume sozinho: tens de o fazer tu, com o quarto parâmetro.",
        "A alteração aplica-se por igual a todos os produtos dentro dos filtros.",
        "A taxa de devolução, as despesas e as campanhas ficam iguais às atuais.",
        "A diferença de lucro paga IRC à taxa usada nos dados: 20% em 2025 e 21% nos anos anteriores.",
        ("Limites", True),
        "É uma conta de impacto, não uma previsão. Com tudo a zero, o simulado é igual ao atual.",
        "O lucro líquido só aparece sem filtros de loja, canal ou categoria.",
        ("Exemplo de pergunta", True),
        "Se o preço subir 3%, quanto volume posso perder antes de o lucro bruto descer?"], fundo=True)
    return p


def metodologia():
    p = base("metodologia", "Metodologia e atualização dos dados", "Metodologia", filtros=False)
    p.junta("ate", MARGEM, 90, 300, 62, "card", {"Values": [m("Dados até")]}, titulo="Vendas carregadas até")
    p.texto("aviso", MARGEM + 308, 90, 924, 62, [("Dados fictícios", True),
            "Empresa inventada, gerada por computador com semente fixa (2023 a 2025). Os resultados não descrevem nenhuma empresa real."], fundo=True)
    colunas = [
        [("De onde vêm os números", True), "Ficheiros CSV e Excel, carregados em PostgreSQL. As linhas com erros são registadas e ficam de fora. Nada é corrigido em silêncio.",
         "O Power BI lê um esquema em estrela, com dimensões e tabelas de factos.",
         ("Como se conferem", True), "Cada KPI é comparado com uma consulta SQL independente, que lê outras tabelas. O resultado está na pasta evidencias do projeto.",
         ("Atualizar", True), "Base > Atualizar. O PostgreSQL tem de estar ligado."],
        [("Definições principais", True), "Receita líquida: vendas depois de descontos e devoluções, sem IVA.", "Margem bruta: lucro bruto a dividir pela receita líquida.",
         "Ticket médio: receita líquida a dividir pelas encomendas.", "Rotação: custo das vendas anual a dividir pelo stock médio ao custo.",
         "ROAS: receita atribuída a dividir pelo investimento.", "Retorno sobre custos: usa-se no lugar do ROI da empresa, porque não há dados do capital investido.",
         "ABC: pela receita de 2025. A são os primeiros 80%, B até 95%, C os restantes.",
         "O dicionário completo está em docs/KPIS.md."],
        [("Quando um valor fica vazio", True), "Um KPI fica vazio se o filtro não lhe fizer sentido. Por exemplo, não há despesas por produto.",
         "2023 não tem ano anterior, por isso não mostra crescimento.",
         ("Limites dos alertas", True), "Loja: mais de 5% abaixo do objetivo.", "Categoria: margem a cair mais de 2 pontos.", "Campanha: ROI negativo.",
         "Fornecedor: menos de 60% das entregas a tempo.", "São escolhas minhas e podem ser alteradas.",
         ("Estimativas", True), "IRC, CLV, custo de aquisição e simulações."]]
    w = (LARGURA - 2 * ESPACO) / 3
    for i, linhas in enumerate(colunas):
        p.texto(f"coluna{i + 1}", MARGEM + i * (w + ESPACO), 160, w, 548, linhas, tamanho=13, fundo=True)
    return p


def detalhe():
    campos = ["Local.local", "Categoria.categoria", "Produto.produto", "Cliente.cliente", "Data.mes", "Canal.canal", "Campanha.campanha"]
    nomes = ["f_" + c.split(".")[1] for c in campos]
    p = Pagina("detalhe", "Detalhe das transações", type="Drillthrough", visibility="HiddenInViewMode",
               filterConfig={"filters": [{"name": n, "field": expr(c), "type": "Categorical", "howCreated": "Drillthrough"} for n, c in zip(nomes, campos)]},
               pageBinding={"name": "ligacao_detalhe", "type": "Drillthrough", "acceptsFilterContext": "Default",
                            "parameters": [{"name": "p_" + n[2:], "boundFilter": n, "fieldExpr": expr(c)} for n, c in zip(nomes, campos)]})
    p.junta("voltar", MARGEM, 12, 36, 36, "actionButton", objetos={"icon": [obj({"id": "default"}, shapeType="back", lineColor=TINTA)]},
            contentor={"visualLink": [obj(show=True, type="Back")]}, alt="Voltar à página anterior")
    p.texto("titulo", 72, 0, 900, 54, ["Detalhe das transações"], tamanho=18, negrito=True)
    p.cartoes(56, [("Vendas antes de devoluções", "Vendas antes de devoluções"), ("Lucro antes de devoluções", "Lucro antes de devoluções"),
                   ("Encomendas", "Encomendas"), ("Unidades", "Unidades vendidas")])
    p.junta("linhas", MARGEM, 126, LARGURA, 550, "tableEx",
            {"Values": [("Vendas.id_venda", "Venda"), ("Data.data", "Data"), ("Local.local", "Loja"), ("Canal.canal", "Canal"), ("Cliente.cliente", "Cliente"),
                        ("Produto.produto", "Produto"), ("Campanha.campanha", "Campanha"), (m("Unidades vendidas"), "Unidades"),
                        (m("Vendas antes de devoluções"), "Valor"), (m("Lucro antes de devoluções"), "Lucro")]}, None, "Linhas de venda", ("Data.data", "Descending"))
    p.texto("nota", MARGEM, 680, LARGURA, 28, ["As devoluções não estão nesta lista. Por isso, o total é maior do que a receita líquida das outras páginas."])
    return p


def tooltip():
    p = Pagina("dica", "Dica", type="Tooltip", visibility="HiddenInViewMode",
               pageBinding={"name": "ligacao_dica", "type": "Tooltip", "parameters": []})
    p.dados |= {"width": 320, "height": 210, "displayOption": "ActualSize"}
    for i, (t, medida) in enumerate((("Receita líquida", "Receita líquida"), ("Crescimento anual", "Crescimento receita %"),
                                     ("Margem bruta", "Margem bruta %"), ("Encomendas", "Encomendas"))):
        p.junta(f"kpi{i + 1}", 8 + (i % 2) * 154, 8 + (i // 2) * 98, 150, 94, "card", {"Values": [m(medida)]},
                {"labels": [obj(fontSize=14, color=TINTA)]}, titulo=t)
    return p


PAGINAS = [executiva, financeira, comercial, clientes, stock, marketing, simulacao, metodologia, detalhe, tooltip]
