"""Valida os ficheiros do relatório com os esquemas que vêm com o Power BI Desktop.

Uso:  .venv\\Scripts\\python -m tests.esquemas_pbir
Deteta erros de escrita sem abrir o Power BI. Não prova que os gráficos fazem sentido.
"""
import ast
import json
import re
from functools import cache
from pathlib import Path

ORIGEM = Path(r"C:\Program Files\Microsoft Power BI Desktop\bin\WebView2Resources\minerva\scripts")
RELATORIO = Path(__file__).parent.parent / "powerbi" / "BPI.Report" / "definition"
TIPOS = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


@cache
def esquemas():
    """Os esquemas estão dentro de ficheiros JavaScript, como texto: JSON.parse('...')."""
    achados = {}
    for f in ORIGEM.glob("desktop.schema.json*.js"):
        for m in re.finditer(r"JSON\.parse\(('(?:[^'\\]|\\.)*')\)", f.read_text(encoding="utf-8")):
            d = json.loads(ast.literal_eval(m[1]))
            achados[d["$id"]] = d
    return achados


def esquema_para(url):
    """Escolhe a versão instalada com o mesmo número principal."""
    base, versao = re.match(r"(.*)/(\d+)\.\d+\.\d+/schema\.json", url).groups()
    for u, d in esquemas().items():
        if u.startswith(f"{base}/{versao}."):
            return d
    raise KeyError(url)


def resolver(ref, raiz):
    url, _, caminho = ref.partition("#")
    if url:
        nome = re.search(r"([A-Za-z]+/\d+\.\d+\.\d+)/schema\.json", url)[1]
        iguais = [d for u, d in esquemas().items() if nome in u]
        raiz = iguais[0] if iguais else esquema_para(
            url if url.startswith("http") else "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/" + nome + "/schema.json")
    no = raiz
    for p in filter(None, caminho.split("/")):
        no = no[p.replace("~1", "/").replace("~0", "~")]
    return no, raiz


def erros(v, e, raiz, onde=""):
    """Validador pequeno: cobre só as regras de JSON Schema usadas nestes esquemas."""
    if e is True or e == {}:
        return []
    if e is False:
        return [f"{onde}: não permitido"]
    if "$ref" in e:
        novo, r = resolver(e["$ref"], raiz)
        return erros(v, novo, r, onde)
    out = []
    if "const" in e and v != e["const"]:
        out.append(f"{onde}: devia ser {e['const']!r}")
    if "enum" in e and v not in e["enum"]:
        out.append(f"{onde}: {v!r} não está em {e['enum']}")
    if "type" in e:
        tipos = e["type"] if isinstance(e["type"], list) else [e["type"]]
        certo = any(isinstance(v, (int, float)) and not isinstance(v, bool) if t in ("number", "integer") else isinstance(v, TIPOS[t]) for t in tipos)
        if not certo:
            return out + [f"{onde}: devia ser {tipos}"]
    if isinstance(v, str):
        if "pattern" in e and not re.search(e["pattern"], v):
            out.append(f"{onde}: {v!r} não segue {e['pattern']}")
        if len(v) > e.get("maxLength", 10**9):
            out.append(f"{onde}: texto longo demais")
    if isinstance(v, dict):
        out += [f"{onde}: falta {r}" for r in e.get("required", []) if r not in v]
        props, padroes = e.get("properties", {}), e.get("patternProperties", {})
        for k, x in v.items():
            aplicam = [props[k]] if k in props else []
            aplicam += [s for p, s in padroes.items() if re.search(p, k)]
            if not aplicam and "additionalProperties" in e:
                aplicam = [e["additionalProperties"]]
            for s in aplicam:
                out += erros(x, s, raiz, f"{onde}/{k}")
    if isinstance(v, list) and "items" in e:
        for i, x in enumerate(v):
            out += erros(x, e["items"], raiz, f"{onde}[{i}]")
    for s in e.get("allOf", []):
        out += erros(v, s, raiz, onde)
    for chave in ("anyOf", "oneOf"):
        if chave in e:
            tentativas = [erros(v, s, raiz, onde) for s in e[chave]]
            if all(tentativas):
                out += min(tentativas, key=len)
    return out


def validar(pasta=RELATORIO):
    problemas, n = [], 0
    for f in sorted(pasta.rglob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        esq = esquema_para(d["$schema"])
        problemas += [f"{f.relative_to(pasta)}{x}" for x in erros(d, esq, esq)]
        n += 1
    return n, problemas


if __name__ == "__main__":
    n, problemas = validar()
    print("\n".join(problemas))
    print(f"{n} ficheiros, {len(problemas)} problemas")
    raise SystemExit(bool(problemas))
