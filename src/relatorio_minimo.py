"""Cria um relatório de uma página, só para provar que o modelo abre e calcula.

As sete páginas da fase 4 substituem-no.
"""
import json
import shutil

from .modelo_pbi import PBI

ESQUEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/"
MEDIDAS = ["Receita líquida", "Lucro bruto", "Margem bruta %", "Lucro líquido", "Encomendas", "Retenção %"]


def grava(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def campo(tabela, propriedade, tipo):
    return {"field": {tipo: {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": propriedade}},
            "queryRef": f"{tabela}.{propriedade}", "nativeQueryRef": propriedade}


def escrever():
    rel = PBI / "BPI.Report"
    if (rel / "definition").exists():
        shutil.rmtree(rel / "definition")      # pasta gerada por este script
    grava(PBI / "BPI.pbip", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0", "artifacts": [{"report": {"path": "BPI.Report"}}], "settings": {"enableAutoRecovery": True}})
    grava(rel / "definition.pbir", {"$schema": ESQUEMA + "definitionProperties/1.0.0/schema.json",
                                    "version": "4.0", "datasetReference": {"byPath": {"path": "../BPI.SemanticModel"}}})
    d = rel / "definition"
    grava(d / "version.json", {"$schema": ESQUEMA + "definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    grava(d / "report.json", {"$schema": ESQUEMA + "definition/report/1.0.0/schema.json", "themeCollection": {
        "baseTheme": {"name": "CY24SU10", "reportVersionAtImport": "5.61", "type": "SharedResources"}},
        "layoutOptimization": "None"})
    grava(d / "pages" / "pages.json", {"$schema": ESQUEMA + "definition/pagesMetadata/1.0.0/schema.json",
                                       "pageOrder": ["teste"], "activePageName": "teste"})
    grava(d / "pages" / "teste" / "page.json", {"$schema": ESQUEMA + "definition/page/1.0.0/schema.json", "name": "teste",
          "displayName": "Teste do modelo", "displayOption": "FitToPage", "height": 720, "width": 1280})
    grava(d / "pages" / "teste" / "visuals" / "tabela" / "visual.json", {
        "$schema": ESQUEMA + "definition/visualContainer/1.0.0/schema.json", "name": "tabela",
        "position": {"x": 40, "y": 40, "z": 0, "height": 300, "width": 1200, "tabOrder": 0},
        "visual": {"visualType": "tableEx", "query": {"queryState": {"Values": {"projections":
                   [campo("Data", "ano", "Column")] + [campo("Medidas", m, "Measure") for m in MEDIDAS]}}},
                   "drillFilterOtherVisuals": True}})
    print("Relatório de teste escrito em powerbi/BPI.pbip")


if __name__ == "__main__":
    escrever()
