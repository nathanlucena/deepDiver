"""Praia da abertura (DIVE-44) em camadas, com as pranchas e a prévia. Uso: python -X utf8 -B praia.py

O cenário tem 180x400: a câmera mostra 180x320 a partir de y=40 em 9:16, e 176x391 a partir de (2, 4) em 9:20.
Grava as camadas em pecas/ e as pranchas em amostra/sprint-7. Só lê o fundo do andar 1 (fundo/pecas) e a
personagem (protagonista/animacoes), que já foram aprovados.
"""
import base64, json, math, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI)
for p in ("protagonista", "icones"): sys.path.insert(0, os.path.join(ARTE, p))
from tela import *
from gerar import texto, amplia, LETRA, TINTA, PAINEL
LETRA["Ç"] = "34432"
PECAS = os.path.join(AQUI, "pecas"); AMOSTRA = os.path.join(ARTE, "amostra", "sprint-7")
for p in (PECAS, AMOSTRA): os.makedirs(p, exist_ok=True)

L, A = 180, 400
HORIZONTE, AGUA = 252, 318            # linha do horizonte e linha da água na frente
CEU = [hx(c) for c in ("#7cc4e0", "#a0dbeb", "#c8f0f5")]
BRANCO, CLARO = hx("#e8f4f2"), hx("#a5ecec")
MAR = [hx(c) for c in ("#3590c6", "#3f9fd0", "#63bde0")]
k, d, n, m = (hx(c) for c in ("#1f1d3d", "#34345c", "#4b4f7d", "#6f7aa3"))
u, y_, Y = hx("#b87f4c"), hx("#e3b96c"), hx("#f9e6a6")
MARINHO = hx("#101e46")
dentro = lambda T, x, y: 0 <= y < len(T) and 0 <= x < len(T[0])
def ponto(T, x, y, c):
    if dentro(T, x, y): T[y][x] = c
def degrau(y, x, cortes, tons):
    """Tons em faixas, com passagem pontilhada como no fundo dos andares. cortes: (linha, altura da passagem)."""
    cor = tons[0]
    for (t0, h), c in zip(cortes, tons[1:]):
        if y >= t0 + h or (y >= t0 and (y - t0 + .5) / h * 16 > BAYER[y % 4][x % 4]): cor = c
    return cor

# ---- 1. céu, mar e o recife do andar 1 debaixo da superfície: camada opaca
FUNDO = os.path.join(ARTE, "fundo", "pecas"); INFO_FUNDO = json.load(open(f"{FUNDO}/fundo.json", encoding="utf-8"))
RECIFE = abrir(f"{FUNDO}/fundo-recife.png")
RX, RY = 30, 12                       # ponto do recife que cai no canto da água: x=0 e a linha AGUA
def ceu_e_mar():
    T = tela(L, A)
    for y in range(HORIZONTE):
        for x in range(L): T[y][x] = degrau(y, x, ((100, 20), (184, 20)), CEU)
    for y in range(HORIZONTE, AGUA):
        for x in range(L): T[y][x] = degrau(y, x, ((272, 10),), MAR[:2])
    for x in range(L): T[HORIZONTE][x] = hx("#2873b5")
    for y in range(AGUA, A):
        for x in range(L): T[y][x] = RECIFE[min(RY + y - AGUA, len(RECIFE) - 1)][x + RX]
    return T

# ---- 2. nuvens: uma faixa no horizonte e quatro soltas no alto
def nuvem(T, x0, base, bolas, cor, volta=False):
    """Nuvem de base reta: cada bola é (dx, raio)."""
    for dx, r in bolas:
        for j in range(r):
            meia = int(math.sqrt(r * r - j * j) * 1.35 + .5) - (1 if j == 0 else 0)
            for x in range(x0 + dx - meia, x0 + dx + meia + 1): ponto(T, x % len(T[0]) if volta else x, base - j, cor)
FAIXA = 240                           # largura da faixa, que emenda nela mesma
def faixa():
    T = tela(FAIXA, 22)
    nuvem(T, 4, 21, ((-8, 6), (4, 11), (20, 16), (38, 11), (52, 7), (64, 4)), BRANCO, True)
    nuvem(T, 118, 21, ((-10, 4), (0, 8), (14, 13), (32, 19), (50, 14), (64, 17), (84, 10), (98, 6)), BRANCO, True)
    return T
SOLTAS = [("nuvem-1", (36, 7), 13, ((0, 4), (8, 6), (17, 4)), CEU[1]), ("nuvem-2", (46, 8), 9, ((0, 4), (9, 7), (19, 5), (27, 3)), CEU[1]),
          ("nuvem-3", (52, 8), 18, ((-9, 4), (0, 7), (11, 5), (20, 3)), CEU[2]), ("nuvem-4", (36, 6), 17, ((-9, 3), (0, 5), (9, 4)), CEU[2])]

# ---- 3. ilha ao longe, na frente das nuvens
def ilha():
    T = tela(44, 12)
    for x in range(40):
        h = max(0, round(8 * math.sin((x + 1) / 41 * math.pi) ** .8 + 2 * math.sin(x / 5)))
        for j in range(h): T[11 - j][x] = MAR[2] if x > 22 + j * 1.2 else CEU[0]
    return T

# ---- 4. brilhos do mar, 4 quadros: os traços deslizam 1 px por quadro e o ponto claro acende e apaga
ONDAS = [(256, 5, 0), (259, 5, 1), (263, 6, 0), (268, 7, 1), (274, 9, 0), (281, 10, 1), (289, 13, 0), (298, 15, 1), (308, 18, 0)]
def brilhos(f):
    T = tela(L, AGUA - HORIZONTE)
    for i, (y, comp, _) in enumerate(ONDAS):
        passo = comp * 4 + 5; y -= HORIZONTE; vai = (0, 1, 2, 1)[(f + i) % 4] if comp > 6 else (0, 0, 1, 1)[(f + i) % 4]
        for q, x0 in enumerate(range((i * 37) % passo - passo, L, passo)):
            x0 += (q * 13 + i * 5) % 7 + vai; c = comp - (q * 5 + i) % 4
            for x in range(x0, x0 + c): ponto(T, x, y, MAR[2])
            if comp > 8:
                for x in range(x0 + c - 2, x0 + c + comp // 2): ponto(T, x, y + 1, MAR[2])
            if (q + i) % 3 == 0 and (q + f) % 4 != 3:
                for x in range(x0 + 2, x0 + max(4, c - 3)): ponto(T, x, y, CLARO)
    return T

# ---- 5. espuma na linha da água, 4 quadros; a areia cobre a ponta esquerda
ESPUMA_X, ESPUMA_Y = 88, AGUA - 3
def espuma(f):
    T = tela(L - ESPUMA_X, 5); vai = (0, 2, 4, 2)[f]
    for i in range(L - ESPUMA_X):
        x = ESPUMA_X + i
        alto = any(a <= x - vai + b < a + c for a, c, b in ((92, 4, 0), (101, 5, 0), (113, 3, 2), (122, 6, 0), (135, 4, 1), (145, 3, 0), (155, 7, 2), (170, 4, 0), (178, 5, 0)))
        ponto(T, i, 2 - alto, BRANCO); ponto(T, i, 3 - alto, CLARO)
        if alto: ponto(T, i, 3, CLARO)
        if (x + vai * 2) % 19 < 5: ponto(T, i, 4, CLARO)
    return T

# ---- 6. areia e rocha, na frente da água
def topo(x):
    """Linha de cima da areia: platô, descida até a água e barranco no fundo. É a mesma da personagem aprovada."""
    if x < 74: return 313 + (1 if x < 12 else 0)
    if x < 96: return 313 + round((x - 74) / 22 * 6)
    return 319 + round((x - 96) * .8 + ((x - 96) / 60) ** 2 * 38)
ROCHA = sprite("rocha")
GRAOS = [(8, 320, 2), (21, 323, 1), (33, 326, 3), (39, 320, 1), (49, 329, 2), (58, 321, 2), (68, 325, 1), (77, 331, 3), (88, 326, 2), (97, 333, 1), (104, 340, 2), (14, 331, 1),
         (112, 350, 1), (121, 361, 2), (128, 374, 1), (26, 332, 1), (84, 336, 1), (136, 386, 2)]
def areia():
    T = tela(L, A - 310)
    for x in range(L):
        t = topo(x); fim = t + 27 - max(0, x - 70) * .12 + [0, 1, 2, 2, 1, 0, -1, -1][(x // 2) % 8] + [0, 0, 1, 1][(x // 5) % 4]
        for y in range(t, A):
            p = y - t
            if y < fim - 3: c = Y if p < 2 or (x < 74 and (p == 2 and (x // 4) % 3 != 1 or p == 3 and (x // 5) % 4 == 0)) else y_
            elif y < fim - 1: c = u if y >= fim - 2 or (x // 3) % 3 else y_
            elif y < fim + 1: c = d
            else: c = misturar([[ROCHA[y % 16][x % 16]]], MARINHO, 0 if y < 352 else .22)[0][0]         # a rocha escurece uma vez, numa junta dos blocos
            T[y - 310][x] = c
    for x, y, g in GRAOS:                                     # conchas moídas: traço curto, com sombra nos maiores
        for i in range(g + 1): ponto(T, x + i, y - 310, u)
        if g == 3: ponto(T, x + 1, y - 311, u); ponto(T, x + 2, y - 311, u)
    # Tufo de capim ao pé do coqueiro e uma estrela-do-mar perto da água.
    V, v, z = hx("#3da86a"), hx("#1f6e5a"), hx("#14353d")
    for j, l in enumerate((".z..z..z.", "zVzzVzzVz", "zVvzVvzVv", ".zVvVvVz.", ".zvVvVvz.")):
        for i, c in enumerate(l):
            if c != ".": ponto(T, 7 + i, j, {"z": z, "V": V, "v": v}[c])
    co, cl, cs = hx("#ee6a9a"), hx("#ffb3b8"), hx("#a03a78")
    for j, l in enumerate(("...c...", "..lcs..", "ccccccs", ".cclcs.", ".cs.cs.")):
        for i, c in enumerate(l):
            if c != ".": ponto(T, 77 + i, topo(80) - 310 + 1 + j, {"c": co, "l": cl, "s": cs}[c])
    for nome, x in (("alga", 125), ("coral", 141)):
        s = sprite(nome); por(T, s, x, topo(x + len(s[0]) // 2) - 310 + 2 - len(s))
    return T

# ---- 7. coqueiro, 3 desenhos: só a copa balança
def contornar(S, cor):
    base = [l[:] for l in S]
    for y in range(len(S)):
        for x in range(len(S[0])):
            if not base[y][x] and any(dentro(S, x + a, y + b) and base[y + b][x + a] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): S[y][x] = cor
def coqueiro(f):
    G, g, h, ma, mb = (hx(c) for c in ("#1f6e5a", "#3da86a", "#a6dc6a", "#8a4a30", "#b87f4c")); vento = f - 1
    S = tela(60, 76); cx, cy = 27, 20
    for y in range(cy, 74):                    # tronco curvo, em anéis
        v = (y - cy) / 54; x0 = round(cx - 1 - 9 * v * (1 - v) * 1.6 + v); larg = 4 if y < 60 else 5
        for x in range(x0, x0 + larg): S[y][x] = ma if (y - cy) % 6 == 5 or x == x0 + larg - 1 else mb
    contornar(S, k)
    folhas = tela(60, 76)
    for dx, sobe, cai, comp, par in ((-1, .55, .034, 22, (G, G)), (1, .55, .034, 22, (G, G)), (-1, 1.05, .062, 21, (h, g)), (1, 1.05, .062, 21, (g, G)),
                                     (-1, .05, .05, 15, (g, G)), (1, .05, .05, 15, (g, G)), (-.45, 1.5, .10, 14, (h, g)), (.5, 1.5, .10, 15, (h, g))):
        for passo in range(comp * 2):
            q = passo / 2; w = (q / comp) ** 2 * vento       # a ponta anda mais que a raiz
            x = round(cx + 1 + dx * q + w * 1.2); y = round(cy - sobe * q + cai * q * q + w * (1.6 if dx > 0 else -1.6))
            dente = 3 if q < comp * .75 else 2
            if int(cx + 1 + dx * q) % 3 == 0: dente += 2
            if q > comp - 2: dente = 1
            for j in range(dente): ponto(folhas, x, y + j, par[0] if j == 0 else par[1] if j < 3 else G)
    contornar(folhas, hx("#14353d")); por(S, folhas, 0, 0)
    for x, y in ((24, 23), (29, 24)):          # cocos
        for j, l in enumerate((".kk.", "kbak", "kaak", ".kk.")):
            for i, c in enumerate(l):
                if c != ".": S[y + j][x + i] = {"k": k, "a": ma, "b": mb}[c]
    return S
COPA_X, COPA_Y = -3, 241

# ---- grava as camadas
SIMBOLOS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
CONTORNOS = ("#1b1a33", "#1f1d3d", "#14353d")
def gravar(nome, img, titulo):
    cs = lista_cores(img); s = dict(zip(cs, SIMBOLOS)); hexa = lambda c: "#%02x%02x%02x" % c[:3]
    gravar_grade(f"{PECAS}/{nome}.txt", f"{titulo}, {len(img[0])}x{len(img)}", [(s[c], c + (" contorno" if c in CONTORNOS else " cor")) for c in cs],
                 ["".join(s[hexa(c)] if c else "." for c in l) for l in img])
    png(f"{PECAS}/{nome}.png", img); return img
CAMADA = {"ceu-e-mar": gravar("ceu-e-mar", ceu_e_mar(), "céu, mar e recife, opaco"), "ilha": gravar("ilha", ilha(), "ilha ao longe"),
          "areia": gravar("areia", areia(), "areia e rocha, luz de cima à esquerda")}
CAMADA["nuvens-do-horizonte"] = gravar("nuvens-do-horizonte", faixa(), "faixa de nuvens, emenda nela mesma")
for nome, (w, h), x, bolas, cor in SOLTAS:
    T = tela(w, h); nuvem(T, x, h - 1, bolas, cor); xs = [i for l in T for i, c in enumerate(l) if c]
    CAMADA[nome] = gravar(nome, [l[min(xs):max(xs) + 1] for l in T], "nuvem solta")
ANIMA = {"brilhos-do-mar": [brilhos(f) for f in range(4)], "espuma": [espuma(f) for f in range(4)], "coqueiro": [coqueiro(f) for f in range(3)]}
for nome, qs in ANIMA.items(): gravar(nome, folha(qs), f"{nome}, {len(qs)} quadros de {len(qs[0][0])}x{len(qs[0])}")
MONTAGEM = {  # posições no cenário de 180x400, canto de cima à esquerda, e de trás para a frente
    "cenario": [L, A], "camera_9x16": [0, 40, 180, 320], "camera_9x20": [2, 4, 176, 391], "linha_da_agua": AGUA,
    "camadas": [{"peca": "ceu-e-mar", "xy": [0, 0]},
                {"peca": "nuvem-1", "xy": [17, 59], "px_por_segundo": 1.5, "volta": 240}, {"peca": "nuvem-2", "xy": [140, 85], "px_por_segundo": 1.5, "volta": 240},
                {"peca": "nuvem-3", "xy": [2, 151], "px_por_segundo": 2, "volta": 240}, {"peca": "nuvem-4", "xy": [142, 171], "px_por_segundo": 2, "volta": 240},
                {"peca": "nuvens-do-horizonte", "xy": [0, HORIZONTE - 22], "px_por_segundo": 1, "repete": FAIXA},
                {"peca": "ilha", "xy": [90, HORIZONTE - 12]},
                {"peca": "brilhos-do-mar", "xy": [0, HORIZONTE], "fps": 2, "quadros": [0, 1, 2, 3], "largura": L},
                {"peca": "planta-recife", "do_fundo": True, "xy": [148, 354], "fps": 3, "quadros": [0, 1, 2, 3], "largura": 16},
                {"peca": "planta-recife", "do_fundo": True, "xy": [129, 338], "fps": 3, "quadros": [2, 3, 0, 1], "largura": 16},
                {"peca": "cardume-recife", "do_fundo": True, "xy": [138, 323], "fps": 5, "quadros": [0, 1, 2, 3], "largura": 38, "px_por_segundo": -6, "desde": 60, "volta": 120, "vira": True},
                {"peca": "raio-fino", "do_fundo": True, "xy": [124, AGUA], "corte": 80}, {"peca": "raio-largo", "do_fundo": True, "xy": [140, AGUA], "corte": 80},
                {"peca": "espuma", "xy": [ESPUMA_X, ESPUMA_Y], "fps": 3, "quadros": [0, 1, 2, 3], "largura": L - ESPUMA_X},
                {"peca": "areia", "xy": [0, 310]},
                {"peca": "coqueiro", "xy": [COPA_X, COPA_Y], "fps": 2, "quadros": [0, 1, 2, 1], "largura": 60}]}
json.dump(MONTAGEM, open(f"{PECAS}/praia.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)

# ---- monta a cena no tempo t, em segundos
IMG = {c["peca"]: abrir(f"{FUNDO if c.get('do_fundo') else PECAS}/{c['peca']}.png") for c in MONTAGEM["camadas"]}
TOP = os.path.join(ARTE, "protagonista", "animacoes"); ENTRA = json.load(open(f"{TOP}/entrada.json", encoding="utf-8")); TP = abrir(f"{TOP}/topete-praia-folha.png")
def cenario(t=0):
    T = tela(L, A)
    for c in MONTAGEM["camadas"]:
        img = IMG[c["peca"]]; x, y = c["xy"]; w = c.get("largura", len(img[0]))
        if "fps" in c: q = c["quadros"]; img = recorte(img, q[int(t * c["fps"]) % len(q)] * w, 0, w, len(img))
        if c.get("vira"): img = [l[::-1] for l in img]
        if "corte" in c: img = img[c["corte"]:]
        if "volta" in c: de = c.get("desde", -50); x = int((x + c["px_por_segundo"] * t - de) % c["volta"]) + de
        if "repete" in c:
            x = round(c["px_por_segundo"] * t) % c["repete"]; por(T, img, x - c["repete"], y)
        por(T, img, x, y)
    return T
def ela(T, i, xy): por(T, recorte(TP, i * 48, 0, 48, 40), *xy)
def cena(camera, t=0, entrada=None):
    T = cenario(t)
    if entrada is None: ela(T, ENTRA["pe"]["quadros"][int(t * 2) % 2], ENTRA["parado_xy"])
    else: ela(T, ENTRA["entrada"]["quadros"][entrada], ENTRA["caminho_xy"][entrada])
    return recorte(T, *camera)

# ---- pranchas
C16, C20 = MONTAGEM["camera_9x16"], MONTAGEM["camera_9x20"]
MENU = (("TITULO", 22, 32, 134, 30), ("JOGAR", 28, 76, 124, 32), ("SONS", 16, 120, 148, 72))      # em 9:16, medido na tela DIVE-39
def com_menu(T):
    T = [l[:] for l in T]; cor = hx("#1b1a33")
    for nome, x, y, w, h in MENU:
        for i in range(w): T[y][x + i] = T[y + h - 1][x + i] = cor
        for j in range(h): T[y + j][x] = T[y + j][x + w - 1] = cor
        texto(T, x + w // 2 - len(nome) * 4, y + h // 2 - 5, nome, cor, 2)
    return T
def sequencia():
    """De pé e os sete quadros da entrada, com a área perto da água."""
    R, E = (28, 250, 124, 92), 4; w, h = R[2] * E, R[3] * E; T = tela(2 * w + 36, 4 * (h + 36) + 12, PAINEL)
    for i in range(8):
        q = cena((0, 0, L, A), i * .1, None if i == 0 else i - 1); x, y = 12 + i % 2 * (w + 12), 12 + i // 2 * (h + 36)
        texto(T, x, y, "0 DE PE" if i == 0 else f"{i} {ENTRA['nomes'][i - 1].upper()}", hx("#ffb84d"), 4)
        for j, l in enumerate(amplia(recorte(q, *R), E)): T[y + 26 + j][x:x + w] = l
    return T
def camadas():
    """As peças soltas, com os quadros lado a lado."""
    itens = [(n, folha(q) if n != "brilhos-do-mar" else sum(([*l, tela(L, 2, PAINEL)[0], tela(L, 2, PAINEL)[0]] for l in q), [])) for n, q in ANIMA.items()]
    itens = [("areia", CAMADA["areia"]), itens[2], ("nuvens-do-horizonte", CAMADA["nuvens-do-horizonte"]), itens[1], itens[0]]
    E = 3; larg = 368 * E + 24; alt = sum(len(i) * E + 46 for _, i in itens) + 12; T = tela(larg, alt, PAINEL); y = 12
    for nome, img in itens:
        texto(T, 12, y, nome.upper().replace("-", " "), hx("#ffb84d"), 4); fundo = tela(len(img[0]), len(img), MAR[1]); por(fundo, img, 0, 0)
        for j, l in enumerate(amplia(fundo, E)): T[y + 26 + j][12:12 + len(l)] = l
        y += len(img) * E + 46
    return T

# ---- prévia
def dados(img):
    t = f"{AQUI}/.tmp.png"; png(t, img); b = open(t, "rb").read(); os.remove(t)
    return "data:image/png;base64," + base64.b64encode(b).decode()
def previa():
    pag = open(f"{AQUI}/previa-molde.html", encoding="utf-8").read()
    for marca, v in (("IMAGENS", {**{n: dados(i) for n, i in IMG.items()}, "topete": dados(TP)}), ("CENA", MONTAGEM), ("ENTRADA", ENTRA), ("MENU", MENU)):
        assert f"/*{marca}*/{{}}" in pag, marca; pag = pag.replace(f"/*{marca}*/{{}}", json.dumps(v))
    open(f"{AQUI}/previa.html", "w", encoding="utf-8", newline="\n").write(pag)

def conferir():
    ok = lambda nome, v, extra="": print("ok   " if v else "FALHA", nome, extra)
    for t in (0, 3.3, 47, 200): ok(f"sem fresta em t={t}", all(c for l in cenario(t) for c in l))
    quina = lambda i, xy: [(xy[0] + x, xy[1] + y) for y in range(40) for x in range(48) if TP[y][i * 48 + x]]
    for nome, i, xy in (("de pé 0", 0, ENTRA["parado_xy"]), ("de pé 1", 1, ENTRA["parado_xy"]), ("agacha", 2, ENTRA["caminho_xy"][0])):
        p = quina(i, xy); base = max(y for _, y in p); xs = [x for x, y in p if y == base]
        ok(f"pés na areia, {nome}", all(topo(x) in (base, base + 1) for x in xs), f"base y={base}, areia y={sorted({topo(x) for x in xs})}")
    for i in range(3, 7):
        base = max(y for _, y in quina(i + 2, ENTRA["caminho_xy"][i])); ok(f"respingo na linha da água, {ENTRA['nomes'][i]}", base == AGUA - 1, f"base y={base}, água y={AGUA}")
    p = quina(0, ENTRA["parado_xy"]); ok("personagem abaixo do menu em 9:16", min(y for _, y in p) - 40 > 192, f"topo em y={min(y for _, y in p) - 40}, menu até 192")
    ok("personagem longe da copa do coqueiro", not {(x + COPA_X, y + COPA_Y) for q in ANIMA["coqueiro"] for y, l in enumerate(q) for x, c in enumerate(l) if c} & set(p))

if __name__ == "__main__":
    png(f"{AQUI}/praia-cenario.png", cenario())              # cena parada de 180x400, lida também por protagonista/animacoes
    png(f"{AMOSTRA}/DIVE-44-praia-9x16.png", cena(C16), 6); png(f"{AMOSTRA}/DIVE-44-praia-9x20.png", cena(C20), 5)
    png(f"{AMOSTRA}/DIVE-44-area-do-menu-9x16.png", com_menu(cena(C16)), 6)
    png(f"{AMOSTRA}/DIVE-44-entrada.png", sequencia()); png(f"{AMOSTRA}/DIVE-44-camadas.png", camadas())
    if os.path.exists(f"{AQUI}/previa-molde.html"): previa()
    conferir()
