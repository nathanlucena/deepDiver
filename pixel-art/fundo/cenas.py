"""Os quatro cenários fixos do fundo (DIVE-56), em grades de símbolos. Cada um tem 240 px de largura.

A área da fase (176 px) fica no centro, de x=32 a x=207, e a parede cobre 6 px de cada lado dela:
o que aparece na tela vai de x=38 a x=201. O resto existe para nenhuma tela mostrar fresta.
Sem sorteio: toda variação vem de seno ou de lista, para o script dar sempre o mesmo resultado.
"""
import math
L = 240
ALTURA = (88, 64, 64, 64)                  # água livre mais os 8 px atrás do piso
FAIXAS = ((18, 52), (13, 38), (13, 38), (13, 38))
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

CORES = [{  # andar 1, recife
    "a": "#63bde0 água alta", "b": "#3f9fd0 água média", "c": "#3590c6 água baixa",
    "f": "#58b2da recife mais longe", "F": "#4aa6d3 recife longe e rocha luz",
    "r": "#2f86bb rocha", "R": "#2a7aae rocha sombra",
    "p": "#7f90c4 coral rosa", "P": "#667fb8 coral rosa sombra", "q": "#9ba5d0 coral rosa luz",
    "t": "#3ba0b4 coral verde", "T": "#328ba8 coral verde sombra", "u": "#62b6c0 coral verde luz",
    "v": "#5c8bd0 coral azul", "V": "#4a7abf coral azul sombra", "x": "#7ba6dc coral azul luz",
}, {        # andar 2, ruínas
    "a": "#2f80c2 água alta", "b": "#2873b5 água média", "c": "#2266a6 água baixa",
    "f": "#357fbd templo longe", "F": "#2a6fae templo longe sombra", "h": "#2369a9 morro longe",
    "s": "#4583b4 pedra", "S": "#336fa3 pedra sombra", "D": "#1f5890 pedra escura", "l": "#5f9bc2 pedra luz",
    "g": "#2f8596 limo", "G": "#25718a limo sombra",
}, {        # andar 3, caverna
    "a": "#205599 água alta", "b": "#1c4d8f água média", "c": "#194581 água baixa",
    "i": "#2660a2 claridade", "I": "#2d6cad claridade forte", "n": "#1f5699 pedra longe",
    "r": "#19417a rocha", "R": "#15386c rocha sombra", "K": "#122f5e rocha escura", "l": "#22508e rocha luz",
}, {        # andar 4, abismo
    "a": "#173875 água alta", "b": "#142f66 água média", "c": "#102654 água baixa",
    "n": "#122b5f encosta longe", "r": "#0e2350 encosta", "R": "#0c1d43 encosta escura", "l": "#1b3b75 encosta luz",
    "o": "#2a4a82 osso", "O": "#1e3a6e osso sombra", "w": "#36588c osso luz",
    "e": "#2b7d8c luz viva", "E": "#1c4f70 luz viva fraca",
}]

# ---------------------------------------------------------------- apoio
def ponto(g, x, y, s):
    if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = s
def agua(k):
    g = []
    for y in range(ALTURA[k]):
        l = []
        for x in range(L):
            s = "a"
            for t0, para in zip(FAIXAS[k], "bc"):
                if y >= t0 + 8 or (y >= t0 and (y - t0 + .5) / 8 * 16 > BAYER[y % 4][x % 4]): s = para
            l.append(s)
        g.append(l)
    return g
def perfil(pontos, onda=0, passo=7):
    """Altura do terreno em cada x, em patamares, a partir de pontos (x, y)."""
    r = []
    for x in range(L):
        for (x0, y0), (x1, y1) in zip(pontos, pontos[1:]):
            if x0 <= x <= x1:
                u = (x - x0) / (x1 - x0); u = u * u * (3 - 2 * u); y = y0 + (y1 - y0) * u; break
        r.append(round(y + onda * math.sin(x / passo) + onda * .6 * math.sin(x / passo * 2.3 + 1)))
    return r
def encher(g, topo, s):
    for x in range(L):
        for y in range(max(0, topo[x]), len(g)): g[y][x] = s
def pedras(g, dentro, base, sombra, luz, passo=15, alto=10, escuro=None):
    """Blocos de rocha irregulares: luz em cima à esquerda de cada bloco e sombra embaixo à direita."""
    H = len(g); centros = []
    for j in range(-1, H // alto + 2):
        for i in range(-1, L // passo + 2):
            n = i * 7 + j * 13
            centros.append((i * passo + (j % 2) * passo / 2 + 4 * math.sin(n * 1.7), j * alto + 3 * math.sin(n * 2.9 + 1)))
    def qual(x, y): return min(range(len(centros)), key=lambda c: ((centros[c][0] - x) / 1.4) ** 2 + (centros[c][1] - y) ** 2)
    D = {(x, y): qual(x, y) for y in range(H) for x in range(L) if dentro(x, y)}
    outro = lambda x, y, c: D.get((x, y), c) != c
    for (x, y), c in D.items():
        s = escuro if escuro and c % 5 == 0 else base
        # A junta some em alguns trechos: rocha, e não uma malha de linhas.
        falha = math.sin(x * .31 + c * 2.1) > .45 or c % 4 == 1
        if outro(x, y + 1, c) or outro(x + 1, y, c): s = s if falha else sombra
        elif (outro(x, y + 2, c) or outro(x + 2, y + 1, c)) and math.sin(x * .23 + c) > .1 and not falha: s = sombra
        elif outro(x, y - 1, c) and not outro(x - 1, y, c) and math.sin(x * .27 + c * 1.3) > .2: s = luz
        g[y][x] = s
def carimbo(g, x, y, desenho, troca=None, vira=False):
    linhas = desenho.split()
    for j, l in enumerate(linhas):
        for i, s in enumerate(l[::-1] if vira else l):
            if s != ".": ponto(g, x + i, y + j, (troca or {}).get(s, s))
def linha(g, x0, y0, x1, y1, s, esp=1):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
        for e in range(esp): ponto(g, x + e, y, s)

# ---------------------------------------------------------------- andar 1, recife
def leque(g, cx, base, r, m, s, l):
    """Gorgônia: leque de ramos finos que se dividem a partir do pé."""
    P = {}
    def ramo(x, y, ang, comp, n):
        for i in range(round(comp * 2) + 1):
            P.setdefault((round(x + math.sin(ang) * i / 2), round(y - math.cos(ang) * i / 2)), n)
        if n == 0: return
        x += math.sin(ang) * comp; y -= math.cos(ang) * comp
        abre = .42 if n > 2 else .3
        for d in (-abre, abre): ramo(x, y, ang + d, comp * (.94 if n > 2 else .9), n - 1)
    for a in (-.75, 0, .75): ramo(cx, base, a, r / 4.2, 4 if r > 12 else 3 if r > 7 else 2)
    for (x, y), n in P.items():
        ponto(g, x, y, s if n > 2 or x - cx > r * .45 else l if n == 0 and x <= cx + r * .1 else m)
    for y in range(3):
        for i in (0, 1): ponto(g, cx + i, base + y - 1, s)
def tubos(g, x, base, lista, m, s, l):
    """Esponjas em tubo: (deslocamento, largura, altura), com a boca escura no alto."""
    for dx, w, h in lista:
        for y in range(h):
            for i in range(w):
                if y == 0 and i in (0, w - 1): continue
                c = l if i == 0 or (i == 1 and w > 5 and y < h * .6) else s if i >= w - 2 else m
                if y == 0: c = l
                if y in (1, 2) and 0 < i < w - 1: c = s
                if y == 1 and i in (1, w - 2): c = l
                ponto(g, x + dx + i, base - h + y, c)
def cerebro(g, cx, base, rx, ry, m, s, l):
    """Coral-cérebro: cúpula com sulcos curvos."""
    for dy in range(-ry, 1):
        for dx in range(-rx, rx + 1):
            d = (dx / (rx + .4)) ** 2 + (dy / (ry + .4)) ** 2
            if d > 1: continue
            lado = dx / rx + dy / ry * 1.2 + .35
            c = l if lado < -.75 else s if lado > .35 else m
            if math.sin(dx * .95 + 1.6 * math.sin(dy * .8)) > .72 and d < .82: c = s if c != l else m
            ponto(g, cx + dx, base + dy, c)
CHIFRE = """
...l.........l....
...lm........lm...
.l.lm...l....lm.l.
.lmlm..lm.l..lm.lm
.lmlm..lm.lm.lmlm.
..mmm..lmmm..lmms.
...lms.lms..lmms..
...lmmslms.lmms...
....lmmmmslmms....
.....lmmmmmms.....
......lmmmms......
......lmmms.......
......lmmms.......
.......mms........
"""
CHIFRINHO = """
..l.....l..
..lm..l.lm.
l.lm..lmlm.
lmlms.lmms.
.mmmslmms..
..lmmmms...
...lmms....
...lmms....
....ms.....
"""
MESA = """
...llllllllllllll....
.lllmmmmmmmmmmmmmss..
lmmmmmmmmmmmmmmmmsss.
..smsmmsmmsmmsmsss...
.....sssmmmsss.......
........mms..........
........mms..........
.......mmmss.........
"""
def recife():
    g = agua(0)
    encher(g, perfil([(0, 40), (40, 46), (70, 58), (104, 61), (130, 54), (152, 46), (176, 50), (205, 60), (239, 52)], 1.5, 5), "f")
    # Silhuetas de coral no horizonte, na cor do próprio recife distante.
    for x, y, r in ((126, 55, 8), (146, 48, 7), (160, 48, 9), (112, 61, 6), (188, 56, 6)): leque(g, x, y + 2, r, "f", "f", "f")
    for x, y in ((138, 45), (174, 44), (94, 55)): carimbo(g, x - 5, y, CHIFRINHO, dict.fromkeys("lms", "f"))
    encher(g, perfil([(0, 52), (38, 56), (78, 64), (118, 70), (150, 66), (178, 60), (205, 64), (239, 60)], 1.2, 6), "F")
    for x, y, r in ((104, 69, 8), (150, 67, 9)): leque(g, x, y + 2, r, "F", "F", "F")
    carimbo(g, 118, 62, CHIFRINHO, dict.fromkeys("lms", "F")); tubos(g, 134, 71, [(0, 4, 11), (5, 4, 7)], "F", "F", "F")
    t = perfil([(0, 38), (34, 40), (54, 46), (74, 58), (94, 72), (126, 77), (150, 74), (166, 63), (186, 53), (210, 49), (239, 44)], 1.3, 8)
    pedras(g, lambda x, y: y >= t[x], "r", "R", "F", 17, 11, escuro="R")
    for x in range(L): ponto(g, x, t[x], "F")
    rosa, azul, verde = {"l": "q", "m": "p", "s": "P"}, {"l": "x", "m": "v", "s": "V"}, {"l": "u", "m": "t", "s": "T"}
    ROSA, AZUL, VERDE = "pPq", "vVx", "tTu"
    # Monte da esquerda, de trás para a frente.
    tubos(g, 39, 46, [(0, 5, 15), (5, 5, 10)], *VERDE)
    leque(g, 59, 50, 24, *ROSA)
    tubos(g, 70, 62, [(8, 5, 13), (0, 6, 22), (5, 5, 16)], *AZUL)
    cerebro(g, 47, 55, 9, 8, *AZUL)
    carimbo(g, 55, 56, CHIFRE, verde, vira=True)
    cerebro(g, 92, 73, 9, 8, *VERDE)
    carimbo(g, 102, 68, CHIFRINHO, rosa); tubos(g, 39, 74, [(0, 4, 9), (4, 4, 12), (8, 4, 7)], *ROSA)
    carimbo(g, 66, 69, MESA, azul)
    # Monte da direita.
    tubos(g, 190, 55, [(6, 5, 13), (0, 6, 23)], *VERDE)
    carimbo(g, 171, 45, CHIFRE, rosa)
    leque(g, 163, 68, 13, *AZUL)
    carimbo(g, 180, 62, MESA, azul); cerebro(g, 194, 73, 10, 9, *ROSA)
    cerebro(g, 152, 77, 8, 7, *VERDE)
    tubos(g, 173, 80, [(0, 4, 10), (4, 4, 7)], *VERDE)
    leque(g, 132, 79, 10, *ROSA)
    return g

# ---------------------------------------------------------------- andar 2, ruínas
def coluna(g, x, topo, base, w=12, capitel=True, quebra=False, pe=True):
    for y in range(topo, base):
        for i in range(w):
            if quebra and y < topo + (0, 1, 1, 3, 4, 3, 5, 6, 6, 4, 3, 3, 4)[i % 13]: continue
            canelura = i % 3 == 2
            c = "l" if i < 2 else "S" if i >= w - 3 or canelura else "s"
            if i == w - 1: c = "D"
            ponto(g, x + i, y, c)
    if not quebra:
        for i in range(-1, w + 1): ponto(g, x + i, topo, "S")
    if capitel:
        for j, (a, s) in enumerate(((3, "l"), (3, "s"), (2, "s"), (1, "S"))):
            for i in range(-a, w + a): ponto(g, x + i, topo - 4 + j, "S" if i >= w + a - 3 and s != "S" else s)
    if pe:
        for j, (a, s) in enumerate(((1, "s"), (2, "l"), (3, "s"))):
            for i in range(-a, w + a): ponto(g, x + i, base - 3 + j, "S" if i >= w + a - 4 else s)
def arco(g, cx, base, r, esp, pilar):
    """Arco de pedra: dois pilares de blocos e a volta em cunhas."""
    cy = base - pilar
    for y in range(cy - r - esp, base):
        for dx in range(-r - esp, r + esp + 1):
            dy = y - cy; x = cx + dx
            if dy <= 0:
                d = math.hypot(dx, dy)
                if not r + .4 < d <= r + esp + .4: continue
                ang = math.atan2(dx, -dy); cunha = (ang + math.pi / 2) / math.pi * 9
                c = "D" if d < r + 1.4 and dx > 0 else "S" if cunha % 1 < .13 else "l" if d > r + esp - 1 and ang < .5 else "S" if ang > .75 else "s"
            else:
                if not r < abs(dx) <= r + esp: continue
                i = abs(dx) - r - 1; i = esp - 1 - i if dx < 0 else i
                c = "S" if dy % 8 == 0 else "l" if i == 0 or (dy % 8 == 1 and i < esp - 2) else "D" if i == esp - 1 else "S" if i == esp - 2 else "s"
            ponto(g, x, y, c)
def templo(g, x, base, n, alto):
    """Templo ao longe, numa cor só e a sombra dela."""
    w = n * 7 - 3
    for j in range(2):
        for i in range(-3 - j, w + 3 + j): ponto(g, x + i, base - 2 + j, "f")
    for c in range(n):
        for y in range(alto):
            for i in range(4): ponto(g, x + c * 7 + i, base - 3 - y, "F" if i == 3 else "f")
    y0 = base - 3 - alto
    for j in range(3):
        for i in range(-2, w + 2): ponto(g, x + i, y0 - j, "F" if j == 1 and i % 7 == 4 else "f")
    m = w // 2
    for j in range(m // 2 + 1):
        for i in range(-2 + j * 2, w + 2 - j * 2):
            borda = i - (-2 + j * 2) < 3 or (w + 2 - j * 2) - i <= 3 or j == 0
            ponto(g, x + i, y0 - 3 - j, "f" if borda else "F")
ANFORA = """
..lllsS..
...lsS...
.llssSSS.
l.llssS.S
l.lssSS.S
.llsssSS.
.llsssSSD
.llsssSSD
..lsssSD.
..lssSSD.
...lsSD..
...lsS...
"""
CAIDA = """
....SllllllllllllllllllSllllllllllll....
..sssSssssssssssssssssssSssssssssssll...
.sSsssSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSs...
.ssSssSlssssssssssssssssSlssssssssssss..
sssssssSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS..
sSsSsSsSssssssssssssssssSsssssssssss....
sssssssSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS...
.ssSssSSssssssssssssssssSsssssssssssSS..
.sSsssSDDDDDDDDDDDDDDDDDDDDDDDDDDDDD....
..sssSDSSSSSSSSSSSSSSSSSDSSSSSSSSSSSS...
....DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD.....
"""
def ruinas():
    g = agua(1)
    encher(g, perfil([(0, 46), (40, 48), (84, 46), (112, 38), (140, 38), (172, 47), (239, 44)], .8, 6), "h")
    templo(g, 108, 40, 5, 13)
    chao = perfil([(0, 50), (60, 52), (100, 55), (150, 55), (190, 52), (239, 50)], .9, 5)
    pedras(g, lambda x, y: y >= chao[x], "D", "D", "D", 14, 6)
    for x in range(L): ponto(g, x, chao[x], "S")
    arco(g, 178, 56, 13, 8, 22)
    coluna(g, 46, 7, 56, 13)
    coluna(g, 73, 25, 56, 11, capitel=False, quebra=True)
    coluna(g, 206, 7, 56, 12); coluna(g, 18, 14, 56, 12)
    for x in range(L):                                        # viga sobre a coluna da esquerda, quebrada na ponta
        for y in range(3):
            if x < 68 - y * 2 - (x % 3 == 0): ponto(g, x, y, "lsS"[y])
    carimbo(g, 112, 45, CAIDA); carimbo(g, 93, 44, ANFORA)
    # Limo nas quinas.
    for x, y, n in ((46, 10, 7), (50, 10, 4), (73, 29, 4), (80, 31, 7), (160, 26, 8), (166, 17, 5), (191, 20, 6), (195, 37, 7)):
        for j in range(n): ponto(g, x + (j % 4 == 3), y + j, "g"); ponto(g, x + 1 + (j % 4 == 3), y + j, "G") if j < n - 2 else 0
    return g

# ---------------------------------------------------------------- andar 3, caverna
def pico(g, x, y, w, h, sinal, m, s, l):
    """Estalactite (sinal 1, a partir do teto) ou estalagmite (sinal -1, a partir do chão)."""
    for j in range(h):
        meia = w / 2 * (1 - j / h) ** 1.25; a, b = round(x - meia), round(x + meia)
        anel = j % 7 == 5 and b - a > 3
        for i in range(a, b + 1):
            c = l if i <= a + (1 if b - a > 5 else 0) and b > a else s if i >= b - (b - a) // 3 else m
            ponto(g, i, y + sinal * j, s if anel and c == m else c)
def caverna():
    g = agua(2); H = 64
    # Bocas da caverna: por elas entra a claridade. (centro x, centro y, meia largura, meia altura)
    bocas = ((137, 31, 43, 25), (66, 34, 17, 14))
    def dist(x, y):
        r = 9
        for cx, cy, rx, ry in bocas:
            a = math.atan2(y - cy, x - cx); folga = 1 + .08 * math.sin(a * 3 + cx) + .04 * math.sin(a * 7 + 1)
            r = min(r, math.hypot((x - cx) / rx, (y - cy) / ry) / folga)
        return r
    aberto = lambda x, y: dist(x, y) < 1
    for y in range(H):
        for x in range(L):
            d = dist(x, y)
            if d < 1:
                n = (1 - d) * 3.1 + .35 - (BAYER[y % 4][x % 4] + .5) / 16 * .7
                g[y][x] = "b" if n < .35 else "a" if n < .95 else "i" if n < 1.9 else "I"
    # Pedras ao longe, dentro da claridade.
    for x, w, h in ((112, 9, 20), (124, 7, 12), (152, 11, 25), (163, 8, 14), (70, 7, 11)): pico(g, x, 55, w, h, -1, "n", "n", "n")
    for x, w, h in ((128, 7, 14), (146, 6, 10), (120, 5, 9), (60, 5, 8)): pico(g, x, 4 if x > 90 else 18, w, h + 4, 1, "n", "n", "n")
    for y in range(H):                                        # as pedras de longe não passam da boca
        for x in range(L):
            if not aberto(x, y): g[y][x] = "r"
    pedras(g, lambda x, y: not aberto(x, y), "r", "R", "l", 19, 12, escuro="R")
    for y in range(H):                                        # quina da boca: luz embaixo e à direita, sombra em cima
        for x in range(L):
            if aberto(x, y): continue
            if aberto(x, y - 1) or aberto(x - 1, y): g[y][x] = "l"
            elif aberto(x, y + 1) or aberto(x + 1, y): g[y][x] = "K"
    for x, w, h in ((44, 10, 24), (54, 6, 12), (86, 12, 31), (96, 7, 15), (105, 5, 9), (168, 8, 17), (177, 12, 30), (188, 7, 14), (199, 10, 22), (22, 9, 20), (216, 8, 18)):
        pico(g, x, 0, w, h, 1, "r", "K", "l")
    for x, w, h in ((83, 13, 21), (94, 8, 12), (178, 14, 18), (189, 9, 11), (118, 7, 7), (200, 8, 14), (30, 10, 14), (224, 12, 18)):
        pico(g, x, 56, w, h, -1, "r", "K", "l")
    for y in range(56, H): g[y] = ["R"] * L
    return g

# ---------------------------------------------------------------- andar 4, abismo
def osso(g, pts, esp, m, s, l):
    """Osso curvo: lista de pontos, com luz de um lado e sombra do outro."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1); n = int(math.ceil(n))
        for i in range(n + 1):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            for e in range(esp): ponto(g, x + e, y, l if e == 0 else s if e == esp - 1 and esp > 2 else m)
def baleia(g, x0, chao):
    """Esqueleto de baleia virado para a esquerda, pousado no fundo."""
    espinha = lambda u: (x0 + 34 + u * 92, chao - 27 - 6 * math.sin(min(1, u * 1.5) * math.pi * .62) + 24 * max(0, u - .35) ** 1.5)
    costela = lambda u: 25 * math.sin(math.pi * (.2 + .72 * u)) ** .8
    for lado in (1, 0):                                       # primeiro as costelas de trás
        for i in range(9):
            u = .03 + i * .068; x, y = espinha(u); h = min(costela(u * 1.5), chao - y - 1 - lado * 2)
            pts = [(x + lado * 4 + 7 * math.sin(v / 8 * math.pi * .9) + v * .25, y + 2 + h * v / 8) for v in range(9)]
            if lado: osso(g, pts, 2, "O", "O", "O")
            else: osso(g, pts, 2, "o", "o", "w" if i % 9 < 6 else "o")
    for i in range(17):                                       # vértebras, menores para a cauda
        u = i / 16; x, y = espinha(u); t = 4 if u < .55 else 3 if u < .85 else 2; x, y = round(x), round(y)
        for j in range(t):
            for k in range(t): ponto(g, x + k, y + j, "w" if j == 0 else "O" if j == t - 1 else "o")
        for j in range(t): ponto(g, x + 1 + j // 2, y - 1 - j, "o")
    # Crânio: focinho comprido e arqueado, órbita funda, mandíbula solta embaixo.
    for i in range(37):
        u = i / 36; topo = chao - 8 - 21 * math.sin(u * math.pi * .5) ** .8; grosso = 2 + 11 * u ** 1.8
        for j in range(round(grosso)):
            ponto(g, x0 + i, round(topo) + j, "w" if j == 0 else "O" if j > grosso - 3 and grosso > 4 else "o")
    for i in range(34):
        u = i / 33; y = chao - 4 - 9 * u ** 2.2
        for j in range(2 + (u > .5)): ponto(g, x0 + 1 + i, round(y) + j, "o" if j == 0 else "O")
    for j, l in enumerate(("RRR.", "RRRR", "RRRR", ".RR.")):
        for i, s in enumerate(l):
            if s != ".": ponto(g, x0 + 28 + i, chao - 25 + j, s)
def chamine(g, x, base, w, h):
    """Fumarola: torre torta que afina, com a boca acesa."""
    for j in range(h):
        u = j / h; meia = w / 2 * (1 - .55 * u) + .8 * math.sin(j * .9); c = x + 1.5 * math.sin(j * .28)
        a, b = round(c - meia), round(c + meia)
        for i in range(a, b + 1): ponto(g, i, base - 1 - j, "l" if i <= a + (j % 5 < 3) or (j % 6 == 4 and i < c) else "R" if i >= b - 1 else "r")
def abismo():
    g = agua(3)
    encher(g, perfil([(0, 2), (36, 6), (58, 24), (84, 44), (124, 50), (150, 42), (170, 24), (196, 10), (239, 2)], 2, 6), "n")
    e = perfil([(0, 8), (36, 18), (50, 34), (70, 48), (110, 53), (160, 51), (186, 44), (204, 26), (239, 12)], 1.6, 5)
    pedras(g, lambda x, y: y >= e[x], "r", "R", "r", 16, 11)
    for x in range(L): ponto(g, x, e[x], "l")
    chamine(g, 186, 56, 13, 33); chamine(g, 198, 56, 10, 21); chamine(g, 174, 56, 8, 14); chamine(g, 45, 56, 10, 20)
    baleia(g, 54, 56)
    for x, y in ((41, 25), (44, 31), (62, 41), (194, 30), (201, 27), (165, 46), (204, 38)): ponto(g, x, y, "e"); ponto(g, x + 1, y, "E"); ponto(g, x, y + 1, "E")
    for y in range(56, 64): g[y] = ["r"] * L
    return g

CENAS = (("fundo-recife", recife), ("fundo-ruinas", ruinas), ("fundo-caverna", caverna), ("fundo-abismo", abismo))
