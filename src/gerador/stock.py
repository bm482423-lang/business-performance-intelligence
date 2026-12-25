"""Simula o stock dia a dia. Só há venda se houver stock.

Cada combinação produto + local tem um número: local * n_produtos + produto.
"""
import numpy as np

from .dimensoes import ONLINE, sazonalidade_categoria

MOTIVOS = ["Não gostou", "Defeito", "Tamanho ou modelo errado", "Chegou tarde"]


def simular(rng, cal, dim, vendas, linhas):
    n_dias, n_p = len(cal["dias"]), len(dim["cat"])
    sortido = dim["sortido"].ravel()
    n_comb = len(sortido)
    comb_local, comb_prod = np.divmod(np.arange(n_comb), n_p)
    fornecedor = dim["fornecedor"][comb_prod]
    prazo = dim["prazo"][fornecedor]
    lancamento = np.maximum(dim["lancamento"][comb_prod], 0)
    cat = dim["cat"][comb_prod]

    # Linhas ordenadas por dia e combinação, para tratar cada dia de uma vez
    l_dia = vendas["dia"][linhas["venda"]]
    l_local = vendas["local"][linhas["venda"]]
    l_comb = l_local * n_p + linhas["produto"]
    ordem = np.lexsort((linhas["venda"], l_comb, l_dia))
    fronteiras = np.searchsorted(l_dia[ordem], np.arange(n_dias + 1))
    aceite = np.zeros(len(ordem), bool)

    # Devolução decidida à partida para cada linha; só acontece se a venda acontecer
    prob = np.where(l_local == ONLINE, 0.09, 0.035)
    devolve = rng.random(len(ordem)) < prob
    dia_dev = l_dia + rng.integers(1, 31, len(ordem))
    qtd_dev = np.minimum(linhas["quantidade"], rng.integers(1, 5, len(ordem)))
    motivo = rng.choice(4, len(ordem), p=[0.45, 0.2, 0.25, 0.1])
    por_dia = [[] for _ in range(n_dias)]

    # Regra de reposição: encomendar quando o stock desce até ao ponto de encomenda
    dias_ativos = np.maximum(n_dias - lancamento, 1)
    procura_dia = np.bincount(l_comb, linhas["quantidade"], n_comb) / dias_ativos * rng.uniform(0.8, 1.2, n_comb)
    saz = sazonalidade_categoria()
    stock = np.where(sortido & (lancamento == 0), np.ceil(procura_dia * 60) + 2, 0).astype(np.int64)
    chegada = np.full(n_comb, -1)
    pendente = np.zeros(n_comb, np.int64)
    enc_aberta = np.full(n_comb, -1)

    mov = {"dia": [], "comb": [], "tipo": [], "qtd": [], "ref": []}
    enc = {"dia": [], "comb": [], "prevista": [], "rececao": [], "pedida": [], "recebida": []}
    dev, saldos = [], []
    n_enc = 0

    def registar(dia, comb, tipo, qtd, ref):
        mov["dia"].append(np.full(len(comb), dia))
        mov["comb"].append(comb)
        mov["tipo"].append(np.full(len(comb), tipo))
        mov["qtd"].append(qtd)
        mov["ref"].append(ref)

    ini = np.flatnonzero(stock > 0)
    registar(0, ini, 0, stock[ini].copy(), np.full(len(ini), -1))
    rutura = np.zeros(n_comb, int)

    for d in range(n_dias):
        # 1. Chegam encomendas
        c = np.flatnonzero(chegada == d)
        if len(c):
            stock[c] += pendente[c]
            registar(d, c, 1, pendente[c].copy(), enc_aberta[c].copy())
            chegada[c] = -1
        # 2. Voltam devoluções. As que têm defeito saem logo como quebra
        if por_dia[d]:
            k = np.array(por_dia[d])
            np.add.at(stock, l_comb[k], qtd_dev[k])
            registar(d, l_comb[k], 3, qtd_dev[k], k)
            dev.append(np.column_stack([np.full(len(k), d), k]))
            defeito = k[motivo[k] == 1]
            np.add.at(stock, l_comb[defeito], -qtd_dev[defeito])
            registar(d, l_comb[defeito], 4, -qtd_dev[defeito], defeito)
        # 3. Vendas do dia, enquanto houver stock
        k = ordem[fronteiras[d]:fronteiras[d + 1]]
        if len(k):
            comb, qtd = l_comb[k], linhas["quantidade"][k]
            acumulado = np.cumsum(qtd)
            novo = np.r_[True, comb[1:] != comb[:-1]]
            antes = np.where(novo, acumulado - qtd, 0)
            acumulado = acumulado - np.maximum.accumulate(antes)
            ok = acumulado <= stock[comb]
            k = k[ok]
            aceite[k] = True
            np.add.at(stock, l_comb[k], -linhas["quantidade"][k])
            registar(d, l_comb[k], 2, -linhas["quantidade"][k], k)
            for j in k[devolve[k] & (dia_dev[k] < n_dias)]:
                por_dia[dia_dev[j]].append(j)
        # 4. Pequenas perdas de inventário
        if d % 30 == 15:
            c = np.flatnonzero((stock > 3) & (rng.random(n_comb) < 0.01))
            stock[c] -= 1
            registar(d, c, 5, np.full(len(c), -1), np.full(len(c), -1))
        # 5. Revisão semanal: cada local revê o stock num dia diferente
        ritmo = procura_dia * saz[cat, (cal["mes_ano"][min(d + 20, n_dias - 1)] - 1)]
        ponto = np.ceil(ritmo * (prazo + 7) * 1.25)
        c = np.flatnonzero(sortido & (d % 7 == comb_local % 7) & (chegada < 0) & (stock <= ponto)
                           & (d >= lancamento - 45))
        if len(c):
            pedida = np.maximum(2, np.ceil(ponto[c] + ritmo[c] * 45 - stock[c])).astype(np.int64)
            falta = rng.random(len(c)) < 0.04
            recebida = np.where(falta, np.maximum(1, (pedida * 0.8).astype(np.int64)), pedida)
            demora = np.maximum(1, np.round(rng.normal(prazo[c], prazo[c] * 0.18)))
            atrasado = (fornecedor[c] == 0) & (cal["ano"][d] == 2025)
            demora = np.where(atrasado, demora * 1.35, demora).astype(int)
            chegada[c], pendente[c] = d + demora, recebida
            enc_aberta[c] = np.arange(n_enc, n_enc + len(c))
            n_enc += len(c)
            chegou = d + demora < n_dias
            for nome, valor in (("dia", np.full(len(c), d)), ("comb", c), ("prevista", d + prazo[c]),
                                ("rececao", np.where(chegou, d + demora, -9999)), ("pedida", pedida),
                                ("recebida", np.where(chegou, recebida, 0))):
                enc[nome].append(valor)
        # 6. Dias em rutura e fotografia no fim do mês
        ativo = sortido & (lancamento <= d)
        rutura += ativo & (stock == 0)
        if d == n_dias - 1 or cal["mes"][d + 1] != cal["mes"][d]:
            c = np.flatnonzero(ativo | (stock > 0))
            saldos.append(np.column_stack([np.full(len(c), d), c, stock[c], rutura[c]]))
            rutura[:] = 0

    junta = lambda dic: {k: np.concatenate(v) for k, v in dic.items()}
    return dict(aceite=aceite, mov=junta(mov), enc=junta(enc), dev=np.concatenate(dev),
                qtd_dev=qtd_dev, motivo=motivo, saldos=np.concatenate(saldos),
                comb_local=comb_local, comb_prod=comb_prod)
