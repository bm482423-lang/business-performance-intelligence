"""RFM, ABC, anomalias e decomposição do lucro. Os segmentos são refeitos em Python, a partir do core."""
import pathlib
from collections import defaultdict
from datetime import date

import pytest

from src.carregar import ligar

if not (pathlib.Path.home() / ".bpi" / "pgpass.conf").exists():
    pytest.skip("base de dados ainda não preparada", allow_module_level=True)


@pytest.fixture(scope="module")
def cur():
    with ligar() as con, con.cursor() as c:
        yield c


def notas(valores):
    """1 a 5: que parte dos outros clientes tem um valor mais baixo."""
    ordenados, posicao = sorted(valores.values()), {}
    for i, v in enumerate(ordenados):
        posicao.setdefault(v, i)
    return {c: min(5, 1 + 5 * posicao[v] // (len(ordenados) - 1)) for c, v in valores.items()}


def test_rfm_refeito_a_partir_do_core(cur):
    ultima, vendas, valor = {}, defaultdict(int), defaultdict(int)
    for c, d in cur.execute("SELECT id_cliente, data_venda FROM core.vendas WHERE id_cliente IS NOT NULL").fetchall():
        ultima[c] = max(d, ultima.get(c, date.min))
        vendas[c] += 1
    for c, v in cur.execute("""SELECT v.id_cliente, sum(l.valor_liquido) - COALESCE(sum(d.dev), 0)
            FROM core.vendas v JOIN core.vendas_linhas l USING (id_venda)
            LEFT JOIN (SELECT id_venda, num_linha, sum(valor_devolvido) AS dev FROM core.devolucoes GROUP BY 1, 2) d USING (id_venda, num_linha)
            WHERE v.id_cliente IS NOT NULL GROUP BY 1""").fetchall():
        valor[c] = v
    r, f, m = notas(ultima), notas(vendas), notas(valor)

    def segmento(c):
        if c not in r:
            return "Sem compras"
        if r[c] >= 4:
            return "Melhores clientes" if f[c] + m[c] >= 8 else "Recentes, a desenvolver"
        if r[c] == 3:
            return "Regulares"
        return "Em risco" if f[c] + m[c] >= 6 else "Inativos"

    guardado = dict(cur.execute("SELECT id_cliente, segmento_rfm FROM mart.dim_cliente WHERE id_cliente <> 0").fetchall())
    assert {c: segmento(c) for c in guardado} == guardado


def test_abc_refeito_a_partir_do_core(cur):
    receita = defaultdict(int)
    for p, v in cur.execute("""SELECT id_produto, valor_liquido FROM core.vendas_linhas JOIN core.vendas USING (id_venda) WHERE data_venda >= '2025-01-01'
            UNION ALL SELECT id_produto, -valor_devolvido FROM core.devolucoes JOIN core.vendas_linhas USING (id_venda, num_linha)
            WHERE data_devolucao >= '2025-01-01'""").fetchall():
        receita[p] += v
    positivos = {p: v for p, v in receita.items() if v > 0}
    total, antes, classe = sum(positivos.values()), 0, {}
    for p, v in sorted(positivos.items(), key=lambda x: (-x[1], x[0])):
        classe[p] = "A" if antes < total * 80 / 100 else "B" if antes < total * 95 / 100 else "C"
        antes += v
    guardado = dict(cur.execute("SELECT id_produto, classe_abc FROM mart.dim_produto").fetchall())
    assert {p: classe.get(p, "Sem vendas") for p in guardado} == guardado


def test_decomposicao_soma_a_variacao_do_lucro(cur):
    soma = cur.execute("SELECT sum(efeito) FROM mart.v_variacao_lucro").fetchone()[0]
    lucro = dict(cur.execute("SELECT ano, lucro_liquido FROM mart.v_demonstracao_resultados").fetchall())
    assert abs(soma - (lucro[2025] - lucro[2024])) <= 0.06      # 11 parcelas arredondadas ao cêntimo


def test_anomalias_so_em_series_completas(cur):
    assert cur.execute("SELECT count(*) FROM mart.v_anomalias WHERE distancia IS NULL OR valor IS NULL").fetchone()[0] == 0
    quem = {l[0] for l in cur.execute("SELECT DISTINCT onde FROM mart.v_anomalias WHERE sinal = 'Receita de loja'").fetchall()}
    assert len(quem) == 15 and "Loja Online" not in quem
