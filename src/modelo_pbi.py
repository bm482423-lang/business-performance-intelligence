"""Escreve o modelo do Power BI em texto (TMDL), a partir da estrela e de medidas.dax.

Uso, com o Power BI fechado:  .venv\\Scripts\\python -m src.modelo_pbi
"""
import json
import re
import shutil

from .carregar import RAIZ, ligar

PBI = RAIZ / "powerbi"
MODELO = PBI / "BPI.SemanticModel"

TABELAS = {  # tabela no PostgreSQL: nome no Power BI
    "dim_data": "Data", "dim_categoria": "Categoria", "dim_produto": "Produto", "dim_cliente": "Cliente",
    "dim_local": "Local", "dim_canal": "Canal", "dim_fornecedor": "Fornecedor", "dim_campanha": "Campanha",
    "dim_colaborador": "Colaborador", "dim_tipo_despesa": "Tipo de despesa",
    "fct_vendas": "Vendas", "fct_devolucoes": "Devoluções", "fct_stock_mensal": "Stock mensal",
    "fct_rececoes": "Receções", "fct_despesas": "Despesas", "fct_orcamento": "Orçamento",
    "fct_campanha_custos": "Custos de campanha",
}
# tipo no PostgreSQL: (tipo no modelo, tipo no Power Query)
TIPOS = {"integer": ("int64", "Int64.Type"), "bigint": ("int64", "Int64.Type"), "text": ("string", "type text"),
         "date": ("dateTime", "type date"), "numeric": ("decimal", "Currency.Type")}
ORDENAR_POR = {"mes": "num_mes", "ano_mes": "num_ano_mes", "trimestre": "num_trimestre", "dia_semana": "num_dia_semana"}
FORMATOS = {"euro": "#,0 €;-#,0 €;0 €", "euro2": "#,0.00 €;-#,0.00 €;0.00 €", "pct": "0.0%;-0.0%;0.0%",
            "pp": "+0.0;-0.0;0.0", "inteiro": "#,0", "decimal": "#,0.00", "dias": "#,0.0", "data": "dd/mm/yyyy"}
# Tabelas sem ligação à base de dados: linhas de quadros e parâmetros das simulações.
# nome: (colunas [(nome, tipo, escondida, ordenar por)], expressão DAX)
CALCULADAS = {
    "Linhas DR": ([("ordem", "int64", True, None), ("linha", "string", False, "ordem"), ("tipo", "string", True, None)],
        'DATATABLE("ordem", INTEGER, "linha", STRING, "tipo", STRING, {{1, "Receita líquida", "Parcela"}, '
        '{2, "Custo das vendas", "Parcela"}, {3, "Lucro bruto", "Subtotal"}, {4, "Despesas diretas", "Parcela"}, '
        '{5, "Custos centrais", "Parcela"}, {6, "Campanhas", "Parcela"}, {7, "Resultado operacional", "Subtotal"}, '
        '{8, "IRC estimado", "Parcela"}, {9, "Lucro líquido", "Subtotal"}})'),
    "Alertas": ([("ordem", "int64", True, None), ("alerta", "string", False, "ordem")],
        'DATATABLE("ordem", INTEGER, "alerta", STRING, {{1, "Lojas abaixo do objetivo"}, {2, "Categorias a perder margem"}, '
        '{3, "Campanhas com prejuízo"}, {4, "Fornecedores com atrasos"}})'),
    "Cenários": ([("ordem", "int64", True, None), ("cenário", "string", False, "ordem")],
        'DATATABLE("ordem", INTEGER, "cenário", STRING, {{1, "Atual"}, {2, "Simulado"}, {3, "Diferença"}})'),
    **{t: ([(c, "int64", False, None)], f'SELECTCOLUMNS(GENERATESERIES(-{n}, {n}, 1), "{c}", [Value])')
       for t, c, n in (("Cenário preço", "Preço (%)", 20), ("Cenário custo", "Custo (%)", 20),
                       ("Cenário desconto", "Desconto (pp)", 10), ("Cenário volume", "Volume (%)", 30))},
}


def nome(t):
    """O TMDL exige plicas em nomes com espaços ou símbolos."""
    return t if re.fullmatch(r"\w+", t) else "'" + t.replace("'", "''") + "'"


def ler_medidas():
    texto = (PBI / "medidas.dax").read_text(encoding="utf-8")
    medidas = []
    for bloco in re.split(r"^# ", texto, flags=re.M)[1:]:
        cabecalho, _, resto = bloco.partition("\n")
        n, pasta, formato = (x.strip() for x in cabecalho.split("|"))
        linhas = resto.strip().split("\n")
        medidas.append((n, pasta, formato, linhas[0].removeprefix("//").strip(), linhas[1:]))
    return medidas


def tabela_tmdl(tabela, colunas):
    pbi, facto = TABELAS[tabela], tabela.startswith("fct_")
    out = [f"table {nome(pbi)}"]
    if tabela == "dim_data":
        out.append("\tdataCategory: Time")
    out.append("")
    for c, tipo in colunas:
        modelo, _ = TIPOS[tipo]
        # Nos factos escondem-se todas as colunas, exceto as do detalhe das transações
        visivel = c in ("id_venda", "motivo") if facto else not c.startswith(("id_", "num_"))
        out.append(f"\tcolumn {c}")
        out.append(f"\t\tdataType: {modelo}")
        if tabela == "dim_data" and c == "data":
            out.append("\t\tisKey")
        if not visivel:
            out.append("\t\tisHidden")
        if tipo == "date":
            out.append("\t\tformatString: dd/mm/yyyy")
        out.append("\t\tsummarizeBy: none")
        out.append(f"\t\tsourceColumn: {c}")
        if tabela == "dim_data" and c in ORDENAR_POR:
            out.append(f"\t\tsortByColumn: {ORDENAR_POR[c]}")
        out.append("")
    if tabela == "dim_data":
        out += ["\thierarchy Calendário", "", "\t\tlevel Ano", "\t\t\tcolumn: ano", "", "\t\tlevel Trimestre",
                "\t\t\tcolumn: trimestre", "", "\t\tlevel Mês", "\t\t\tcolumn: mes", ""]
    if tabela == "dim_produto":
        pass
    tipos_m = ", ".join('{"%s", %s}' % (c, TIPOS[t][1]) for c, t in colunas)
    out += [f"\tpartition {nome(pbi)} = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\tlet",
            "\t\t\t\t    Fonte = PostgreSQL.Database(Servidor, BaseDados, [CreateNavigationProperties = false]),",
            f'\t\t\t\t    Tabela = Fonte{{[Schema = "mart", Item = "{tabela}"]}}[Data],',
            f"\t\t\t\t    Tipos = Table.TransformColumnTypes(Tabela, {{{tipos_m}}})", "\t\t\t\tin", "\t\t\t\t    Tipos", ""]
    return "\n".join(out)


def medidas_tmdl(medidas):
    out = ["table Medidas", ""]
    for n, pasta, formato, descricao, dax in medidas:
        out.append(f"\t/// {descricao}")
        out.append(f"\tmeasure {nome(n)} =")
        out += ["\t\t\t" + l for l in dax]
        if formato == "oculto":
            out.append("\t\tisHidden")
        elif formato != "texto":
            out.append(f"\t\tformatString: {FORMATOS[formato]}")
        out += [f"\t\tdisplayFolder: {pasta}", ""]
    out += ["\tcolumn vazio", "\t\tdataType: string", "\t\tisHidden", "\t\tsummarizeBy: none", "\t\tsourceColumn: vazio", "",
            "\tpartition Medidas = m", "\t\tmode: import", "\t\tsource = #table(type table [vazio = text], {})", ""]
    return "\n".join(out)


def calculada_tmdl(t):
    colunas, dax = CALCULADAS[t]
    out = [f"table {nome(t)}", ""]
    for c, tipo, escondida, ordem in colunas:
        out += [f"\tcolumn {nome(c)}", f"\t\tdataType: {tipo}"] + (["\t\tisHidden"] if escondida else [])
        out += ["\t\tsummarizeBy: none", f"\t\tsourceColumn: [{c}]"] + ([f"\t\tsortByColumn: {ordem}"] if ordem else []) + [""]
    return "\n".join(out + [f"\tpartition {nome(t)} = calculated", "\t\tmode: import", f"\t\tsource = {dax}", ""])


def escrever():
    with ligar() as con, con.cursor() as cur:
        colunas = {t: cur.execute("""SELECT column_name, data_type FROM information_schema.columns
                                     WHERE table_schema = 'mart' AND table_name = %s ORDER BY ordinal_position""",
                                  (t,)).fetchall() for t in TABELAS}
        relacoes = cur.execute("""
            SELECT o.relname, a.attname, d.relname, b.attname FROM pg_constraint c
            JOIN pg_class o ON o.oid = c.conrelid JOIN pg_class d ON d.oid = c.confrelid
            JOIN pg_attribute a ON a.attrelid = o.oid AND a.attnum = c.conkey[1]
            JOIN pg_attribute b ON b.attrelid = d.oid AND b.attnum = c.confkey[1]
            WHERE c.contype = 'f' AND c.connamespace = 'mart'::regnamespace ORDER BY 1, 2""").fetchall()
    definicao = MODELO / "definition"
    if definicao.exists():
        shutil.rmtree(definicao)          # pasta gerada por este script
    (definicao / "tables").mkdir(parents=True)
    grava = lambda p, t: p.write_text(t, encoding="utf-8", newline="\n")

    for t, c in colunas.items():
        grava(definicao / "tables" / f"{TABELAS[t]}.tmdl", tabela_tmdl(t, c))
    medidas = ler_medidas()
    grava(definicao / "tables" / "Medidas.tmdl", medidas_tmdl(medidas))
    for t in CALCULADAS:
        grava(definicao / "tables" / f"{t}.tmdl", calculada_tmdl(t))
    # As chaves estrangeiras do PostgreSQL são as relações do modelo: um para muitos, num só sentido
    grava(definicao / "relationships.tmdl", "\n".join(
        f"relationship {o}_{a}\n\tfromColumn: {nome(TABELAS[o])}.{a}\n\ttoColumn: {nome(TABELAS[d])}.{b}\n" for o, a, d, b in relacoes))
    grava(definicao / "expressions.tmdl", "\n".join(
        f'expression {n} = "{v}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
        for n, v in (("Servidor", "localhost"), ("BaseDados", "bpi"))))
    grava(definicao / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
    grava(definicao / "model.tmdl", "model Model\n\tculture: pt-PT\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
          "\tsourceQueryCulture: pt-PT\n\n\tannotation __PBI_TimeIntelligenceEnabled = 0\n\n"
          + "\n".join(f"ref table {nome(t)}" for t in ["Medidas", *TABELAS.values(), *CALCULADAS]) + "\n")
    grava(MODELO / "definition.pbism", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2", "settings": {}}, indent=2) + "\n")
    print(f"{len(colunas) + len(CALCULADAS)} tabelas, {len(relacoes)} relações e {len(medidas)} medidas escritas em {MODELO.name}")


if __name__ == "__main__":
    escrever()
