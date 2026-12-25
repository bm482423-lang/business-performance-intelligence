"""Custos de campanha, despesas mensais e orçamento. Dinheiro em cêntimos."""
import numpy as np

from .dimensoes import LOJAS, ONLINE, SEDE

TAXA_IRC = {2023: 0.21, 2024: 0.21, 2025: 0.20}


def custos_campanha(rng, cal, campanhas, l_campanha, l_canal, valor):
    """O investimento é uma fração da receita que a campanha obteve em cada canal.

    Limitação conhecida: por construção, o investimento depende da receita.
    Por isso o ROAS não serve para provar que gastar mais faz vender mais.
    """
    linhas = []
    for i, (nome, _, d0, d1, _, _) in enumerate(campanhas):
        fracao = 0.45 if nome.startswith("Semana Louca") else rng.uniform(0.07, 0.16)
        meses = np.unique(cal["mes"][d0:d1 + 1])
        for canal in (1, 2):
            receita = valor[(l_campanha == i) & (l_canal == canal)].sum()
            total = max(int(receita * fracao), 5000)
            for m in meses:
                dias = (cal["mes"][d0:d1 + 1] == m).sum()
                linhas.append((i + 1, canal, m, int(round(total * dias / (d1 - d0 + 1)))))
    return np.array(linhas, dtype=np.int64)


def despesas(rng, cal, dim, receita, lucro_bruto, custo_campanhas):
    """receita e lucro_bruto: matrizes mês x local. Devolve mês, local, tipo, valor, orçado."""
    n_meses = cal["n_meses"]
    media = receita[:12, :ONLINE].sum() / 12                      # receita mensal das lojas em 2023
    parte = dim["area"] / dim["area"].sum()
    online = receita[:, ONLINE]
    total_mes = receita[:12].sum() / 12
    inverno = np.array([1.35, 1.3, 1.1, 0.95, 0.9, 0.9, 1.0, 1.0, 0.9, 0.95, 1.1, 1.3])
    linhas = []

    def juntar(m, local, tipo, valor, orcado):
        linhas.append((m, local + 1, tipo, int(round(valor)), int(round(orcado / 100)) * 100))

    for m in range(n_meses):
        ano, mes = m // 12, m % 12
        for l in range(len(LOJAS)):
            for tipo, peso, subida, ruido in ((1, 0.075, 1.025, 0.0), (2, 0.125, 1.045, 0.03),
                                              (3, 0.015, 1.03, 0.08), (4, 0.012, 1.02, 0.08)):
                base = media * parte[l] * peso * subida ** ano * (inverno[mes] if tipo == 3 else 1)
                juntar(m, l, tipo, base * (1 + rng.normal(0, ruido) if ruido else 1), base * 0.99)
        base = total_mes * 0.18
        juntar(m, ONLINE, 2, base * 0.10 * 1.045 ** ano * (1 + rng.normal(0, 0.02)), base * 0.10 * 1.04 ** ano)
        juntar(m, ONLINE, 4, online[m] * 0.11 * 1.03 ** ano * (1 + rng.normal(0, 0.04)), online[m] * 0.108)
        juntar(m, SEDE, 5, total_mes * 0.055 * 1.035 ** ano * (1 + rng.normal(0, 0.03)), total_mes * 0.055 * 1.03 ** ano)
        juntar(m, SEDE, 6, total_mes * 0.02 * 1.06 ** ano * (1 + rng.normal(0, 0.03)), total_mes * 0.02 * 1.05 ** ano)

    # IRC estimado: taxa sobre o resultado do ano, repartida por 12 meses iguais
    tabela = np.array(linhas, dtype=np.int64)
    for a in range(n_meses // 12):
        no_ano = tabela[:, 0] // 12 == a
        resultado = lucro_bruto[a * 12:a * 12 + 12].sum() - tabela[no_ano, 3].sum() \
            - custo_campanhas[custo_campanhas[:, 2] // 12 == a, 3].sum()
        imposto = max(0, resultado) * TAXA_IRC[int(cal["ano"][0]) + a] / 12
        for m in range(a * 12, a * 12 + 12):
            juntar(m, SEDE, 7, imposto, imposto)
    return np.array(linhas, dtype=np.int64)


def orcamento(cal, receita_cat, lucro_cat):
    """Orçamento = ano anterior + 6 %, com a sazonalidade do ano anterior.
    Em 2023 não há ano anterior: usa-se o próprio ano menos 3 %.
    receita_cat e lucro_cat: matrizes mês x local x categoria.
    """
    linhas = []
    for m in range(cal["n_meses"]):
        ano, mes = divmod(m, 12)
        base = max(ano - 1, 0)
        fator = 1.06 if ano else 0.97
        janela = slice(base * 12, base * 12 + 12)
        total_mes = receita_cat[janela].sum(axis=(1, 2))
        peso = total_mes[mes] / total_mes.sum()
        rec = receita_cat[janela].sum(axis=0) * peso * fator
        luc = lucro_cat[janela].sum(axis=0) * peso * fator
        for l in range(rec.shape[0]):
            for c in range(rec.shape[1]):
                linhas.append((m, l + 1, c + 1, int(round(rec[l, c] / 100)) * 100, int(round(luc[l, c] / 100)) * 100))
    return np.array(linhas, dtype=np.int64)
