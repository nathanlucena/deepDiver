"""Enfeites do piso: coral (28x26) e alga de enfeite (2 quadros de 16x40)."""
from pedra import *
Z = "#14353d"                                                # contorno de planta, do guia
CORAL = ["#a03a78", "#cc528a", "#ee6a9a", "#ffb3b8"]
ALGA = ["#1f6e5a", "#3da86a", "#a6dc6a"]


def fio(T, pts, rampa, linha, cortes):
    """Ramo ou folha de 3 a 5 px: a luz cai do lado esquerdo e de cima, sem a limpeza do motor, que apagaria faixas de 1 px."""
    m, v, _, _ = tubo(pts); T.contorno(m, linha)
    n = {p: sum(v[p] > c for c in cortes) for p in m}
    for _ in range(2):                                       # faixa de luz contínua: tira o tom que só dura 1 px ao longo do ramo
        n.update({(x, y): n[x, y - 1] for x, y in n if n.get((x, y - 1)) == n.get((x, y + 1), -1) != n[x, y]})
    for p in m: T.por(*p, rampa[n[p]])


# ramos do coral, de trás para a frente: pontos (x, y, raio). A ponta engorda, como dedo de coral
RAMOS = [[(12, 21, 2), (7.5, 18.6, 1.8), (4, 16, 1.7), (3, 11.6, 2)], [(18, 18, 1.8), (22, 16, 1.7), (24.4, 13.4, 1.7), (25, 9.6, 2)],
         [(14, 19, 1.8), (14.4, 14, 1.7), (14, 9.6, 2)],
         [(14, 28, 4), (14, 23, 2.8), (17, 17.6, 2.2), (19, 12, 1.8), (19.4, 7, 1.8), (19, 4, 2.2)],
         [(13, 28, 3.6), (13, 23, 2.7), (10.4, 17.6, 2.1), (9, 11.6, 1.8), (9.4, 6.6, 1.8), (9, 3.4, 2.2)]]


def coral():
    T = Tela(28, 26)
    for r in RAMOS: fio(T, r, CORAL, KT, (.2, .5, .66))
    T.pinta({(12, 23), (13, 23), (14, 21), (10, 14), (19, 13), (8, 19)} & set(T.p), CORAL[1])
    T.linhas = {KT}
    return T


# fitas da alga: pé (x), altura, raio, atraso da onda, inclinação
FITAS = [(11.6, 15, 1.2, 1.2, .9), (4.2, 23, 1.2, 2.8, -.7), (8, 37, 1.9, 0, .2)]


def alga():
    """O pé fica parado e a ponta se move mais, com atraso: a onda sobe pela folha."""
    r = []
    for fase in (0, 1):
        T = Tela(16, 40)
        for pe, alto, raio, atraso, inclina in FITAS:
            pts = []
            for i in range(9):
                t = i / 8; solto = max(0, t * alto - 9) / (alto - 9)
                x = pe + inclina * t + 1.3 * min(1, t * 3) * math.sin(t * alto / 4.6 + atraso) + (2 * fase - 1) * 1.7 * solto ** 1.2 * math.cos(2.4 * t + atraso * .2)
                pts.append((x, 41 - t * alto, max(.6, raio * (1 - .7 * t ** 4))))
            fio(T, pts, ALGA, Z, (.3, .645))
        T.linhas = {Z}; r.append(T)
    return r
