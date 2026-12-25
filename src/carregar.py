"""Carrega um conjunto de dados no PostgreSQL e corre as regras de qualidade.

Uso, na raiz do projeto:  .venv\\Scripts\\python -m src.carregar reduzido
A palavra-passe vem de %USERPROFILE%\\.bpi\\pgpass.conf, criado por preparar_bd.ps1.
Se algo falhar, nada fica gravado: é tudo uma só transação.
"""
import os
import pathlib
import sys
import time

import psycopg

RAIZ = pathlib.Path(__file__).resolve().parents[1]


def ligar():
    os.environ.setdefault("PGPASSFILE", str(pathlib.Path.home() / ".bpi" / "pgpass.conf"))
    return psycopg.connect(host=os.environ.get("PGHOST", "localhost"), port=os.environ.get("PGPORT", "5432"),
                           dbname=os.environ.get("PGDATABASE", "bpi"), user=os.environ.get("PGUSER", "bpi"))


def correr_sql(cur, caminho):
    cur.execute((RAIZ / "sql" / caminho).read_text(encoding="utf-8"))


def copiar_csv(cur, ficheiro):
    tabela = ficheiro.stem
    with open(ficheiro, encoding="utf-8", newline="") as f:
        colunas = f.readline().strip()
        with cur.copy(f"COPY staging.{tabela} ({colunas}) FROM STDIN (FORMAT csv)") as copia:
            while bloco := f.read(1 << 20):
                copia.write(bloco)


def copiar_excel(cur, ficheiro):
    from openpyxl import load_workbook
    livro = load_workbook(ficheiro, read_only=True)
    linhas = livro.worksheets[0].iter_rows(values_only=True)
    colunas = ", ".join(next(linhas))
    with cur.copy(f"COPY staging.{ficheiro.stem} ({colunas}) FROM STDIN") as copia:
        for l in linhas:
            copia.write_row([l[0].date().isoformat(), str(l[1]), str(l[2]), f"{l[3]:.2f}", f"{l[4]:.2f}"])
    livro.close()


def carregar(conjunto):
    pasta = RAIZ / "data" / "raw" / conjunto
    with ligar() as con, con.cursor() as cur:
        cur.execute("SET work_mem = '32MB'")
        for f in ("01_staging.sql", "02_quality.sql", "03_core.sql"):
            correr_sql(cur, f"01_schema/{f}")
        for f in sorted(pasta.glob("*.csv")):
            copiar_csv(cur, f)
        copiar_excel(cur, pasta / "orcamento.xlsx")
        cur.execute("ANALYZE")
        correr_sql(cur, "02_quality/01_regras.sql")
        correr_sql(cur, "02_quality/02_carregar_core.sql")
        cur.execute("ANALYZE")
        correr_sql(cur, "02_quality/03_testes.sql")
        erros = cur.execute("""SELECT gravidade, tabela, regra, count(*) FROM quality.registo_erros
                               GROUP BY 1, 2, 3 ORDER BY 1 DESC, 2, 3""").fetchall()
        testes = cur.execute("SELECT teste, falhas FROM quality.v_testes").fetchall()
    return erros, testes


if __name__ == "__main__":
    t = time.perf_counter()
    erros, testes = carregar(sys.argv[1])
    print(f"Carregado em {time.perf_counter() - t:.1f} s\n\nProblemas registados:")
    for g, tab, regra, n in erros:
        print(f"  {g:<6}{tab:<18}{regra:<26}{n:>6}")
    print("\nTestes:")
    for nome, falhas in testes:
        print(f"  {'OK   ' if falhas == 0 else 'FALHA'} {nome} ({falhas})")
    sys.exit(any(f for _, f in testes))
