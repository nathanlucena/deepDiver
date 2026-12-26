"""Parede (3 quadros de 16x32) e rocha da base (32x160)."""
from pedra import *
W, H = 16, 32
# (x, y, peso, tom). As do miolo repetem dos dois lados; as da face fecham a pedra na água.
MIOLO = [(4.5, 5, 2.4, .03), (13, 3, 0, -.05), (12.2, 11.5, 1.5, .0), (3.6, 14.5, .2, .04), (6, 22.5, 2.2, .02), (14.4, 21, .5, -.04), (13, 29.5, .9, .03)]


def meio():
    s = copias(MIOLO, W, H); T = TelaLivre(W, H); area = (-W, -H, 2 * W, 2 * H)
    for y in range(area[1], area[3]):
        for x in range(area[0], area[2]): T.p[x, y] = JUNTA
    pinta_pedras(T, pedras(s, area, W, H, achata=1.25, forca=.35)); solta(T); return T


# Face da parede da esquerda (água à direita) e da direita (água à esquerda, contada a partir da água)
FACE_DIR = [(9.5, 6.5, 3, .04), (11.5, 15.5, .2, -.02), (9.8, 24.5, 2.2, .02), (12.4, 31.6, -.2, .05)]
FACE_ESQ = [(4.6, 4, .2, .04), (6, 12.5, 2.6, .0), (3.6, 21.5, .2, .05), (6, 28.5, 2, -.02)]


def face(lado):
    """lado 1: água à direita. lado -1: água à esquerda. A face sai 1 px de contorno em volta do volume das pedras."""
    # do miolo ficam as pedras que passam pela emenda; o resto é da face
    if lado > 0: s = copias(MIOLO, W, H, xs=(-1,)) + copias([q for q in MIOLO if q[0] < 5], W, H, xs=(0,))
    else: s = copias(MIOLO, W, H, xs=(1,)) + copias([q for q in MIOLO if q[0] > 12.5], W, H, xs=(0,))
    s = sorted(set(s + copias(FACE_DIR if lado > 0 else FACE_ESQ, W, H, xs=(0,))))
    area = (-W, -H, W, 2 * H) if lado > 0 else (0, -H, 2 * W, 2 * H)
    g = pedras(s, area, W, H, achata=1.25, forca=.35); T = TelaLivre(W, H)
    limite = lambda x: x <= 14 if lado > 0 else x >= 1
    # arredonda os cantos de cada pedra junto da água
    for q in g:
        m = {p for p in g[q] if limite(p[0])}
        if not m: g[q] = m; continue
        alto, baixo = min(p[1] for p in m), max(p[1] for p in m)
        ponta = max(p[0] for p in m) if lado > 0 else min(p[0] for p in m)
        if ponta == (14 if lado > 0 else 1):
            col = [p[1] for p in m if p[0] == ponta]; a, b = min(col), max(col)
            m -= {(ponta, a), (ponta, b), (ponta, b - 1)}
            m -= {(ponta - lado, y) for y in (min(p[1] for p in m if p[0] == ponta - lado), max(p[1] for p in m if p[0] == ponta - lado))}
        g[q] = m
    cheia = set().union(*g.values())
    for y in range(area[1], area[3]):
        for x in range(area[0], area[2]):
            perto = any((x + a, y + b) in cheia for a, b in V4)
            if (x, y) in cheia or perto or (x < 14 if lado > 0 else x > 1): T.p[x, y] = JUNTA
    m = set(T.p)                                             # 1 px de contorno só onde a rocha encosta na água
    for x, y in m:
        if (x + lado, y) not in m or (x, y + 1) not in m and y < area[3] - 1 or (x, y - 1) not in m and y > area[1]: T.p[x, y] = KT
    pinta_pedras(T, g); solta(T); return T


def parede():
    return [meio().recorta(0, 0, W, H), face(-1).recorta(0, 0, W, H), face(1).recorta(0, 0, W, H)]


# ---- base: 32x160, repete só na horizontal; as pedras crescem e escurecem com a profundidade
BW, BH, MARINHO = 32, 160, "#101e46"
BASE = [(4, 3, 1, .04), (17, 2, .2, -.04), (26, 6, 1.6, .02), (13, 11, 1.8, .03), (1, 14, .4, -.03), (24, 17, .3, .04), (7, 23, 1.8, .02),
        (18, 23, .8, -.03), (30, 26, 1.2, .03), (12, 34, .3, -.02), (22, 34, 2, .03), (2, 36, 1.2, .0), (31, 44, .2, -.04), (12, 45, 2.2, .03),
        (24, 47, .8, .0), (4, 54, .8, -.02), (16, 57, .4, .03), (28, 57, 2, .02), (8, 65, 1.9, .03), (20, 67, 1, -.03), (31, 69, .3, .02),
        (3, 76, .7, .0), (14, 78, 1.8, .03), (27, 79, 1.5, -.02), (6, 87, 1.2, .03), (18, 89, .3, -.03), (28, 90, 1.4, .02), (11, 98, 2, .02),
        (0, 99, .2, -.03), (23, 101, 1.6, .03), (4, 108, 1.3, .0), (15, 110, .5, -.02), (29, 111, 1.2, .02), (9, 119, 1.8, .03), (21, 121, 1.7, .0),
        (0, 121, .4, -.02), (14, 130, .4, .02), (28, 131, 1.9, .02), (5, 132, 1.3, -.02), (19, 140, 1.8, .02), (9, 143, .5, .0), (31, 143, 1, .02),
        (3, 153, 1.7, .02), (14, 154, .9, -.02), (25, 153, 1.5, .02), (9, 165, 1, 0), (20, 166, 1, 0), (30, 165, 1, 0)]


def mistura(c, quanto): return "#" + "".join(f"{round(a + (b - a) * quanto):02x}" for a, b in zip(rgb(c), rgb(MARINHO)))


def base():
    """A faixa escura é da pedra inteira, não da linha: não sobra risco horizontal. Três tons por faixa e uma junta só."""
    s = copias(BASE, BW, BH, ys=(0,)); T = TelaLivre(BW, BH); area = (-BW, -4, 2 * BW, BH + 4)
    junta = mistura(KT, .55)
    for y in range(area[1], area[3]):
        for x in range(area[0], area[2]): T.p[x, y] = junta
    faixa = lambda q: min(4, int(max(0, q[1]) // 16))
    tons = [[mistura(c, min(.8, .45 + f * .1)) for c in (ROCHA[0], ROCHA[1], ROCHA[3])] for f in range(5)]
    pinta_pedras(T, pedras(s, area, BW, BH), R=5, cortes=(.22, .74), rampas=lambda q: tons[faixa(q)])
    return solta(T, (junta,)).recorta(0, 0, BW, BH)
