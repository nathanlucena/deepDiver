"""Areia e barranco, na frente da água: a areia do piso da fase em cima da pedra do cenário (cenario/pedra.py).

A grade começa na linha AREIA_Y do cenário. X e Y contam em px da imagem, a partir do canto dela.
"""
from comum import *
from motor import domo
from pedra import KT, JUNTA, ROCHA, TelaLivre, pinta_pedras, solta
from parede import mistura as escurece                       # puxa um tom para o azul-marinho, como a rocha da base
from plantas import coral, alga

W, H = 2 * L, 2 * (A - AREIA_Y)
alto = [topo_da_imagem(X) - 2 * AREIA_Y for X in range(W)]     # onde a areia começa em cada coluna


def grossa(X):
    """Altura da areia na coluna: vai afinando no barranco. A beira de baixo ondula sem se repetir."""
    return 50 - max(0, X - 130) * .10 + 5 * ruido(X / 24, 1, 41) + 1.6 * ruido(X / 9, 2, 41)


fim = [round(alto[X] + grossa(X)) for X in range(W)]


def sementes():
    """Pedras desencontradas, grandes e pequenas, que crescem com a profundidade: (x, y, peso, tom)."""
    r, y, j = [], 26, 0
    while y < H + 28:
        larg = 14.5 + (y - 26) * .075; x = -larg * (.5 * (j % 2) + .5 * acaso(j, 1, 51)); i = 0
        while x < W + larg:
            r.append((x + larg * .5 * (acaso(i, j, 52) - .5), y + larg * .42 * (acaso(i, j, 53) - .5), 5.5 * acaso(i, j, 54) - 1.6, .12 * (acaso(i, j, 55) - .5)))
            x += larg * (.8 + .45 * acaso(i, j, 56)); i += 1
        y += larg * .68; j += 1
    return r


def escuro(y, x=0):
    """Quanto a pedra puxa para o azul-marinho: quatro degraus, e cada pedra passa para o seguinte numa altura um pouco diferente."""
    return .15 * min(3, max(0, round((y - 58) / 36 + .7 * (acaso(round(x), round(y), 57) - .5))))


def arredonda(m, r=3.2):
    """Tira as quinas da pedra: fica só o que um disco de raio r alcança por dentro. Pedra pequena usa um disco menor."""
    while r > 1:
        D = [(a, b) for a in range(-4, 5) for b in range(-4, 5) if a * a + b * b <= r * r]
        miolo = {(x, y) for x, y in m if all((x + a, y + b) in m for a, b in D)}
        if len(miolo) > 6: return {(x + a, y + b) for x, y in miolo for a, b in D}
        r -= .8
    return m


def rocha(T):
    """A pedra escurece aos poucos com a profundidade, pedra inteira de cada vez: não sobra risco horizontal."""
    S = sementes(); quanto = lambda s: escuro(s[1], s[0])
    g = {}
    for y in range(26, H + 6):                               # a semente mais perto leva o pixel, e a junta é da cor da pedra dela
        perto = [s for s in S if abs(s[1] - y) < 34]
        for x in range(W):
            if y < fim[x]: continue
            u, v = x + .5 + 1.6 * math.sin(y / 11 + x / 37), y + .5 + 1.4 * math.sin(x / 13 + y / 29); a = b = 9e9; k = None
            for s in perto:
                dx = u - s[0]
                if -40 < dx < 40:
                    d = math.hypot(dx, (v - s[1]) * 1.32) - s[2]
                    if d < a: a, b, k = d, a, s
                    elif d < b: b = d
            T.por(x, y, escurece(JUNTA, quanto(k)))
            if b - a > 1.2 and y > fim[x]: g.setdefault(k, set()).add((x, y))
    g = {s: arredonda(m) for s, m in g.items()}
    sombra = lambda x, y: -.34 * max(0, 1 - (y - fim[min(W - 1, max(0, x))]) / 7)          # a areia faz sombra no alto da pedra
    pinta_pedras(T, g, R=7, extra=sombra, rampas=lambda s: [escurece(c, quanto(s)) for c in ROCHA])


GRUDADAS = [(16, 24, 3), (70, 33, 2), (103, 21, 3), (133, 36, 2), (168, 30, 3), (41, 40, 2), (196, 35, 2), (226, 27, 2)]        # pedrinhas: x, fundura, raio


def areia(T):
    for X in range(W):
        a, b = alto[X], fim[X]; ladeira = X > 196; luz = 2 + (ruido(X / 9, 1, 61) > (.25 if ladeira else -.2)) - (ladeira and X > 236)
        for Y in range(a, min(b, H)):
            p, f = Y - a, b - Y; t = 2
            if p < luz: t = 4
            elif p < luz + 2 + (ruido(X / 7, 3, 61) > .1): t = 3
            elif f <= 2: t = 0
            elif f <= 7 + 3 * ruido(X / 19, 5, 61): t = 1
            T.por(X, Y, AREIA[t])
    # Grão fino: traços de 2 ou 3 px em manchas, mais claros no alto e mais escuros embaixo.
    for Y in range(0, H, 2):
        for X in range(Y // 2 % 3, W - 3, 3):
            p, f = Y - alto[X], fim[X] - Y
            if p < 6 or f < 9 or Y != Y // 2 * 2: continue
            m = ruido(X / 21, Y / 9, 71); g = acaso(X, Y, 72); fundo = p / (p + f)
            if g < .10 + .10 * m + .06 * fundo: t = 1
            elif g > .955 - .05 * m + .05 * fundo: t = 3
            else: continue
            for i in range(2 + (acaso(X, Y, 73) > .6)): T.por(X + i, Y, AREIA[t])
    for X, p, r in GRUDADAS:                                 # pedrinhas enterradas, da cor da areia, com sombra embaixo
        Y = alto[X] + p; m = elipse(X, Y, r + .6, r * .75)
        T.pinta({(x + 1, y + 1) for x, y in m} | m, AREIA[0]); T.pinta(m, AREIA[1]); T.pinta({q for q in m if q[1] < Y and q[0] < X + 1}, AREIA[3])


# ---------------------------------------------------------------- pedras que saem do barranco e o que está em volta
def afloramento(T, blocos):
    """Pedras do cenário que atravessam a areia e formam um degrau no barranco. O contorno escuro fica só do lado da água, e a
    areia faz um fio de sombra em volta delas."""
    for cx, cy, rx, ry, s in blocos:
        m = bloco(cx, cy, rx, ry, s, 2.7, .09)
        for x, y in borda(m):
            if y < alto[min(W - 1, max(0, x))]: T.por(x, y, KT)
            else: T.por(x, y, JUNTA)
        T.parte(m, [escurece(c, escuro(cy - 12)) for c in ROCHA], 5, contorno=False, cortes=(.14, .52, .86))


CONCHA = ["...ll...", ".lclcl..", "lclclclr", "lclclclr", "lclclcrr", ".clclcr.", "..clrr..", "..crrr.."]
ESTRELA = ["......l......", ".....lcc.....", ".....lcc.....", "....lcccs....", "lllllcmcccccc", ".lccmcccmccs.", "...lcccmccs..", "...lccccccs..", "..lccccsccs..", "..lccs..sccs.", ".lcs......ss."]


def carimbo(T, x, y, linhas, cores):
    for j, l in enumerate(linhas):
        for i, c in enumerate(l):
            if c != ".": T.por(x + i, y + j, cores[c])


def planta(T, q, x, y):
    for j, l in enumerate(q.grade()):
        for i, c in enumerate(l):
            if c: T.por(x + i, y + j, c)


def barranco():
    T = TelaLivre(W, H); rocha(T); areia(T); solta(T, (KT, JUNTA, AREIA[0], AREIA[3], AREIA[1]))
    carimbo(T, 154, alto[160] + 3, ESTRELA, {"l": "#ffb3b8", "c": "#ee6a9a", "m": "#cc528a", "s": "#a03a78"})
    carimbo(T, 112, alto[112] + 12, CONCHA, {"l": "#ffe1dc", "c": "#f3c6b4", "r": "#cf8f6a"})
    # A alga e o coral ficam nos lugares de antes, cada um num degrau de pedra.
    planta(T, alga()[0], 249, 53); afloramento(T, [(247, 114, 9, 7, 6), (231, 108, 10, 8, 4), (243, 102, 10, 7, 9), (257, 99, 12, 8, 3)])
    planta(T, coral(), 283, 124); afloramento(T, [(285, 167, 11, 8, 14), (268, 164, 10, 8, 5), (280, 156, 9, 7, 9), (297, 157, 13, 8, 12)])
    T = T.recorta(0, 0, W, H); return T
