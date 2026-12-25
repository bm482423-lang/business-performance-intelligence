"""Procura: que vendas os clientes querem fazer, antes de olhar para o stock."""
import numpy as np

from .dimensoes import LOJA_EM_QUEDA, LOJAS, ONLINE, sazonalidade_categoria

SAZONALIDADE_LOJA = np.array([0.95, 0.80, 0.88, 0.92, 0.95, 0.95, 1.0, 0.95, 1.0, 0.95, 1.2, 1.6])
DIA_SEMANA = np.array([0.8, 0.8, 0.85, 0.9, 1.15, 1.45, 1.05])

# nome, (mês, dia) início, (mês, dia) fim, categoria (0 = todas), desconto %, aumento de procura
CAMPANHAS_ANUAIS = [
    ("Saldos de Inverno", (1, 8), (1, 31), 2, 20, 0.15),
    ("Primavera no Jardim", (4, 1), (4, 21), 9, 15, 0.08),
    ("Regresso às Aulas", (8, 25), (9, 14), 4, 10, 0.12),
    ("Black Friday", (11, 20), (11, 30), 0, 20, 0.45),
    ("Natal", (12, 5), (12, 23), 5, 10, 0.10),
]
# Campanha só de 2025: desconto alto e pouco aumento de procura
CAMPANHA_FRACA = ("Semana Louca", (5, 10), (6, 8), 0, 35, 0.10)


def criar_campanhas(cal):
    linhas = []
    for ano in np.unique(cal["ano"]):
        lista = CAMPANHAS_ANUAIS + ([CAMPANHA_FRACA] if ano == 2025 else [])
        for nome, ini, fim, categoria, desconto, aumento in lista:
            d0, d1 = (int((np.datetime64(f"{ano}-{m:02d}-{d:02d}") - cal["dias"][0]).astype(int))
                      for m, d in (ini, fim))
            linhas.append((f"{nome} {ano}", categoria, d0, d1, desconto, aumento))
    linhas.sort(key=lambda x: x[2])
    return linhas


def _escolher_clientes(rng, dim, dia, local):
    """Escolhe o cliente de cada venda. -1 significa cliente não identificado."""
    cliente = np.full(len(dia), -1)
    identificar = (local == ONLINE) | (rng.random(len(dia)) < 0.65)
    for l in range(len(LOJAS) + 1):
        por_escolher = np.flatnonzero(identificar & (local == l))
        grupo = np.arange(len(dim["registo"])) if l == ONLINE else np.flatnonzero(dim["loja_habitual"] == l)
        if len(grupo) == 0:
            continue
        peso = dim["peso_cliente"][grupo] / dim["peso_cliente"][grupo].sum()
        for _ in range(40):   # tenta de novo quando o cliente ainda não existia ou já saiu
            if len(por_escolher) == 0:
                break
            tentativa = rng.choice(grupo, len(por_escolher), p=peso)
            d = dia[por_escolher]
            valido = (dim["registo"][tentativa] <= d) & (dim["saida"][tentativa] >= d)
            cliente[por_escolher[valido]] = tentativa[valido]
            por_escolher = por_escolher[~valido]
    return cliente


def criar_procura(rng, cfg, cal, dim, campanhas):
    n_dias, n_locais = len(cal["dias"]), len(LOJAS) + 1
    # 12 % a mais, porque algumas vendas se perdem por falta de stock
    n = int(cfg["vendas_minimas"] * 1.12)

    # Peso de cada dia e de cada local
    t = np.arange(n_dias) / 365.25
    peso_dia = (1 + 0.05 * t) * SAZONALIDADE_LOJA[cal["mes_ano"] - 1] * DIA_SEMANA[cal["dia_semana"]]
    for _, _, d0, d1, _, aumento in campanhas:
        peso_dia[d0:d1 + 1] *= 1 + aumento
    peso_local = np.tile(np.append(dim["area"] / dim["area"].sum(), 0.0), (n_dias, 1))
    peso_local[:, ONLINE] = 0.18 + 0.07 * t                                   # o online cresce
    queda = np.clip((np.arange(n_dias) - 540) / 540, 0, 1) * 0.45             # Setúbal cai
    peso_local[:, LOJA_EM_QUEDA] *= 1 - queda
    datas = cal["dias"].astype(str)
    fechado = np.array([d[5:] in ("01-01", "12-25") for d in datas])
    peso_local[fechado, :ONLINE] = 0
    peso = (peso_dia[:, None] * peso_local).ravel()
    escolha = np.sort(rng.choice(n_dias * n_locais, n, p=peso / peso.sum()))
    dia, local = escolha // n_locais, escolha % n_locais

    cliente = _escolher_clientes(rng, dim, dia, local)
    # No online é sempre preciso ter cliente: sem cliente possível, a venda não existe
    manter = ~((local == ONLINE) & (cliente < 0))
    dia, local, cliente = dia[manter], local[manter], cliente[manter]
    n = len(dia)
    colaborador = np.where(local == ONLINE, -1, local * 4 + rng.integers(0, 4, n) + 1)

    # Linhas: quantos produtos leva cada venda, e quais
    n_linhas = np.minimum(1 + rng.poisson(1.35, n), 7)
    venda = np.repeat(np.arange(n), n_linhas)
    l_dia, l_local = dia[venda], local[venda]
    l_mes = cal["mes"][l_dia]
    saz = sazonalidade_categoria()
    produto = np.empty(len(venda), int)
    primeiro_dia = np.array([np.argmax(cal["mes"] == m) for m in range(cal["n_meses"])])
    ordem = np.argsort(l_mes * n_locais + l_local, kind="stable")
    grupos, inicio = np.unique((l_mes * n_locais + l_local)[ordem], return_index=True)
    for g, idx in zip(grupos, np.split(ordem, inicio[1:])):
        mes, loc = divmod(int(g), n_locais)
        p = dim["popularidade"] * dim["sortido"][loc] * saz[dim["cat"], mes % 12]
        p = p * (dim["lancamento"] <= primeiro_dia[mes])
        produto[idx] = rng.choice(len(p), len(idx), p=p / p.sum())

    # O mesmo produto não aparece duas vezes na mesma venda
    _, unicos = np.unique(venda * len(dim["cat"]) + produto, return_index=True)
    venda, produto = venda[unicos], produto[unicos]
    l_dia = dia[venda]
    quantidade = rng.choice([1, 2, 3, 4], len(venda), p=[0.76, 0.16, 0.05, 0.03])

    # Descontos: de campanha ou comerciais
    campanha = np.full(len(venda), -1)
    desconto = np.where(rng.random(len(venda)) < 0.05, 5, 0)
    for i, (_, categoria, d0, d1, pct, _) in enumerate(campanhas):
        elegivel = (l_dia >= d0) & (l_dia <= d1)
        if categoria:
            elegivel &= dim["cat"][produto] == categoria - 1
        elegivel &= rng.random(len(venda)) < 0.7
        campanha[elegivel], desconto[elegivel] = i, pct

    return (dict(dia=dia, local=local, cliente=cliente, colaborador=colaborador),
            dict(venda=venda, produto=produto, quantidade=quantidade, desconto=desconto, campanha=campanha))
