"""Cria a estrela, as vistas de análise e os valores de referência dos KPIs.

Uso, depois de carregar:  .venv\\Scripts\\python -m src.modelar
"""
import csv
import time

from .carregar import RAIZ, correr_sql, ligar


def modelar():
    with ligar() as con, con.cursor() as cur:
        for f in ("03_mart/01_mart.sql", "04_analises/01_vistas.sql", "05_reconciliacao/01_kpis_core.sql"):
            correr_sql(cur, f)
        cur.execute("ANALYZE")
        return cur.execute("SELECT contexto, kpi, valor FROM quality.v_kpis_referencia").fetchall()


if __name__ == "__main__":
    t = time.perf_counter()
    linhas = modelar()
    destino = RAIZ / "evidencias" / "kpis_referencia.csv"
    with open(destino, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["contexto", "kpi", "valor"])
        w.writerows((c, k, "" if v is None else f"{v:.6f}") for c, k, v in linhas)
    print(f"Estrela criada em {time.perf_counter() - t:.1f} s; {len(linhas)} valores em {destino.name}")
