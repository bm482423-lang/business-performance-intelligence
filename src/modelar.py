"""Cria a estrela, as vistas de análise e os valores de referência dos KPIs.

Uso, depois de carregar:  .venv\\Scripts\\python -m src.modelar
"""
import csv
import time

from .carregar import RAIZ, correr_sql, ligar


# Receita de 2025 por segmento, somada a partir do core, para conferir com o Power BI
SEGMENTOS = """
WITH x AS (
    SELECT v.id_cliente, l.id_produto, l.valor_liquido AS valor FROM core.vendas_linhas l JOIN core.vendas v USING (id_venda)
    WHERE v.data_venda >= DATE '2025-01-01'
    UNION ALL
    SELECT v.id_cliente, l.id_produto, -d.valor_devolvido FROM core.devolucoes d JOIN core.vendas_linhas l USING (id_venda, num_linha)
    JOIN core.vendas v USING (id_venda) WHERE d.data_devolucao >= DATE '2025-01-01')
SELECT 'Cliente[segmento_rfm]', segmento_rfm, count(DISTINCT c.id_cliente), COALESCE(sum(valor), 0)
FROM mart.dim_cliente c LEFT JOIN x ON COALESCE(x.id_cliente, 0) = c.id_cliente GROUP BY 2
UNION ALL
SELECT 'Produto[classe_abc]', classe_abc, count(DISTINCT p.id_produto), COALESCE(sum(valor), 0)
FROM mart.dim_produto p LEFT JOIN x USING (id_produto) GROUP BY 2 ORDER BY 1, 2"""


def modelar():
    with ligar() as con, con.cursor() as cur:
        for f in ("03_mart/01_mart.sql", "03_mart/02_segmentos.sql", "04_analises/01_vistas.sql", "04_analises/02_anomalias.sql",
                  "04_analises/03_variacao_lucro.sql", "05_reconciliacao/01_kpis_core.sql"):
            correr_sql(cur, f)
        cur.execute("ANALYZE")
        return (cur.execute("SELECT contexto, kpi, valor FROM quality.v_kpis_referencia").fetchall(),
                cur.execute(SEGMENTOS).fetchall())


if __name__ == "__main__":
    t = time.perf_counter()
    linhas, segmentos = modelar()
    destino = RAIZ / "evidencias" / "kpis_referencia.csv"
    with open(destino, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["contexto", "kpi", "valor"])
        w.writerows((c, k, "" if v is None else f"{v:.6f}") for c, k, v in linhas)
    with open(RAIZ / "evidencias" / "segmentos_referencia.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["coluna", "segmento", "quantos", "receita_2025"])
        w.writerows(segmentos)
    print(f"Estrela criada em {time.perf_counter() - t:.1f} s; {len(linhas)} valores em {destino.name}")
