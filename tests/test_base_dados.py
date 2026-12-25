"""Compara a base de dados com a lista de controlo do gerador.

Usa o conjunto que estiver carregado; por omissão, o reduzido.
Para o completo:  $env:CONJUNTO='completo'; .venv\\Scripts\\python -m pytest
"""
import json
import os
import pathlib

import pytest

from src.carregar import ligar

RAIZ = pathlib.Path(__file__).resolve().parents[1]
CONJUNTO = os.environ.get("CONJUNTO", "reduzido")
if not (pathlib.Path.home() / ".bpi" / "pgpass.conf").exists() and "PGPASSWORD" not in os.environ:
    pytest.skip("base de dados ainda não preparada", allow_module_level=True)


@pytest.fixture(scope="module")
def controlo():
    return json.loads((RAIZ / "data" / "raw" / CONJUNTO / "controlo.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def cur():
    with ligar() as con, con.cursor() as c:
        yield c


def test_todos_os_erros_plantados_foram_apanhados_e_mais_nenhum(cur, controlo):
    cur.execute("SELECT tabela, linha, regra FROM quality.registo_erros WHERE gravidade = 'ERRO'")
    assert set(cur.fetchall()) == {tuple(e) for e in controlo["erros"]}


def test_avisos(cur, controlo):
    cur.execute("SELECT count(*) FROM quality.registo_erros WHERE gravidade = 'AVISO'")
    assert cur.fetchone()[0] == controlo["clientes_sem_distrito"]


def test_core_tem_todas_as_linhas_corretas(cur, controlo):
    for tabela, n in controlo["linhas_corretas"].items():
        cur.execute(f"SELECT count(*) FROM core.{tabela}")
        assert cur.fetchone()[0] == n, tabela


@pytest.mark.parametrize("chave, consulta", [
    ("receita_antes_devolucoes", "SELECT sum(valor_liquido) FROM core.vendas_linhas"),
    ("valor_devolvido", "SELECT sum(valor_devolvido) FROM core.devolucoes"),
    ("custo_vendas", "SELECT (SELECT sum(custo_total) FROM core.vendas_linhas)"
                     " - (SELECT sum(custo_devolvido) FROM core.devolucoes)"),
    ("custo_campanhas", "SELECT sum(custo) FROM core.campanha_custos"),
    ("despesas_com_irc", "SELECT sum(valor) FROM core.despesas"),
])
def test_totais_ao_centimo(cur, controlo, chave, consulta):
    cur.execute(consulta)
    assert round(cur.fetchone()[0] * 100) == round(controlo[chave] * 100)


def test_testes_internos_sem_falhas(cur):
    cur.execute("SELECT teste, falhas FROM quality.v_testes WHERE falhas <> 0")
    assert cur.fetchall() == []
