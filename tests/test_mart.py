"""A estrela tem de dar os mesmos totais que o core, no total e por fatia."""
import pathlib

import pytest

from src.carregar import ligar

if not (pathlib.Path.home() / ".bpi" / "pgpass.conf").exists():
    pytest.skip("base de dados ainda não preparada", allow_module_level=True)


@pytest.fixture(scope="module")
def cur():
    with ligar() as con, con.cursor() as c:
        yield c


def um(cur, consulta):
    return cur.execute(consulta).fetchone()[0]


@pytest.mark.parametrize("facto, core", [
    ("fct_vendas", "vendas_linhas"), ("fct_devolucoes", "devolucoes"), ("fct_stock_mensal", "saldos_stock"),
    ("fct_rececoes", "encomendas"), ("fct_despesas", "despesas"), ("fct_orcamento", "orcamento"),
    ("fct_campanha_custos", "campanha_custos")])
def test_cada_facto_tem_as_linhas_do_core(cur, facto, core):
    assert um(cur, f"SELECT count(*) FROM mart.{facto}") == um(cur, f"SELECT count(*) FROM core.{core}")


# As vistas (estrela) e a função de referência (core) são escritas de forma independente
@pytest.mark.parametrize("ano", [2023, 2024, 2025])
def test_demonstracao_de_resultados(cur, ano):
    ref = dict(cur.execute("SELECT * FROM quality.kpis_core(%s, NULL, NULL, NULL)", (ano,)).fetchall())
    r = cur.execute("""SELECT receita, custo_vendas, lucro_bruto, resultado_operacional, lucro_liquido
                       FROM mart.v_demonstracao_resultados WHERE ano = %s""", (ano,)).fetchone()
    nomes = ("Receita líquida", "Custo das vendas", "Lucro bruto", "Resultado operacional", "Lucro líquido")
    assert list(r) == [ref[n] for n in nomes]


def test_resultado_direto_de_cada_loja(cur):
    for ano, local, valor in cur.execute("""SELECT ano, id_local, resultado_direto FROM mart.v_resultado_lojas
                                            JOIN mart.dim_local USING (local)""").fetchall():
        ref = dict(cur.execute("SELECT * FROM quality.kpis_core(%s, %s, NULL, NULL)", (ano, local)).fetchall())
        assert valor == ref["Resultado direto"], (ano, local)


def test_soma_das_lojas_da_o_resultado_operacional(cur):
    for ano, soma in cur.execute("SELECT ano, sum(resultado_apos_reparticao) FROM mart.v_resultado_lojas GROUP BY 1").fetchall():
        total = cur.execute("SELECT resultado_operacional FROM mart.v_demonstracao_resultados WHERE ano = %s", (ano,)).fetchone()[0]
        assert abs(soma - total) <= 0.10      # arredondamento de 16 locais ao cêntimo


def test_somar_categorias_ou_canais_da_o_total(cur):
    for ano in (2023, 2024, 2025):
        q = "SELECT valor FROM quality.kpis_core(%s, NULL, %s, %s) WHERE kpi = 'Lucro bruto'"
        valor = lambda cat, canal: cur.execute(q, (ano, cat, canal)).fetchone()[0]
        total = valor(None, None)
        assert sum(valor(c, None) for c in range(1, 11)) == total
        assert sum(valor(None, c) for c in (1, 2)) == total


def test_medias_com_percentagens_plausiveis(cur):
    for contexto, kpi, v in cur.execute("SELECT * FROM quality.v_kpis_referencia WHERE kpi LIKE '%%\\%%'").fetchall():
        if v is not None and kpi not in ("ROI campanhas %", "Crescimento receita %"):
            assert -1 <= v <= 2, (contexto, kpi, v)
