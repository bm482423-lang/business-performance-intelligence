"""Escreve o relatório completo. Uso, com o Power BI fechado:  .venv\\Scripts\\python -m src.relatorio"""
import shutil

from ..modelo_pbi import PBI, ler_medidas
from .paginas import PAGINAS
from .pecas import ESQ, grava
from .tema import TEMA

BASE = "CY24SU10"


def escrever():
    rel = PBI / "BPI.Report"
    d = rel / "definition"
    if d.exists():
        shutil.rmtree(d)                      # pasta gerada por este script
    grava(PBI / "BPI.pbip", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0", "artifacts": [{"report": {"path": "BPI.Report"}}], "settings": {"enableAutoRecovery": True}})
    grava(rel / "definition.pbir", {"$schema": ESQ.replace("definition/", "definitionProperties/") + "1.0.0/schema.json",
                                    "version": "4.0", "datasetReference": {"byPath": {"path": "../BPI.SemanticModel"}}})
    grava(rel / "StaticResources" / "RegisteredResources" / "BPI.json", TEMA)
    grava(d / "version.json", {"$schema": ESQ + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    grava(d / "report.json", {
        "$schema": ESQ + "report/3.0.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": BASE, "reportVersionAtImport": {"visual": "2.0.0", "report": "3.0.0", "page": "2.0.0"}, "type": "SharedResources"},
            "customTheme": {"name": "BPI.json", "reportVersionAtImport": {"visual": "2.0.0", "report": "3.0.0", "page": "2.0.0"}, "type": "RegisteredResources"}},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources", "items": [{"name": BASE, "path": f"BaseThemes/{BASE}.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "BPI.json", "path": "BPI.json", "type": "CustomTheme"}]}],
        "settings": {"useEnhancedTooltips": True, "defaultDrillFilterOtherVisuals": True}})
    paginas = [f() for f in PAGINAS]
    existentes = {n for n, *_ in ler_medidas()}
    for p in paginas:
        grava(d / "pages" / p.nome / "page.json", p.dados)
        for v in p.visuais:
            for papel in v["visual"].get("query", {}).get("queryState", {}).values():
                for proj in papel["projections"]:
                    if "Measure" in proj["field"] and proj["field"]["Measure"]["Property"] not in existentes:
                        raise KeyError(f"{v['name']}: a medida {proj['nativeQueryRef']} não existe")
            grava(d / "pages" / p.nome / "visuals" / v["name"] / "visual.json", v)
    grava(d / "pages" / "pages.json", {"$schema": ESQ + "pagesMetadata/1.0.0/schema.json",
                                       "pageOrder": [p.nome for p in paginas], "activePageName": paginas[0].nome})
    print(f"{len(paginas)} páginas e {sum(len(p.visuais) for p in paginas)} elementos escritos")


if __name__ == "__main__":
    escrever()
