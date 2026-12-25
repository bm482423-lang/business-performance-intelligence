"""Escreve os ficheiros e mistura neles os erros plantados.

Os erros são linhas A MAIS. As linhas corretas ficam todas intactas, por isso
sabemos o total exato que a base de dados tem de ter depois da limpeza.
"""
import csv
import datetime
import re
import zipfile

import numpy as np

# Tipos: i = inteiro, c = cêntimos, d = dia, m = mês, s = texto, p = percentagem
ESQUEMA = {
    "categorias": "id_categoria:i nome_categoria:s departamento:s",
    "fornecedores": "id_fornecedor:i nome_fornecedor:s pais:s prazo_acordado_dias:i",
    "produtos": "id_produto:i nome_produto:s id_categoria:i id_fornecedor:i preco_tabela:c custo_base:c "
                "taxa_iva:p data_lancamento:d",
    "canais": "id_canal:i nome_canal:s",
    "locais": "id_local:i nome_local:s tipo_local:s cidade:s regiao:s area_m2:i",
    "colaboradores": "id_colaborador:i nome_colaborador:s id_local:i funcao:s data_admissao:d",
    "clientes": "id_cliente:i nome_cliente:s escalao_etario:s distrito:s data_registo:d id_canal_aquisicao:i",
    "tipos_despesa": "id_tipo_despesa:i nome_tipo:s grupo:s",
    "campanhas": "id_campanha:i nome_campanha:s id_categoria:i data_inicio:d data_fim:d desconto_pct:p",
    "campanha_custos": "id_campanha:i id_canal:i mes:m custo:c",
    "vendas": "id_venda:i data_venda:d id_local:i id_canal:i id_cliente:i id_colaborador:i",
    "vendas_linhas": "id_venda:i num_linha:i id_produto:i quantidade:i preco_unitario:c desconto_pct:p "
                     "custo_unitario:c id_campanha:i",
    "devolucoes": "id_devolucao:i id_venda:i num_linha:i data_devolucao:d quantidade:i motivo:s",
    "encomendas": "id_encomenda:i id_fornecedor:i id_local:i id_produto:i data_encomenda:d data_prevista:d "
                  "data_rececao:d quantidade_pedida:i quantidade_recebida:i custo_unitario:c",
    "movimentos_stock": "id_movimento:i data_movimento:d id_local:i id_produto:i tipo:s quantidade:i referencia:s",
    "saldos_stock": "data_saldo:d id_local:i id_produto:i quantidade_final:i dias_rutura:i custo_unitario:c",
    "despesas": "mes:m id_local:i id_tipo_despesa:i valor:c valor_orcado:c",
    "orcamento": "mes:m id_local:i id_categoria:i receita_orcada:c lucro_bruto_orcado:c",
}
ESQUEMA = {t: [tuple(c.split(":")) for c in cols.split()] for t, cols in ESQUEMA.items()}
# Colunas inteiras em que um valor negativo significa "vazio"
VAZIO_SE_NEGATIVO = {"id_cliente", "id_colaborador", "id_campanha", "area_m2"}


def formatar(coluna, tipo, valores, dia0):
    if tipo == "s":
        return [str(v) for v in valores]
    v = np.asarray(valores, dtype=np.int64)
    if tipo == "c":
        return [f"{'-' if x < 0 else ''}{abs(x) // 100}.{abs(x) % 100:02d}" for x in v.tolist()]
    if tipo == "p":
        return [f"0.{x:02d}" for x in v.tolist()]
    if tipo == "d":
        return ["" if x <= -9000 else t for x, t in zip(v.tolist(), (dia0 + v).astype(str).tolist())]
    if tipo == "m":
        return [f"{t}-01" for t in (dia0.astype("datetime64[M]") + v).astype(str).tolist()]
    if coluna in VAZIO_SE_NEGATIVO:
        return ["" if x < 0 else str(x) for x in v.tolist()]
    return [str(x) for x in v.tolist()]


def linhas_de(tabela, colunas, dia0):
    esquema = ESQUEMA[tabela]
    assert len(esquema) == len(colunas), tabela
    return list(zip(*(formatar(n, t, c, dia0) for (n, t), c in zip(esquema, colunas))))


def plantar_erros(rng, k, dados):
    """dados: {tabela: linhas em texto}. Devolve {tabela: [(regra, linha errada)]}."""
    vendas, linhas, devs = dados["vendas"], dados["vendas_linhas"], dados["devolucoes"]
    prox_venda = len(vendas) + 1
    escolher = lambda t: [dados[t][i] for i in sorted(rng.choice(len(dados[t]), k, replace=False).tolist())]
    trocar = lambda linha, **m: tuple(m.get(f"c{i}", v) for i, v in enumerate(linha))
    data_venda = {v[0]: v[1] for v in vendas}

    e = {"vendas": [], "vendas_linhas": [], "clientes": [], "produtos": [], "devolucoes": [], "movimentos_stock": []}
    e["vendas"] += [("duplicado", v) for v in escolher("vendas")]
    for regra, mudanca in (("data_invalida", {"c1": "2024-02-30"}), ("fora_do_periodo", {"c1": "2031-05-10"}),
                           ("campo_obrigatorio", {"c2": ""}), ("chave_inexistente", {"c2": "999"}),
                           ("venda_sem_linhas", {})):
        for v in escolher("vendas"):
            e["vendas"].append((regra, trocar(v, c0=str(prox_venda), **mudanca)))
            prox_venda += 1
    e["vendas_linhas"] += [("duplicado", l) for l in escolher("vendas_linhas")]
    for n, (regra, mudanca) in enumerate((("quantidade_invalida", {"c3": "0"}), ("preco_invalido", {"c4": "-9.99"}),
                                          ("chave_inexistente", {"c2": "99999"}), ("campo_obrigatorio", {"c3": ""}))):
        e["vendas_linhas"] += [(regra, trocar(l, c1=str(90 + n), **mudanca)) for l in escolher("vendas_linhas")]
    e["vendas_linhas"] += [("linha_sem_venda", trocar(l, c0=str(9_000_000 + i)))
                           for i, l in enumerate(escolher("vendas_linhas"))]
    e["clientes"] += [("duplicado", c) for c in escolher("clientes")]
    e["produtos"] += [("campo_obrigatorio", trocar(p, c0=str(90_000 + i), c4="")) for i, p in enumerate(escolher("produtos"))]
    prox = len(devs) + 1
    for d in escolher("devolucoes"):
        e["devolucoes"].append(("devolucao_excede_venda", trocar(d, c0=str(prox), c4="50")))
        antes = np.datetime64(data_venda[d[1]]) - np.timedelta64(5, "D")
        e["devolucoes"].append(("devolucao_antes_da_venda", trocar(d, c0=str(prox + 1), c3=str(antes))))
        prox += 2
    base = len(dados["movimentos_stock"]) + 1
    e["movimentos_stock"] += [("campo_obrigatorio", trocar(m, c0=str(base + i), c5=""))
                              for i, m in enumerate(escolher("movimentos_stock"))]
    return e


def escrever_csv(rng, pasta, tabela, linhas, erros):
    """Escreve o CSV com os erros em posições aleatórias. Devolve onde cada erro ficou."""
    # Um duplicado só faz sentido depois do original: fica no fim do ficheiro
    dup = [e for e in erros if e[0] == "duplicado"]
    outros = [e for e in erros if e[0] != "duplicado"]
    # antes_de[i] = erros a escrever antes da linha correta número i
    antes_de = {}
    for i, erro in zip(rng.integers(0, len(linhas), len(outros)).tolist(), outros):
        antes_de.setdefault(i, []).append(erro)
    onde, n = [], 0
    with open(pasta / f"{tabela}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([c for c, _ in ESQUEMA[tabela]])
        for i, linha in enumerate(linhas):
            for regra, errada in antes_de.get(i, []):
                n += 1
                w.writerow(errada)
                onde.append((tabela, n, regra))
            n += 1
            w.writerow(linha)
        for regra, errada in dup:
            n += 1
            w.writerow(errada)
            onde.append((tabela, n, regra))
    assert len(onde) == len(erros), "ficaram erros plantados por escrever"
    return onde

def escrever_excel(caminho, tabela, linhas):
    """O orçamento vem em Excel, como é habitual numa empresa.

    Um .xlsx guarda a hora em que foi criado. Fixamos essa hora para que
    a mesma semente dê sempre o mesmo ficheiro.
    """
    from openpyxl import Workbook
    livro = Workbook(write_only=True)
    folha = livro.create_sheet("Orcamento")
    folha.append([c for c, _ in ESQUEMA[tabela]])
    for l in linhas:
        folha.append([datetime.date.fromisoformat(l[0]), int(l[1]), int(l[2]), float(l[3]), float(l[4])])
    temporario = caminho.with_suffix(".tmp")
    livro.save(temporario)
    with zipfile.ZipFile(temporario) as origem, zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as destino:
        for nome in origem.namelist():
            conteudo = origem.read(nome)
            if nome == "docProps/core.xml":
                conteudo = re.sub(rb"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", b"2026-01-01T00:00:00Z", conteudo)
            destino.writestr(zipfile.ZipInfo(nome, (2026, 1, 1, 0, 0, 0)), conteudo, zipfile.ZIP_DEFLATED)
    temporario.unlink()
