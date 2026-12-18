"""Navio naufragado e baú do andar 4 (DIVE-46), com as pranchas e a prévia. Uso: python -X utf8 -B navio.py

Grava as peças em pecas/ e as pranchas em amostra/sprint-7. Só lê o fundo, a personagem e os tiles já aprovados.
"""
import base64, json, math, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI)
for p_ in ("protagonista", "icones"): sys.path.insert(0, os.path.join(ARTE, p_))
from tela import *
from gerar import texto, amplia, LETRA, TINTA, PAINEL
LETRA["Ç"], LETRA["Ú"], LETRA["%"] = "34432", LETRA["U"], "51245"
PECAS = os.path.join(AQUI, "pecas"); AMOSTRA = os.path.join(ARTE, "amostra", "sprint-7")
for p_ in (PECAS, AMOSTRA): os.makedirs(p_, exist_ok=True)
MARINHO, TINTA_DO_ANDAR = hx("#101e46"), .40                 # cenário do andar 4 escurece 40%; o baú, não

# ---------------------------------------------------------------- navio, 96x46
L, A, CONVES = 96, 46, 21                                    # CONVES: linha da amurada no meio do casco
PALETA = [("k", "#1b1a33 contorno"), ("d", "#34345c interior e sombra"), ("n", "#4b4f7d interior claro e vela sombra"), ("M", "#6e2130 madeira escura"),
          ("m", "#8a4a30 madeira"), ("u", "#b87f4c madeira luz"), ("G", "#1f6e5a alga sombra"), ("g", "#3da86a alga"),
          ("v", "#8fa3b8 vela"), ("w", "#e8f4f2 vela luz"),
          ("F", "#b98a2e ferragem"), ("y", "#e3b96c areia"), ("Y", "#f9e6a6 areia luz")]
S = [["."] * L for _ in range(A)]
def p(x, y, c):
    if 0 <= x < L and 0 <= y < A: S[y][x] = c
def linhas(x0, y0, txt):
    for j, l in enumerate(txt):
        for i, c in enumerate(l):
            if c != ".": p(x0 + i, y0 + j, c)
# Casco de lado, proa à esquerda, afundado na areia e quebrado na popa.
def borda(x): return CONVES - 6 + round(6 * (1 - ((x - 46) / 38) ** 2)) if x < 46 else CONVES      # amurada: sobe na proa
def proa(y): return 8 + round((max(0, y - CONVES + 6) / 30) ** 1.6 * 17)                            # roda de proa curva
QUEBRA = [76, 78, 77, 80, 79, 82, 80, 78, 81, 79, 76, 78, 75, 77, 79, 76, 78, 80, 77, 75, 78, 76, 79, 81, 78, 77, 79, 80, 78, 79, 80]
def fim(y): return QUEBRA[(y - CONVES + 6) % len(QUEBRA)] - (2 if y < CONVES + 3 else 0)
for y in range(A):
    for x in range(L):
        b = borda(x)
        if y < b or x < proa(y) or x > fim(y): continue
        t = y - b
        if t < 3: c = "uum"[t]                                    # amurada clara
        elif t == 3: c = "k"
        else:
            tabua = (t - 4) // 5; q = (t - 4) % 5
            if q == 4 or (x + tabua * 11) % 23 == 0: c = "M"      # junta e emenda das tábuas
            elif q == 0 and tabua < 3 and (x * 5 + tabua * 7) % 19 < 13 - tabua * 3: c = "u" if x <= 66 else "m"
            elif q == 3 and tabua >= 2 or tabua >= 4: c = "M"     # sombra na parte de baixo
            else: c = "m"
        p(x, y, c)
for y in range(CONVES, A, 5): p(proa(y) + 4, y, "F")              # pregos da proa
ROMBO = ["......kkkkk..kk.......", "...kkdddddkkddkk......", "..kdddddddddddnddkk...", ".kddnnddddddddnndddk..", ".kddnndddddddddnndddk.", "kdddnnddddddddddnndddk",
         "kdddnndddkddddddnnddk.", ".kddnnddkmkdddddnndddk", "..kddnnkummkddddnnddk.", ".kdddnnkmmMkdddnnddk..", "..kkddnkmMkddddnnkk...", "....kkkkMkkkddkkk.....", "......kkk...kkk......."]
linhas(40, CONVES + 6, ROMBO)                                     # rombo, com as cavernas aparecendo
for x0 in (22, 31): linhas(x0, CONVES + 5, [".kkk.", "kFFFk", "kFddk", "kFdnk", ".kkk."])
for x0, topo, alt in ((82, CONVES + 5, 20), (89, CONVES + 11, 14)):   # cavernas soltas, fincadas na areia
    for j in range(alt):
        x = x0 + round(3.4 * math.sin((j + 1) / alt * math.pi * .62)) - (1 if j < 2 else 0)
        for i in range(3): p(x + i, topo + j, "uum"[i] if j < alt * .6 else "mmM"[i])
for i in range(8): p(78 + i, CONVES + 14, "m"); p(78 + i, CONVES + 15, "M")
for i in range(10):                                               # gurupés, o mastro curto da proa
    x, y = 11 - i, CONVES - 5 - (i + 1) // 2
    p(x, y, "u"); p(x, y + 1, "m"); p(x, y + 2, "M")
# Mastro partido e mais curto que o antigo, inclinado em degraus iguais de 5 linhas.
for y in range(2, CONVES + 1):
    x = 45 + (CONVES - y) // 5
    for i, c in enumerate("uumM"): p(x + i, y, c)
for x, y, c in ((48, 1, "u"), (49, 1, "u"), (49, 0, "u"), (51, 1, "M")): p(x, y, c)
verga = lambda x: 7 - (x - 32) // 10                              # verga inclinada, com a vela rasgada
for x in range(33, 69):
    for j, c in enumerate("umM"): p(x, verga(x) - 1 + j, c)
RASGO = {35: 6, 36: 7, 37: 9, 38: 10, 39: 9, 40: 10, 41: 8, 42: 6, 43: 5, 44: 4, 54: 5, 55: 6, 56: 8, 57: 9, 58: 10, 59: 8, 60: 9, 61: 6, 62: 7, 63: 5, 64: 4, 65: 3}
for x, comp in RASGO.items():
    for j in range(comp):
        dobra = x in (39, 43, 57, 61)
        p(x, verga(x) + 2 + j, "n" if dobra or j >= comp - 2 else "w" if x in (36, 37, 40, 55) and j < comp - 3 else "v")
base = [l[:] for l in S]                                          # contorno por fora de tudo
for y in range(A):
    for x in range(L):
        if base[y][x] == "." and any(0 <= y + b < A and 0 <= x + a < L and base[y + b][x + a] not in ".k" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): S[y][x] = "k"
def cabo(x0, y0, x1, y1, barriga):
    ant = None
    for x in range(x0, x1 + 1):
        v = (x - x0) / (x1 - x0); y = round(y0 + (y1 - y0) * v + barriga * 4 * v * (1 - v))
        for yy in range(min(y, ant if ant is not None else y), max(y, ant if ant is not None else y) + 1):
            if S[yy][x] == ".": p(x, yy, "n")
        ant = y
cabo(3, 13, 47, 3, 4)
for x, comp in ((13, 5), (14, 8), (15, 6), (16, 3), (29, 3), (30, 6), (31, 4), (63, 4), (64, 7), (65, 9), (66, 6), (67, 3), (75, 4), (74, 6)):
    for j in range(comp): p(x, borda(x) + j, "g" if j < comp - 2 and x % 3 != 2 else "G")
for x0, y0 in ((20, CONVES + 18), (34, CONVES + 15), (66, CONVES + 19)): linhas(x0, y0, [".gg..", "gggG.", "gGGGG", ".GG.."])
for x in range(12, L):                                            # monte de areia que prende o navio ao chão
    h = 3 + 2.2 * math.sin(x / 9) + 1.3 * math.sin(x / 4.1 + 1); h = max(1, round(h * min(1, (x - 10) / 8, (L - x) / 6)))
    for j in range(h): p(x, A - 1 - j, "Y" if j == h - 1 else "y")
gravar_grade(f"{PECAS}/navio.txt", f"navio naufragado {L}x{A}, luz de cima à esquerda (gerado por navio.py)", PALETA, ["".join(l) for l in S])
NAVIO = cores(*ler(f"{PECAS}/navio.txt")); png(f"{PECAS}/navio.png", NAVIO)

# ---------------------------------------------------------------- surgir do escuro, 8 quadros
ESCURO = hx("#0c1d43")                                            # encosta escura do abismo
SURGE = [(4, 0), (8, 0), (12, 0), (16, 0), (16, 4), (16, 8), (16, 12), (16, 16)]      # dezesseis avos: (vulto, navio)
ESCURECIDO = misturar(NAVIO, MARINHO, TINTA_DO_ANDAR)
def surgir(vulto, cheio):
    return [[None if not c else ESCURECIDO[y][x] if BAYER[y % 4][x % 4] < cheio else ESCURO if BAYER[y % 4][x % 4] < vulto else None
             for x, c in enumerate(l)] for y, l in enumerate(NAVIO)]
SURGINDO = [surgir(*q) for q in SURGE]; png(f"{PECAS}/navio-surgindo-folha.png", folha(SURGINDO))

# ---------------------------------------------------------------- baú: o desenho fica em bau.txt, e o brilho, aqui
BAU = cores(*ler(f"{AQUI}/bau.txt")); BW, BH = 26, 23; BX, BY = 3, 6       # o baú dentro do quadro de 26x23
OURO, LUZ, BR = hx("#f5c945"), hx("#fff0a0"), hx("#ffffff")
MADEIRA = {hx("#8a4a30"), hx("#b87f4c")}
def estrela(Q, x, y, n):
    """Cintilação de quatro pontas: n é o tamanho do braço."""
    for i in range(1, n + 1):
        for a, b in ((i, 0), (-i, 0), (0, i), (0, -i)): Q[y + b][x + a] = LUZ if i == n or n == 1 else BR
    Q[y][x] = BR
def bau(faixa=None, pontas=()):
    Q = tela(BW, BH); por(Q, BAU, BX, BY)
    if faixa is not None:                                         # reflexo inclinado que corre pelas ferragens
        for j in range(17):
            for i in range(20):
                c = BAU[j][i]
                if c and i + j // 2 in (faixa, faixa + 1, faixa + 2) and c != hx("#1b1a33"):
                    Q[BY + j][BX + i] = hx("#d98a3a") if c in MADEIRA else BR if i + j // 2 == faixa + 1 else LUZ
    for x, y, n in pontas: estrela(Q, x, y, n)
    return Q
BRILHO = [bau(), bau(2), bau(9), bau(16), bau(23, ((21, 7, 1),)), bau(None, ((21, 7, 3), (5, 18, 1))), bau(None, ((21, 7, 2), (5, 18, 2))), bau(None, ((21, 7, 1), (5, 18, 1)))]
ORDEM = [0] * 6 + [1, 2, 3, 4, 5, 6, 7]
PAL_BAU = [("k", "#1b1a33 contorno"), ("m", "#8a4a30 madeira sombra"), ("u", "#b87f4c madeira"), ("o", "#d98a3a ouro sombra"), ("y", "#f5c945 ouro"), ("Y", "#fff0a0 ouro luz"), ("w", "#ffffff brilho")]
inv = {hx(v.split()[0]): s for s, v in PAL_BAU}; inv[None] = "."; FOLHA_BAU = folha(BRILHO)
gravar_grade(f"{PECAS}/bau-brilho-folha.txt", f"baú com brilho, {len(BRILHO)} quadros de {BW}x{BH}", PAL_BAU, ["".join(inv[c] for c in l) for l in FOLHA_BAU])
png(f"{PECAS}/bau-brilho-folha.png", FOLHA_BAU); png(f"{PECAS}/bau.png", BAU)

# ---------------------------------------------------------------- andar 4, em coordenadas da fase (176 px de largura)
NX, BAUX, CHAO = 8, 130, 56                                       # x do navio e do baú; o chão fica 56 px abaixo do teto do andar
DADOS = {"navio": {"tamanho": [L, A], "x_na_fase": NX, "base_no_chao": 0, "ordem": "atrás da personagem, na frente do fundo", "surgir": {"quadro": [L, A], "quadros": 8, "fps": 3, "repete": False, "ja_escurecido": True}},
         "bau": {"tamanho": [20, 17], "x_na_fase": BAUX, "brilho": {"quadro": [BW, BH], "canto_do_bau_no_quadro": [BX, BY], "fps": 10, "repete": True, "quadros": ORDEM}}}
json.dump(DADOS, open(f"{PECAS}/navio.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
FUNDO = os.path.join(ARTE, "fundo", "pecas"); F = json.load(open(f"{FUNDO}/fundo.json", encoding="utf-8")); ABISMO = abrir(f"{FUNDO}/fundo-abismo.png")
PF = {n: abrir(f"{FUNDO}/{n}.png") for n in ("planta-abismo", "fumaca", "cardume-abismo")}
PISO, PAREDE = abrir(f"{ARTE}/proporcao/tile-piso.png"), abrir(f"{ARTE}/proporcao/tile-parede.png")
BASE = abrir(os.path.join(os.path.dirname(ARTE), "Assets", "Sprites", "Cenario", "base-rocha.png"))      # só leitura
TOP = os.path.join(ARTE, "protagonista", "animacoes"); INFO = json.load(open(f"{TOP}/animacoes.json", encoding="utf-8"))["mergulhador"]
FT, FACA = abrir(f"{TOP}/topete-folha.png"), abrir(f"{TOP}/faca.png")
W, H, OX, OY = 180, 80, 2, 8                                      # quadro da amostra: 8 px do piso de cima, o andar, o piso e 8 px de rocha
espelho = lambda q: [l[::-1] for l in q]
def atras(t=0):
    T = tela(W, H, hx("#194581"))
    por(T, ABISMO, OX - 32, OY)
    for nome, k, x, y, atraso, vira in F["montagem"]["enfeites"]:
        if k == 4:
            w, h = F[nome]["quadro"]; q = recorte(PF[nome], ((int(t * F[nome]["fps"]) + atraso) % 4) * w, 0, w, h); por(T, espelho(q) if vira else q, OX - 32 + x, OY + y - h)
    w, h = F["cardume-abismo"]["quadro"]; por(T, espelho(recorte(PF["cardume-abismo"], int(t * 3) % 4 * w, 0, w, h)), OX - 32 + 128, OY + 8)
    return T
CORAL, ALGA = (112, "coral"), (158, "alga")
def frente(T, enfeites=(CORAL, ALGA)):
    for y in range(H):
        l = misturar([PAREDE[(y - OY) % 16]], MARINHO, .26 if y < OY else .40)[0]
        for i, c in enumerate(l):
            if c: T[y][i] = T[y][W - 1 - i] = c
    for y0, tom in ((0, .26), (OY + CHAO, .40)):
        for y in range(8):
            for x in range(OX + 5, W - OX - 5):
                if PISO[y][(x - OX) % 16]: T[y0 + y][x] = misturar([[PISO[y][(x - OX) % 16]]], MARINHO, tom)[0][0]
                elif y0: T[y0 + y][x] = misturar([[hx("#34345c")]], MARINHO, .40)[0][0]
    for y in range(OY + CHAO + 8, H):
        for x in range(W): T[y][x] = BASE[y - OY - CHAO - 8][(x - OX) % 16]
    for x, nome in enfeites: g = misturar(sprite(nome), MARINHO, .40); por(T, g, OX + x, OY + CHAO - len(g))
def topete(T, anim, i, x, alt, lado=1):
    """x: centro do colisor na fase; alt: altura do centro acima do chão."""
    a = INFO["animacoes"][anim]; Q = tela(72, 40); f = a["faca_px"][i]
    if f: por(Q, FACA, 36 + f[0] - 8, 20 - f[1] - 4)
    por(Q, recorte(FT, a["quadros"][i] * 48, 0, 48, 40), 12, 0); por(T, Q if lado > 0 else espelho(Q), OX + x - 36, OY + CHAO - alt - 20)
def por_bau(T, n=0, x=BAUX): por(T, BRILHO[n], OX + x - BX, OY + CHAO - 17 - BY)
def por_navio(T, q): por(T, q, OX + NX, OY + CHAO - A)
def andar(etapa=7, com_bau=True, brilho=0, ela=("nadando", 1, 78, 12, 1), t=0, enfeites=(CORAL, ALGA)):
    T = atras(t)
    if etapa is not None: por_navio(T, SURGINDO[etapa])
    frente(T, enfeites)
    if com_bau: por_bau(T, brilho)
    if ela: topete(T, *ela)
    return T

# ---------------------------------------------------------------- pranchas
def colar(T, img, x, y):
    for j, l in enumerate(img): T[y + j][x:x + len(l)] = l
def etapas():
    E = 3; w, h = W * E, H * E; T = tela(2 * w + 36, 5 * (h + 34) + 12, PAINEL)
    cenas = [("ANTES", None, 0)] + [(f"{i + 1}  VULTO {a * 100 // 16}%  NAVIO {b * 100 // 16}%", i, 0) for i, (a, b) in enumerate(SURGE)] + [("BAÚ COM BRILHO", 7, 5)]
    for i, (nome, e, b) in enumerate(cenas):
        x, y = 12 + i % 2 * (w + 12), 12 + i // 2 * (h + 34); texto(T, x, y, nome, hx("#ffb84d"), 4)
        colar(T, amplia(andar(e, i == 9, b, ("parado", 0, 24, 10, 1)), E), x, y + 24)
    return T
def prancha_do_bau():
    """O brilho quadro a quadro, e o baú em tamanho real sobre o fundo, o navio e o abismo."""
    E = 8; fundo = hx("#142f66"); T = tela(4 * (BW * E + 8) + 16, 2 * (BH * E + 34) + 330, PAINEL)
    for i, q in enumerate(BRILHO):
        c = tela(BW, BH, fundo); por(c, q, 0, 0); x, y = 12 + i % 4 * (BW * E + 8), 12 + i // 4 * (BH * E + 34)
        texto(T, x, y, f"QUADRO {i}", hx("#ffb84d"), 4); colar(T, amplia(c, E), x, y + 24)
    y = 2 * (BH * E + 34) + 16; texto(T, 12, y, "TAMANHO REAL  9 POR 16 SEM AMPLIAR", TINTA, 3)
    colar(T, andar(7, True, 0), 12, y + 24); colar(T, andar(7, True, 5), 210, y + 24); colar(T, andar(None, True, 0), 408, y + 24)
    texto(T, 12, y + 118, "AMPLIADO 2 VEZES", TINTA, 3); colar(T, amplia(andar(7, True, 0), 2), 12, y + 140); colar(T, amplia(andar(7, True, 5), 2), 408, y + 140)
    return T
def enfeites_do_piso():
    """Como está hoje e sem o coral, para comparar."""
    E = 5; T = tela(W * E + 24, 2 * (H * E + 40) + 12, PAINEL)
    for i, (nome, e) in enumerate((("A  CORAL E ALGA ONDE ESTAO HOJE", (CORAL, ALGA)), ("B  SEM O CORAL", (ALGA,)))):
        y = 12 + i * (H * E + 40); texto(T, 12, y, nome, hx("#ffb84d"), 5); colar(T, amplia(andar(enfeites=e), E), 12, y + 30)
    return T

# ---------------------------------------------------------------- contraste e medidas
LIN = [(v / 255 / 12.92) if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4 for v in range(256)]
lum = lambda c: .2126 * LIN[c[0]] + .7152 * LIN[c[1]] + .0722 * LIN[c[2]]
def lab(c):
    r, g, b = (LIN[v] for v in c[:3]); f = lambda t: t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116
    x, y, z = f((.4124 * r + .3576 * g + .1805 * b) / .9505), f(.2126 * r + .7152 * g + .0722 * b), f((.0193 * r + .1192 * g + .9505 * b) / 1.089)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)
de = lambda a, b: math.dist(lab(a), lab(b))
def medir(T, q, x0, y0):
    """Delta E médio do miolo, contraste de luz (WCAG) entre as médias e parte da borda com Delta E de 20 ou mais."""
    K = hx("#1b1a33"); px = {(x, y): c for y, l in enumerate(q) for x, c in enumerate(l) if c}; miolo = [(x, y, c) for (x, y), c in px.items() if c != K]
    f = lambda x, y: T[y0 + y][x0 + x]; a, b = sum(lum(c) for *_, c in miolo) / len(miolo), sum(lum(f(x, y)) for x, y, _ in miolo) / len(miolo)
    borda = [(x + i, y + j, c, px.get((x - i, y - j), c)) for (x, y), c in px.items() for i, j in ((1, 0), (-1, 0), (0, -1)) if (x + i, y + j) not in px]
    return sum(de(c, f(x, y)) for x, y, c in miolo) / len(miolo), (max(a, b) + .05) / (min(a, b) + .05), sum(max(de(c, f(x, y)), de(d, f(x, y))) >= 20 for x, y, c, d in borda) / len(borda)
def conferir():
    ok = lambda nome, v, extra="": print("ok   " if v else "FALHA", nome, extra)
    T = andar(com_bau=False, ela=None); ys = [y for y, l in enumerate(NAVIO) if any(l)]
    ok("navio cabe no andar", CHAO - A + min(ys) >= 8, f"{L}x{A}, folga de {CHAO - A + min(ys)} px até o piso de cima")
    fim_do_navio = NX + max(x for l in NAVIO for x, c in enumerate(l) if c); ok("caminho livre até o baú", BAUX - fim_do_navio - 1 >= 18, f"{BAUX - fim_do_navio - 1} px entre o navio e o baú; colisor de 18x20")
    ok("espaço depois do baú", 170 - (BAUX + 20) >= 18, f"{170 - BAUX - 20} px até a parede")
    ok("baú até 8 cores, navio até 16", len(lista_cores(FOLHA_BAU)) <= 8 and len(lista_cores(NAVIO)) <= 16, f"{len(lista_cores(FOLHA_BAU))} e {len(lista_cores(NAVIO))}")
    print("contraste: cor média (Delta E), luz (WCAG), borda separada do fundo")
    so_fundo = andar(None, False, ela=None)
    for nome, t, x in (("baú no lugar proposto", T, BAUX), ("baú só com o abismo", so_fundo, BAUX), ("baú na frente do casco", T, NX + 30), ("baú na frente da areia do navio", T, NX + 62)):
        print("  %-32s %3.0f   %.1f:1   %.0f%%" % (nome, *(lambda m: (m[0], m[1], m[2] * 100))(medir(t, BAU, OX + x, OY + CHAO - 17))))
    nado = recorte(FT, INFO["animacoes"]["nadando"]["quadros"][1] * 48, 0, 48, 40)
    for nome, t in (("Topete sem o navio", so_fundo), ("Topete na frente do navio", T)):
        ms = [medir(t, nado, OX + x - 24, OY + CHAO - alt - 20) for x in range(30, 100, 4) for alt in range(12, 44, 4)]; print("  %-32s %3.0f   %.1f:1   %.0f%%   (pior posição)" % (nome, min(m[0] for m in ms), min(m[1] for m in ms), 100 * min(m[2] for m in ms)))
    print("  %-32s %3.0f   %.1f:1   %.0f%%" % (("navio sobre o abismo",) + (lambda m: (m[0], m[1], m[2] * 100))(medir(so_fundo, ESCURECIDO, OX + NX, OY + CHAO - A))))

# ---------------------------------------------------------------- prévia
def dados(img):
    t = f"{AQUI}/.tmp.png"; png(t, img); b = open(t, "rb").read(); os.remove(t)
    return "data:image/png;base64," + base64.b64encode(b).decode()
def previa():
    fixo = tela(W, H, hx("#194581")); por(fixo, ABISMO, OX - 32, OY); m = tela(W, H); frente(m)
    imgs = {"fixo": fixo, "moldura": m, "navio": folha(SURGINDO), "bau": FOLHA_BAU, "topete": FT, "faca": FACA, **PF}
    pag = open(f"{AQUI}/previa-molde.html", encoding="utf-8").read()
    for marca, v in (("IMAGENS", {n: dados(i) for n, i in imgs.items()}), ("FUNDO", F), ("NAVIO", DADOS), ("TOPETE", INFO)):
        assert f"/*{marca}*/{{}}" in pag, marca; pag = pag.replace(f"/*{marca}*/{{}}", json.dumps(v))
    open(f"{AQUI}/previa.html", "w", encoding="utf-8", newline="\n").write(pag)

if __name__ == "__main__":
    png(f"{AMOSTRA}/DIVE-46-andar-4.png", andar(brilho=5), 6)
    png(f"{AMOSTRA}/DIVE-46-surgindo.png", etapas()); png(f"{AMOSTRA}/DIVE-46-bau.png", prancha_do_bau())
    png(f"{AMOSTRA}/DIVE-46-enfeites.png", enfeites_do_piso())
    if os.path.exists(f"{AQUI}/previa-molde.html"): previa()
    conferir()
