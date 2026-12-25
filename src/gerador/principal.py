"""Gera a empresa fictícia.

Uso, na raiz do projeto:  .venv\\Scripts\\python -m src.gerador config\\reduzido.json
"""
import json
import pathlib
import time

import numpy as np

from . import dimensoes, escrita, financas, stock, vendas

TIPOS_MOV = np.array(["INICIAL", "RECECAO", "VENDA", "DEVOLUCAO", "QUEBRA", "PERDA"], dtype=object)


def gerar(cfg, pasta):
    rng = np.random.default_rng(cfg["semente"])
    pasta = pathlib.Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    cal = dimensoes.calendario(cfg)
    dia0, n_p = cal["dias"][0], cfg["produtos"]
    dim, tab = dimensoes.criar(rng, cfg, cal)
    camp = vendas.criar_campanhas(cal)
    v, l = vendas.criar_procura(rng, cfg, cal, dim, camp)
    s = stock.simular(rng, cal, dim, v, l)

    # Ficam só as linhas que tinham stock. As vendas são renumeradas a partir de 1
    ok = np.flatnonzero(s["aceite"])
    l = {k: a[ok] for k, a in l.items()}
    usadas, l_id = np.unique(l["venda"], return_inverse=True)
    v = {k: a[usadas] for k, a in v.items()}
    n_v = len(usadas)
    if n_v < cfg["vendas_minimas"]:
        raise ValueError(f"Só há {n_v} vendas; eram precisas {cfg['vendas_minimas']}")
    inicio = np.r_[0, np.flatnonzero(np.diff(l_id)) + 1]
    num = np.arange(len(l_id)) - np.repeat(inicio, np.diff(np.r_[inicio, len(l_id)])) + 1
    canal = np.where(v["local"] == dimensoes.ONLINE, 2, 1)

    # Dinheiro, em cêntimos
    l_dia, l_local = v["dia"][l_id], v["local"][l_id]
    l_mes = cal["mes"][l_dia]
    preco = dim["preco_mes"][l["produto"], l_mes]
    custo = dim["custo_mes"][l["produto"], l_mes]
    valor = (l["quantidade"] * preco * (100 - l["desconto"]) + 50) // 100
    custo_total = l["quantidade"] * custo

    # Devoluções: o valor é a parte proporcional da linha vendida
    nova_pos = np.full(len(s["aceite"]), -1)
    nova_pos[ok] = np.arange(len(ok))
    d_dia, d_linha = s["dev"][:, 0], nova_pos[s["dev"][:, 1]]
    d_qtd, d_motivo = s["qtd_dev"][s["dev"][:, 1]], s["motivo"][s["dev"][:, 1]]
    q = l["quantidade"][d_linha]
    d_valor = (2 * valor[d_linha] * d_qtd + q) // (2 * q)
    d_custo = custo[d_linha] * d_qtd

    # Receita e lucro bruto por mês, local e categoria
    forma = (cal["n_meses"], dimensoes.ONLINE + 1, len(dimensoes.CATEGORIAS))
    rec, luc = np.zeros(forma), np.zeros(forma)
    chave = (l_mes, l_local, dim["cat"][l["produto"]])
    np.add.at(rec, chave, valor)
    np.add.at(luc, chave, valor - custo_total)
    chave = (cal["mes"][d_dia], l_local[d_linha], dim["cat"][l["produto"][d_linha]])
    np.add.at(rec, chave, -d_valor)
    np.add.at(luc, chave, -(d_valor - d_custo))
    cc = financas.custos_campanha(rng, cal, camp, l["campanha"], canal[l_id], valor)
    desp = financas.despesas(rng, cal, dim, rec.sum(axis=2), luc.sum(axis=2), cc)
    orc = financas.orcamento(cal, rec, luc)

    m, e, sal = s["mov"], s["enc"], s["saldos"]
    # A referência liga o movimento à venda, à devolução ou à encomenda que o causou
    ref = np.full(len(m["ref"]), "", dtype=object)
    de_linha = np.isin(m["tipo"], (2, 3, 4))
    pos = nova_pos[m["ref"][de_linha]]
    ref[de_linha] = [f"V{a}-{b}" for a, b in zip((l_id[pos] + 1).tolist(), num[pos].tolist())]
    de_enc = m["tipo"] == 1
    ref[de_enc] = [f"E{a}" for a in (m["ref"][de_enc] + 1).tolist()]
    seq = lambda n: np.arange(1, n + 1)
    loc, prd = s["comb_local"], s["comb_prod"]
    tab["campanhas"] = [seq(len(camp)), [c[0] for c in camp], [c[1] for c in camp],
                        [c[2] for c in camp], [c[3] for c in camp], [c[4] for c in camp]]
    tab["campanha_custos"] = [cc[:, 0], cc[:, 1], cc[:, 2], cc[:, 3]]
    tab["vendas"] = [seq(n_v), v["dia"], v["local"] + 1, canal,
                     np.where(v["cliente"] < 0, -1, v["cliente"] + 1), v["colaborador"]]
    tab["vendas_linhas"] = [l_id + 1, num, l["produto"] + 1, l["quantidade"], preco, l["desconto"], custo,
                            np.where(l["campanha"] < 0, -1, l["campanha"] + 1)]
    tab["devolucoes"] = [seq(len(d_dia)), l_id[d_linha] + 1, num[d_linha], d_dia, d_qtd,
                         [stock.MOTIVOS[i] for i in d_motivo]]
    e_prod = prd[e["comb"]]
    tab["encomendas"] = [seq(len(e["dia"])), dim["fornecedor"][e_prod] + 1, loc[e["comb"]] + 1, e_prod + 1, e["dia"],
                         e["prevista"], e["rececao"], e["pedida"], e["recebida"], dim["custo_mes"][e_prod, cal["mes"][e["dia"]]]]
    tab["movimentos_stock"] = [seq(len(m["dia"])), m["dia"], loc[m["comb"]] + 1, prd[m["comb"]] + 1,
                               TIPOS_MOV[m["tipo"]], m["qtd"], ref]
    tab["saldos_stock"] = [sal[:, 0], loc[sal[:, 1]] + 1, prd[sal[:, 1]] + 1, sal[:, 2], sal[:, 3],
                           dim["custo_mes"][prd[sal[:, 1]], cal["mes"][sal[:, 0]]]]
    tab["despesas"] = [desp[:, i] for i in range(5)]
    tab["orcamento"] = [orc[:, i] for i in range(5)]

    # Escrever ficheiros, com os erros plantados misturados
    dados = {t: escrita.linhas_de(t, tab.pop(t), dia0) for t in escrita.ESQUEMA}
    for i, c in enumerate(dados["campanhas"]):       # categoria 0 = campanha para todas
        if c[2] == "0":
            dados["campanhas"][i] = c[:2] + ("",) + c[3:]
    erros = escrita.plantar_erros(rng, cfg["erros_por_regra"], dados)
    onde = []
    for t, linhas in dados.items():
        if t == "orcamento":
            escrita.escrever_excel(pasta / "orcamento.xlsx", t, linhas)
        else:
            onde += escrita.escrever_csv(rng, pasta, t, linhas, erros.get(t, []))

    # Lista de controlo: não entra na base de dados, serve só para os testes
    controlo = {
        "conjunto": cfg["nome"], "semente": cfg["semente"],
        "linhas_corretas": {t: len(x) for t, x in dados.items()},
        "clientes_sem_distrito": sum(c[3] == "" for c in dados["clientes"]),
        "receita_antes_devolucoes": int(valor.sum()) / 100,
        "valor_devolvido": int(d_valor.sum()) / 100,
        "custo_vendas": int(custo_total.sum() - d_custo.sum()) / 100,
        "custo_campanhas": int(cc[:, 3].sum()) / 100,
        "despesas_com_irc": int(desp[:, 3].sum()) / 100,
        "erros": [list(o) for o in onde],
    }
    (pasta / "controlo.json").write_text(json.dumps(controlo, ensure_ascii=False, indent=1), encoding="utf-8")
    return controlo


def main(argv):
    raiz = pathlib.Path(__file__).resolve().parents[2]
    cfg = json.loads(pathlib.Path(argv[0]).read_text(encoding="utf-8"))
    t = time.perf_counter()
    c = gerar(cfg, raiz / "data" / "raw" / cfg["nome"])
    print(f"Conjunto {c['conjunto']} gerado em {time.perf_counter() - t:.1f} s")
    for nome, n in c["linhas_corretas"].items():
        print(f"  {nome:<18}{n:>9}")
    rl = c["receita_antes_devolucoes"] - c["valor_devolvido"]
    res = rl - c["custo_vendas"] - c["custo_campanhas"] - c["despesas_com_irc"]
    print(f"Receita líquida {rl:,.2f} EUR | lucro líquido {res:,.2f} EUR | erros plantados {len(c['erros'])}")
