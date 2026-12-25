"""Tubarão A2 nadando (192x80) e o rosto dele no aviso (64x80), feito do mesmo desenho, com a boca abrindo pela mandíbula."""
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "comum"))
from cores import *
from direcao_a2 import DENTE, BOCA
W, H = 192, 80
C = ["#26365f", "#3d5684", "#5f80ab", "#8bb0cd", "#c2dfe6"]; P = ["#7f93b3", "#b4c6d6", "#e4eeec"]; N = C[:4]; GENGIVA = "#b4526a"
CANTO = (152, 43.6)                 # canto da boca: fica na altura do lábio, sem descer


def rode(pts, g, c=CANTO):
    a, b = math.cos(math.radians(g)), math.sin(math.radians(g))
    return [(c[0] + (p[0] - c[0]) * a - (p[1] - c[1]) * b, c[1] + (p[0] - c[0]) * b + (p[1] - c[1]) * a) + tuple(p[2:]) for p in pts]


def desenha(abre, onda=lambda x: 0, cauda=0, peito=0):
    """abre: 0 fechada, 1 toda aberta. onda: quanto cada coluna sobe ou desce. cauda, peito: giros em graus."""
    T = Tela(W, H); g = 27 * abre; s = -2.2 * abre                       # a mandíbula desce e o focinho sobe um pouco
    T.fina(forma((54, 32, 1), (48, 26), (46, 22, 1), (55, 24), (64, 29, 1)), N, luz=C[0], base=(62, 34)); T.fina(forma((57, 49, 1), (51, 55), (51, 60, 1), (60, 57), (68, 52, 1)), N, base=(66, 47))
    T.fina(forma(*rode([(126, 52, 1), (123, 61), (117, 69, 1), (131, 64), (141, 54, 1)], -peito, (133, 53))), C[:2], base=(135, 48))
    dorso = forma((87, 23, 1), (90, 14), (88, 3, 1), (100, 6), (112, 13), (124, 21, 1), (104, 28)); T.fina(dorso, N, luz=C[0], base=(110, 33)); T.linha([(91, 5), (101, 8), (111, 14), (119, 19)], C[4], dorso)
    # corpo com a mandíbula girada em volta do canto da boca
    cima = [(36, 39), (50, 33), (70, 26), (95, 20), (122, 16), (146, 16 + s * .3), (166, 21 + s * .7), (179, 28 + s), (185, 33 + s, 1), (180, 38 + s), (174, 41 + s, 1)]
    queixo = rode([(173, 44.5, 1), (172, 48), (165, 51.5)], g); garganta = rode([(152, 57)], g * .45)
    baixo = [(128, 61), (100, 59), (72, 53), (50, 46), (36, 43)]
    labio = [(CANTO[0], CANTO[1]), (163, 42.6 + s * .5), (174, 41.4 + s)]; mand = rode([(173, 44.5), (163, 45.2)], g) + [(CANTO[0], CANTO[1] + .6)]
    vao = cheio(curva(labio, False) + curva(mand, False)); corpo = forma(*cima, *queixo, *garganta, *baixo) | vao
    ventre = forma((30, 43), (56, 42), (80, 45), (104, 45), (128, 42), (146, 41), (160, 38 + s * .4), (172, 36 + s), (190, 35 + s), (186, 79), (100, 78), (30, 60))
    T.parte(corpo, C, 24, zonas=[(ventre, P, .72)], soma=lambda x, y: -.27 - max(0, min(.16, (x - 96) * .008)), luz=C[0], rim=P[0])
    T.pinta({q for q in corpo if 135 < q[0] < 156 and T.p[q] == C[0]}, C[1])        # mancha solta atrás da boca
    # boca: fundo escuro, língua embaixo, dentes pequenos e regulares em cima e embaixo
    T.pinta(vao, BOCA)
    if abre > .3:
        lingua = cheio(curva([(p[0] - 1, p[1] - 3.2 * abre) for p in mand], False) + [(CANTO[0] + 4, CANTO[1] + 2)] + curva(mand[::-1], False)) & vao; T.pinta(lingua, GENGIVA)
    topo, fundo = {}, {}
    for x, y in vao: topo[x] = min(topo.get(x, 99), y); fundo[x] = max(fundo.get(x, 0), y)
    for x in topo:
        if x < 156 or fundo[x] - topo[x] < 2: continue
        k = (x - 156) % 4; alto = (1, 3, 2, 0)[k] if fundo[x] - topo[x] > 7 else (1, 2, 1, 0)[k]
        for i in range(alto): T.por(x, topo[x] + i, DENTE)
        if fundo[x] - topo[x] > 8 and x > 159:
            for i in range((0, 1, 2, 1)[k]): T.por(x, fundo[x] - i, DENTE)
    T.linha([(p[0], p[1] - .5) for p in labio], C[0], corpo); T.linha([(147.5, 42.6), (150, 43.4), CANTO], C[0], corpo)
    T.linha([(p[0], p[1] + 1) for p in mand], C[1], corpo - vao)
    # olho escuro e redondo, com aro claro fino
    d = round(s * .5); e = elipse(160, 31 + d, 3.7, 3.7); T.pinta(alarga(e), C[3]); T.pinta(e, K)
    for x, y in ((158, 29), (159, 29), (158, 30)): T.ponto(x, y + d, "#ffffff")
    T.pinta({(161, 33 + d), (162, 33 + d), (162, 32 + d)}, C[1]); T.pinta({(176, 31 + round(s)), (177, 31 + round(s)), (177, 32 + round(s))}, C[0])
    for x in (113, 119, 125, 131, 137): T.linha([(x + 2, 32), (x, 39), (x + 2, 47)], C[0], corpo)
    q = rode([(104, 53, 1), (98, 62), (88, 73, 1), (102, 70), (116, 63), (124, 54, 1), (114, 51)], peito, (114, 53)); m = forma(*q)
    T.fina(m, N, [rode([(111, 56), (104, 64), (95, 70)], peito, (114, 53))], linha=C[0], base=(116, 49)); T.linha(rode([(103, 56), (98, 63), (92, 70)], peito, (114, 53)), C[3], m)
    # a onda desloca colunas inteiras, do meio do corpo para trás
    p, tr, br = T.p, T.traco, T.brilho; leva = lambda q: (q[0], q[1] + round(onda(q[0] + .5)))
    R = Tela(W, H); R.linhas = T.linhas
    y0 = onda(38); f = lambda pts: [(p[0], p[1] + y0) + tuple(p[2:]) for p in rode(pts, cauda, (42, 41))]
    R.fina(forma(*f([(40, 37), (31, 31), (22, 17), (11, 5, 1), (16, 20), (24, 37), (22, 49), (14, 64, 1), (25, 58), (33, 49), (42, 43)])), N, [f([(38, 38), (28, 30), (17, 12)]), f([(38, 43), (29, 49), (19, 60)])], luz=C[0], base=f([(42, 41)])[0])
    R.p.update({leva(k): c for k, c in p.items()}); R.traco = (R.traco - {leva(k) for k in p}) | {leva(k) for k in tr}; R.brilho = {leva(k) for k in br}
    return R


def nadando(i):
    fase = math.pi / 2 * i; fora = lambda x: max(0, (112 - x) / 74)
    return desenha(.5, lambda x: 3.4 * fora(x) ** 1.6 * math.sin(fase - 1.1 * fora(x)), 9 * math.sin(fase - 1.9), 3 * math.sin(fase))


AVISO = ((0, 24), (.3, 9), (.7, 1), (1, 0), (1, 1), (.75, 3))              # (boca, recuo dentro da parede)
def recorta(T, recuo):
    """A cabeça do mesmo tubarão, da borda esquerda (a face da parede) para a direita."""
    R = Tela(64, H); d = -124 - recuo; R.linhas = T.linhas
    R.p = {(x + d, y): c for (x, y), c in T.p.items() if 0 <= x + d < 64}; return R


def quadros():
    a = [nadando(i) for i in range(4)]; b = [desenha(o) for o, _ in AVISO]; acerta_cores(a + b)
    return a, [recorta(T, r) for T, (_, r) in zip(b, AVISO)]
