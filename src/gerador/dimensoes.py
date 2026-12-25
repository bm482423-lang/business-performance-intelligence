"""Tabelas de referência: quem, o quê e onde.

Os valores em dinheiro são guardados em cêntimos (números inteiros),
para não haver erros de arredondamento. As datas são "dias desde o início".
"""
import numpy as np

# nome, departamento, preço mediano (EUR), margem, IVA %, peso na procura, sazonalidade {mês: fator}
CATEGORIAS = [
    ("Casa e Cozinha", "Casa", 24, 0.45, 23, 1.3, {11: 1.2, 12: 1.4}),
    ("Têxteis-lar", "Casa", 20, 0.50, 23, 1.0, {1: 1.4, 10: 1.2, 11: 1.2}),
    ("Decoração", "Casa", 18, 0.52, 23, 0.9, {11: 1.3, 12: 1.7}),
    ("Papelaria", "Escritório", 6, 0.48, 23, 1.3, {8: 1.8, 9: 2.4}),
    ("Brinquedos", "Infantil", 16, 0.42, 23, 0.9, {11: 1.6, 12: 2.6}),
    ("Eletrónica e Acessórios", "Tecnologia", 45, 0.27, 23, 0.9, {11: 1.6, 12: 1.6}),
    ("Desporto", "Lazer", 28, 0.41, 23, 0.8, {1: 1.3, 5: 1.2, 6: 1.3, 7: 1.3}),
    ("Beleza", "Cuidado Pessoal", 12, 0.50, 23, 1.0, {2: 1.2, 12: 1.4}),
    ("Jardim", "Exterior", 22, 0.42, 23, 0.6,
     {1: 0.4, 2: 0.6, 3: 1.6, 4: 1.9, 5: 1.9, 6: 1.5, 11: 0.4, 12: 0.4}),
    ("Mercearia Gourmet", "Alimentação", 8, 0.35, 13, 1.1, {4: 1.2, 12: 2.0}),
]

# nome, cidade, região, área em m2
LOJAS = [
    ("Loja Lisboa Centro", "Lisboa", "Lisboa", 420), ("Loja Porto Baixa", "Porto", "Norte", 390),
    ("Loja Braga", "Braga", "Norte", 300), ("Loja Coimbra", "Coimbra", "Centro", 280),
    ("Loja Setúbal", "Setúbal", "Lisboa", 290), ("Loja Faro", "Faro", "Algarve", 250),
    ("Loja Aveiro", "Aveiro", "Centro", 240), ("Loja Leiria", "Leiria", "Centro", 230),
    ("Loja Évora", "Évora", "Alentejo", 180), ("Loja Viseu", "Viseu", "Centro", 200),
    ("Loja Guimarães", "Guimarães", "Norte", 220), ("Loja Almada", "Almada", "Lisboa", 260),
    ("Loja Cascais", "Cascais", "Lisboa", 270), ("Loja Funchal", "Funchal", "Madeira", 210),
    ("Loja Vila Real", "Vila Real", "Norte", 160),
]
ONLINE = 15          # posição do local online (as lojas ocupam 0 a 14)
SEDE = 16            # custos centrais, sem vendas nem stock
LOJA_EM_QUEDA = 4    # Setúbal
CATEGORIA_CUSTO = 0  # Casa e Cozinha

TIPOS_DESPESA = [
    (1, "Rendas", "Direta"), (2, "Pessoal", "Direta"), (3, "Energia", "Direta"),
    (4, "Logística e entregas", "Direta"), (5, "Administração", "Central"),
    (6, "Sistemas de informação", "Central"), (7, "IRC estimado", "Imposto"),
]

PROPRIOS = ["Ana", "Rui", "Marta", "João", "Inês", "Pedro", "Sofia", "Tiago", "Carla", "Nuno"]
APELIDOS = ["Silva", "Costa", "Ferreira", "Almeida", "Rocha", "Martins", "Lopes", "Pinto", "Sousa", "Matos"]
PAISES = ["Portugal", "Espanha", "França", "Alemanha", "Itália", "China"]
PRAZO_PAIS = {"Portugal": 6, "Espanha": 9, "França": 13, "Alemanha": 14, "Itália": 14, "China": 38}
ESCALOES = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]


def calendario(cfg):
    dias = np.arange(np.datetime64(cfg["data_inicio"]), np.datetime64(cfg["data_fim"]) + np.timedelta64(1, "D"))
    meses = dias.astype("datetime64[M]")
    indice_mes = (meses - meses[0]).astype(int)
    return {
        "dias": dias,
        "mes": indice_mes,                               # 0, 1, 2... desde o início
        "mes_ano": meses.astype(int) % 12 + 1,           # 1 a 12
        "ano": dias.astype("datetime64[Y]").astype(int) + 1970,
        "dia_semana": (dias.astype(int) + 3) % 7,        # 0 = segunda-feira
        "n_meses": int(indice_mes[-1]) + 1,
    }


def criar(rng, cfg, cal):
    n_p, n_c, n_f = cfg["produtos"], cfg["clientes"], cfg["fornecedores"]
    n_cat, n_dias = len(CATEGORIAS), len(cal["dias"])

    # Fornecedores. O número 1 é o que passa a atrasar-se em 2025.
    pais = rng.choice(PAISES, n_f, p=[0.42, 0.2, 0.1, 0.09, 0.09, 0.1])
    pais[0] = "Espanha"
    prazo = np.array([PRAZO_PAIS[p] for p in pais]) + rng.integers(0, 4, n_f)

    # Produtos: preço em torno da mediana da categoria, popularidade muito desigual
    cat = np.arange(n_p) % n_cat
    mediana = np.array([c[2] for c in CATEGORIAS])[cat]
    margem = np.array([c[3] for c in CATEGORIAS])[cat] + rng.normal(0, 0.04, n_p)
    preco = np.maximum(100, np.round(mediana * rng.lognormal(0, 0.45, n_p) * 100)).astype(np.int64)
    custo = np.round(preco * (1 - margem)).astype(np.int64)
    posicao = np.empty(n_p)
    posicao[rng.permutation(n_p)] = np.arange(1, n_p + 1)
    popularidade = np.array([c[5] for c in CATEGORIAS])[cat] / posicao ** 0.75
    fornecedor = rng.integers(0, n_f, n_p)
    fornecedor[rng.choice(n_p, max(3, n_p // 20), replace=False)] = 0
    lancamento = np.where(rng.random(n_p) < 0.12, rng.integers(60, n_dias - 200, n_p), -400)

    # Preço e custo por mês. O preço sobe 3 % em cada janeiro; o custo sobe aos poucos.
    m = np.arange(cal["n_meses"])
    fator_preco = 1.03 ** (m // 12)
    fator_custo = np.tile(1.03 ** (m / 12), (n_cat, 1))
    fator_custo[CATEGORIA_CUSTO, m >= 26] *= 1.16          # a partir de março de 2025
    preco_mes = np.round(preco[:, None] * fator_preco).astype(np.int64)
    custo_mes = np.round(custo[:, None] * fator_custo[cat]).astype(np.int64)

    # Locais e sortido: cada loja só vende parte dos produtos, o online vende todos
    n_locais = len(LOJAS) + 1
    sortido = rng.random((n_locais, n_p)) < cfg["sortido_por_loja"]
    sortido[ONLINE] = True

    # Clientes: um terço já existia, os outros registam-se ao longo do período
    antigo = rng.random(n_c) < 0.35
    registo = np.where(antigo, -rng.integers(1, 900, n_c), rng.integers(0, n_dias - 15, n_c))
    saida = np.maximum(registo, 0) + rng.exponential(700, n_c).astype(int) + 1
    area = np.array([l[3] for l in LOJAS], float)
    loja_habitual = rng.choice(len(LOJAS), n_c, p=area / area.sum())
    aquisicao = np.where(rng.random(n_c) < 0.35, 2, 1)
    distrito = np.array([l[1] for l in LOJAS], dtype=object)[loja_habitual]
    distrito[rng.random(n_c) < 0.02] = ""                   # em falta: gera aviso, não erro

    # Colaboradores: 4 por loja
    n_col = len(LOJAS) * 4
    nomes = [f"{PROPRIOS[a]} {APELIDOS[b]}" for a, b in
             zip(rng.integers(0, 10, n_col), rng.integers(0, 10, n_col))]

    tabelas = {
        "categorias": [np.arange(1, n_cat + 1), [c[0] for c in CATEGORIAS], [c[1] for c in CATEGORIAS]],
        "fornecedores": [np.arange(1, n_f + 1), [f"Fornecedor {i:03d}" for i in range(1, n_f + 1)], pais, prazo],
        "produtos": [np.arange(1, n_p + 1),
                     [f"{CATEGORIAS[c][0]} {i:04d}" for i, c in enumerate(cat, 1)],
                     cat + 1, fornecedor + 1, preco, custo,
                     np.array([c[4] for c in CATEGORIAS])[cat], lancamento],
        "canais": [[1, 2], ["Loja física", "Online"]],
        "locais": [np.arange(1, 18), [l[0] for l in LOJAS] + ["Loja Online", "Sede"],
                   ["Loja"] * 15 + ["Online", "Sede"], [l[1] for l in LOJAS] + ["Lisboa", "Lisboa"],
                   [l[2] for l in LOJAS] + ["Online", "Sede"], [l[3] for l in LOJAS] + [-1, -1]],
        "colaboradores": [np.arange(1, n_col + 1), nomes, np.arange(n_col) // 4 + 1,
                          ["Responsável de loja" if i % 4 == 0 else "Vendas" for i in range(n_col)],
                          -rng.integers(1, 2000, n_col)],
        "clientes": [np.arange(1, n_c + 1), [f"Cliente {i:05d}" for i in range(1, n_c + 1)],
                     rng.choice(ESCALOES, n_c, p=[0.12, 0.22, 0.24, 0.19, 0.13, 0.10]),
                     distrito, registo, aquisicao],
        "tipos_despesa": [list(x) for x in zip(*TIPOS_DESPESA)],
    }
    dim = dict(cat=cat, popularidade=popularidade, fornecedor=fornecedor, prazo=prazo,
               lancamento=lancamento, preco_mes=preco_mes, custo_mes=custo_mes, sortido=sortido,
               registo=registo, saida=saida, loja_habitual=loja_habitual,
               peso_cliente=np.minimum(rng.lognormal(0, 0.7, n_c), 5), area=area)
    return dim, tabelas


def sazonalidade_categoria():
    """Matriz categoria x mês do ano (1 a 12, na posição 0 a 11)."""
    matriz = np.ones((len(CATEGORIAS), 12))
    for i, c in enumerate(CATEGORIAS):
        for mes, fator in c[6].items():
            matriz[i, mes - 1] = fator
    return matriz
