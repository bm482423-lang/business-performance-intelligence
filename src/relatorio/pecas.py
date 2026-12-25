"""Peças comuns das páginas: campos, formatação e tipos de gráfico."""
import json

ESQ = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
TINTA, SECUNDARIA, FUNDO, LINHA = "#1B2430", "#55606E", "#F4F6F8", "#DDE2E8"
AZUL, LARANJA, VERDE, CINZA, VERMELHO = "#257DE0", "#F47230", "#00B894", "#8A93A0", "#C62F30"
MARGEM, LARGURA, ESPACO = 24, 1232, 8


def lit(v):
    """Escreve um valor como o Power BI o guarda na formatação."""
    if isinstance(v, bool):
        t = str(v).lower()
    elif isinstance(v, (int, float)):
        t = f"{v}D"
    else:
        t = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": t}}}


def cor(c):
    return {"solid": {"color": lit(c)}}


def obj(selector=None, **props):
    """Um bloco de formatação. As cores reconhecem-se pelo cardinal."""
    p = {k: cor(v) if isinstance(v, str) and v.startswith("#") else v if isinstance(v, (dict, list)) else lit(v) for k, v in props.items()}
    return {"properties": p} | ({"selector": selector} if selector else {})


def expr(ref):
    """'Medidas.X' é medida; qualquer outra 'Tabela.coluna' é coluna."""
    tabela, prop = ref.split(".", 1)
    return {"Measure" if tabela == "Medidas" else "Column": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": prop}}


def projecao(ref, nome=None):
    p = {"field": expr(ref), "queryRef": ref, "nativeQueryRef": ref.split(".", 1)[1]}
    return p | ({"displayName": nome} if nome else {})


def m(nome):
    return "Medidas." + nome


def sem_valor(ref, valor):
    """Filtro de um só gráfico: tira a linha genérica, por exemplo 'Sem campanha'."""
    tabela, coluna = ref.split(".", 1)
    alvo = {"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": coluna}}
    return [{"name": "sem_" + coluna, "field": expr(ref), "type": "Advanced", "filter": {
        "Version": 2, "From": [{"Name": "t", "Entity": tabela, "Type": 0}],
        "Where": [{"Condition": {"Not": {"Expression": {"Comparison": {
            "ComparisonKind": 0, "Left": alvo, "Right": {"Literal": {"Value": f"'{valor}'"}}}}}}}]}}]


class Pagina:
    def __init__(self, nome, titulo, separador=None, **extra):
        self.nome, self.titulo, self.visuais, self.interacoes = nome, titulo, [], []
        self.dados = {"$schema": ESQ + "page/2.2.0/schema.json", "name": nome, "displayName": separador or titulo,
                      "displayOption": "FitToPage", "height": 720, "width": 1280,
                      "objects": {"background": [obj(color=FUNDO, transparency=0)], "outspace": [obj(color=FUNDO, transparency=0)]}} | extra

    def junta(self, nome, x, y, w, h, tipo, papeis=None, objetos=None, titulo=None, ordem=None, contentor=None,
              alt=None, filtros=None, **extra):
        """papeis: {"Category": ["Data.mes"], "Y": [("Medidas.X", "Nome curto")]}"""
        visual = {"visualType": tipo}
        if tipo == "tableEx":                 # as colunas ocupam a largura toda
            objetos = {"columnHeaders": [obj(columnAdjustment="growToFit")]} | (objetos or {})
        if papeis:
            visual["query"] = {"queryState": {p: {"projections": [projecao(*(r if isinstance(r, tuple) else (r,))) for r in refs]}
                                              for p, refs in papeis.items()}}
            if ordem:
                ref, direcao = ordem
                visual["query"]["sortDefinition"] = {"sort": [{"field": expr(ref), "direction": direcao}], "isDefaultSort": False}
        if objetos:
            visual["objects"] = objetos
        c = {"title": [obj(show=True, text=titulo)] if titulo else [obj(show=False)]}
        if alt or titulo:
            c["general"] = [obj(altText=alt or titulo)]
        visual["visualContainerObjects"] = c | (contentor or {})
        visual |= {"drillFilterOtherVisuals": True} | extra
        n = len(self.visuais)
        # Os filtros ficam por cima: em edição, a barra de cada cartão tapava-os
        peca = {"$schema": ESQ + "visualContainer/2.0.0/schema.json", "name": f"{self.nome}_{nome}",
                "position": {"x": x, "y": y, "z": n * 100 + (10000 if tipo in ("slicer", "pageNavigator") else 0), "width": w, "height": h, "tabOrder": n * 100}, "visual": visual}
        if filtros:
            peca["filterConfig"] = {"filters": filtros}
        self.visuais.append(peca)
        return peca["name"]

    def texto(self, nome, x, y, w, h, linhas, tamanho=10, cor_texto=SECUNDARIA, fundo=False, negrito=False):
        """linhas: lista de textos, ou de (texto, negrito)."""
        paragrafos = []
        for i, l in enumerate(linhas):
            if i and isinstance(l, tuple):    # linha em branco antes de cada subtítulo
                paragrafos.append({"textRuns": [{"value": " ", "textStyle": {"fontSize": "6pt"}}]})
            t, forte = l if isinstance(l, tuple) else (l, negrito)
            estilo = {"fontSize": f"{tamanho}pt", "color": TINTA if forte else cor_texto, "fontFamily": "Segoe UI"}
            paragrafos.append({"textRuns": [{"value": t, "textStyle": estilo | ({"fontWeight": "bold"} if forte else {})}]})
        self.junta(nome, x, y, w, h, "textbox", objetos={"general": [{"properties": {"paragraphs": paragrafos}}]},
                   contentor={"background": [obj(show=fundo, color="#FFFFFF", transparency=0)], "border": [obj(show=fundo, color=LINHA)]})

    def cartoes(self, y, itens, altura=62):
        """itens: (título, medida) ou (título, medida, medida com a nota)."""
        n = len(itens)
        w = (LARGURA - (n - 1) * ESPACO) / n
        for i, (titulo, medida, *nota) in enumerate(itens):
            x = MARGEM + i * (w + ESPACO)
            self.junta(f"kpi{i + 1}", x, y, w, altura, "card", {"Values": [m(medida)]}, titulo=titulo, contentor={
                "border": [obj(show=False)], "visualHeader": [obj(show=False)]}, alt=f"{titulo}: valor para os filtros escolhidos")
            if nota:
                self.junta(f"nota{i + 1}", x, y + altura, w, 24, "card", {"Values": [m(nota[0])]},
                           {"labels": [obj(fontSize=9, color=SECUNDARIA)]}, contentor={"border": [obj(show=False)], "visualHeader": [obj(show=False)]},
                           alt=f"{titulo}: comparação")


def dica(pagina):
    """Tooltip com uma página de resumo."""
    return {"visualTooltip": [obj(show=True, type="Canvas", section=pagina)]}


def serie(ref, cor_serie, **linha):
    """Cor fixa de uma série, seja qual for o filtro."""
    s = {"metadata": ref}
    return {"dataPoint": [obj(s, fill=cor_serie)]} | ({"lineStyles": [obj(s, **linha)]} if linha else {})


def juntar(*partes):
    out = {}
    for p in partes:
        for k, v in p.items():
            out.setdefault(k, []).extend(v)
    return out


def grava(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
