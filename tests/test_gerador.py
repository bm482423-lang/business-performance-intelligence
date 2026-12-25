"""Testes do gerador. Não precisam de base de dados."""
import csv
import hashlib
import json
import pathlib
from collections import Counter, defaultdict

import pytest

from src.gerador.principal import gerar

RAIZ = pathlib.Path(__file__).resolve().parents[1]
CFG = json.loads((RAIZ / "config" / "reduzido.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def pasta(tmp_path_factory):
    p = tmp_path_factory.mktemp("a")
    gerar(CFG, p)
    return p


@pytest.fixture(scope="module")
def controlo(pasta):
    return json.loads((pasta / "controlo.json").read_text(encoding="utf-8"))


def ler(pasta, tabela, controlo):
    """Lê o ficheiro sem as linhas plantadas."""
    erradas = {n for t, n, _ in controlo["erros"] if t == tabela}
    with open(pasta / f"{tabela}.csv", encoding="utf-8", newline="") as f:
        return [l for n, l in enumerate(csv.DictReader(f), 1) if n not in erradas]


def test_mesma_semente_da_ficheiros_iguais(pasta, tmp_path):
    gerar(CFG, tmp_path)
    resumo = lambda p: {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in p.iterdir()}
    assert resumo(pasta) == resumo(tmp_path)


def test_semente_diferente_da_dados_diferentes(pasta, tmp_path):
    gerar({**CFG, "semente": 1}, tmp_path)
    assert (pasta / "vendas.csv").read_bytes() != (tmp_path / "vendas.csv").read_bytes()


def test_dimensao_minima(controlo):
    n = controlo["linhas_corretas"]
    assert n["vendas"] >= CFG["vendas_minimas"]
    assert (n["produtos"], n["clientes"], n["fornecedores"]) == (200, 1000, 20)
    assert n["locais"] == 17          # 15 lojas, online e sede


def test_linhas_corretas_ficam_todas(pasta, controlo):
    for tabela, n in controlo["linhas_corretas"].items():
        if tabela != "orcamento":
            assert len(ler(pasta, tabela, controlo)) == n, tabela


def test_erros_plantados_por_regra(controlo):
    contagem = Counter((t, r) for t, _, r in controlo["erros"])
    assert len(contagem) == 17        # combinações de tabela e regra
    assert set(contagem.values()) == {CFG["erros_por_regra"]}


def test_stock_fecha_e_nunca_e_negativo(pasta, controlo):
    movimentos = defaultdict(list)
    for m in ler(pasta, "movimentos_stock", controlo):
        movimentos[m["id_local"], m["id_produto"]].append((m["data_movimento"], int(m["quantidade"])))
    for s in ler(pasta, "saldos_stock", controlo):
        soma = sum(q for d, q in movimentos[s["id_local"], s["id_produto"]] if d <= s["data_saldo"])
        assert soma == int(s["quantidade_final"]) >= 0


def test_cliente_nao_compra_antes_de_se_registar(pasta, controlo):
    registo = {c["id_cliente"]: c["data_registo"] for c in ler(pasta, "clientes", controlo)}
    for v in ler(pasta, "vendas", controlo):
        if v["id_cliente"]:
            assert v["data_venda"] >= registo[v["id_cliente"]]


def test_receita_do_controlo_bate_com_o_ficheiro(pasta, controlo):
    total = 0
    for l in ler(pasta, "vendas_linhas", controlo):
        cent = lambda t: int(t.replace(".", ""))
        total += (int(l["quantidade"]) * cent(l["preco_unitario"]) * (100 - cent(l["desconto_pct"])) + 50) // 100
    assert total == round(controlo["receita_antes_devolucoes"] * 100)
