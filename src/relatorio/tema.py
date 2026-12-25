"""Tema visual do relatório. As cores das séries vêm de uma paleta já validada para daltonismo."""
from .pecas import AZUL, CINZA, LARANJA, LINHA, SECUNDARIA, TINTA, VERDE, VERMELHO


def _c(v):
    return {"solid": {"color": v}}


TEMA = {
    "name": "BPI",
    "dataColors": [AZUL, LARANJA, VERDE, "#F2A600", "#EE7FAC", "#008A17", "#6A4CE2", "#EC4647"],
    "good": "#0B7A3E", "neutral": CINZA, "bad": VERMELHO, "maximum": "#0E3D7E", "center": "#84B9F3", "minimum": "#CCE3FD",
    "null": CINZA, "background": "#FFFFFF", "foreground": TINTA, "tableAccent": AZUL,
    "foregroundNeutralSecondary": SECUNDARIA, "backgroundLight": "#EEF1F4", "backgroundNeutral": LINHA,
    "textClasses": {
        "callout": {"fontSize": 20, "fontFace": "Segoe UI Semibold", "color": TINTA},
        "title": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": TINTA},
        "header": {"fontSize": 10, "fontFace": "Segoe UI Semibold", "color": TINTA},
        "label": {"fontSize": 9, "fontFace": "Segoe UI", "color": SECUNDARIA}},
    "visualStyles": {
        "*": {"*": {
            "background": [{"show": True, "color": _c("#FFFFFF"), "transparency": 0}],
            "border": [{"show": True, "color": _c(LINHA), "radius": 4}],
            "dropShadow": [{"show": False}],
            "title": [{"fontSize": 11, "fontColor": _c(TINTA), "fontFamily": "Segoe UI Semibold"}],
            "categoryAxis": [{"showAxisTitle": False, "fontSize": 9, "labelColor": _c(SECUNDARIA), "gridlineShow": False}],
            "valueAxis": [{"showAxisTitle": False, "fontSize": 9, "labelColor": _c(SECUNDARIA), "gridlineColor": _c(LINHA)}],
            "legend": [{"fontSize": 9, "labelColor": _c(SECUNDARIA), "position": "Top"}]}},
        "card": {"*": {"labels": [{"fontSize": 20, "color": _c(TINTA), "labelDisplayUnits": 1}],
                       "categoryLabels": [{"show": False}]}},
        "slicer": {"*": {"header": [{"show": True, "textSize": 9, "fontColor": _c(SECUNDARIA)}],
                         "items": [{"textSize": 10, "fontColor": _c(TINTA)}]}},
        "tableEx": {"*": {"grid": [{"textSize": 9, "rowPadding": 2, "gridHorizontalColor": _c(LINHA)}],
                          "columnHeaders": [{"fontColor": _c(TINTA), "backColor": _c("#EEF1F4"), "wordWrap": True}],
                          "values": [{"fontColorPrimary": _c(TINTA), "fontColorSecondary": _c(TINTA),
                                      "backColorPrimary": _c("#FFFFFF"), "backColorSecondary": _c("#FFFFFF")}],
                          "total": [{"fontColor": _c(TINTA), "backColor": _c("#EEF1F4")}]}},
        "textbox": {"*": {"background": [{"show": False}], "border": [{"show": False}]}},
        "pageNavigator": {"*": {"background": [{"show": False}], "border": [{"show": False}]}},
        "actionButton": {"*": {"background": [{"show": False}], "border": [{"show": False}]}},
        "page": {"*": {"background": [{"color": _c("#F4F6F8"), "transparency": 0}]}}},
}
