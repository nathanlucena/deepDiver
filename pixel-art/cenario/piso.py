"""Piso dos andares: areia em cima de rocha, 3 quadros de 32x16 (meio, ponta esquerda e ponta direita)."""
from pedra import *
W, H, PONTA = 32, 16, 10
AREIA = ["#b87f4c", "#cf9c5a", "#e3b96c", "#f0d28a", "#f9e6a6"]        # sombra, meia sombra, base, meia luz e luz
PEDRAS = [(2.5, 12, 0, .05), (13.5, 11.5, .6, .0), (24.2, 12.5, .4, -.03)]
FUNDO = [15, 16, 16, 16, 15, 15, 14, 13, 14, 15, 15, 16, 16, 16, 16, 16, 15, 15, 14, 14, 15, 15, 15, 16, 16, 16, 15, 15, 15, 14, 14, 15]   # onde a rocha acaba
VARRE = [9, 9, 9, 8, 8, 8, 9, 9, 9, 10, 10, 10, 10, 9, 9, 9, 8, 8, 8, 9, 9, 10, 10, 10, 9, 9, 9, 9, 8, 8, 8, 9]                        # onde a areia acaba
LUZ_ATE = [2, 2, 3, 3, 3, 3, 2, 2, 1, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3, 3, 2, 2, 2, 1, 1, 1, 1, 1, 2, 2, 2, 2]
SOMBRA = [7, 7, 7, 7, 6, 6, 6, 7, 7, 8, 8, 8, 7, 7, 7, 6, 6, 6, 7, 7, 8, 8, 8, 8, 7, 7, 6, 6, 6, 6, 7, 7]
GRAO = [(5, 4, 1), (6, 4, 1), (12, 5, 1), (13, 5, 1), (19, 5, 3), (20, 5, 3), (26, 3, 1), (27, 3, 1), (30, 5, 3), (31, 5, 3), (9, 3, 3), (10, 3, 3), (1, 5, 1), (2, 5, 1), (16, 7, 3), (17, 7, 3)]
# conchinha só na ponta direita, uma por andar: no meio ela viraria padrão. No meio, uma pedrinha da cor da areia.
CONCHA = (12, 3, [".cc.", "cccr", ".rr."], {"c": "#ffe1dc", "r": "#f0b48a"})
PEDRINHA = (22, 4, [".lb.", "bbbs", ".ss."], {"l": AREIA[4], "b": AREIA[3], "s": AREIA[0]})


def desenha(corta=None, enfeite=PEDRINHA):
    """corta: função que diz quais colunas existem. Nas pontas a borda ganha contorno."""
    T = TelaLivre(W, H); s = copias(PEDRAS, W, H, ys=(0,)); X = range(-W, 2 * W)
    existe = corta or (lambda x: True)
    corpo = {(x, y) for x in X for y in range(VARRE[x % W], FUNDO[x % W]) if existe(x)}
    for p in corpo: T.p[p] = JUNTA if (p[0], p[1] + 1) in corpo and (p[0] - 1, p[1]) in corpo and (p[0] + 1, p[1]) in corpo else KT
    miolo = lambda x, y: (x, y) in corpo and (x, y + 1) in corpo and (x - 1, y) in corpo and (x + 1, y) in corpo
    pinta_pedras(T, pedras(s, (-W, 6, 2 * W, H), W, H, achata=.45, forca=.8, dentro=miolo), R=4, extra=lambda x, y: -.2)          # debaixo da areia, na sombra dela
    for x in X:
        if not existe(x): continue
        i = x % W
        for y in range(VARRE[i]):
            t = 4 if y < LUZ_ATE[i] else 3 if y < LUZ_ATE[i] + 1 else 1 if y >= SOMBRA[i] else 2
            if y == VARRE[i] - 1: t = 0
            T.p[x, y] = AREIA[t]
    for x, y, t in GRAO:
        for d in (-W, 0, W):
            if existe(x + d): T.p[x + d, y] = AREIA[t]
    x0, y0, linhas, cor = enfeite
    for j, l in enumerate(linhas):
        for i, c in enumerate(l):
            if c != "." and existe(x0 + i): T.p[x0 + i, y0 + j] = cor[c]
    for x in X:                                              # a ponta fecha com contorno, menos na linha onde se pisa
        if existe(x) and not (existe(x - 1) and existe(x + 1)):
            for y in range(1, VARRE[x % W]): T.p[x, y] = KT
    T.linhas = {KT}
    return solta(T, (KT, JUNTA, AREIA[0], AREIA[4], "#f0b48a", "#ffe1dc"))


def piso():
    return [desenha().recorta(0, 0, W, H), desenha(lambda x: x >= PONTA).recorta(0, 0, W, H), desenha(lambda x: x < W - PONTA, CONCHA).recorta(0, 0, W, H)]
