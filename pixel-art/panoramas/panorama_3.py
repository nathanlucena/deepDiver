"""Panorama 3, andares 9 a 12: a cidade perdida. Uma estátua de pé atravessa os quatro andares, com a cidade na encosta atrás."""
from base import *
from flora import *
from pedraria import coluna, anfora, MARMORE
from cidade import *
from estatua import estatua, tubo_de_pedra, Vulto
from vivos import *

ALTURAS = (128,) * 4
TONS = ["#3b4a9b", "#344291", "#2d3b87", "#28367e", "#223275", "#1b306d", "#142f66"]
MAR = Mar(512, TONS, [(0, 6), (22, 6), (60, 4.7), (128, 3.4), (210, 2.7), (320, 3.0), (420, 4.2), (484, 6), (511, 6)],
          [clarao(150, 92, 170, 88, 2.4), clarao(150, 226, 150, 84, 1.6, .1), clarao(150, 330, 150, 70, 1.1, .1), clarao(120, 424, 110, 50, 1.3, .1), clarao(318, 250, 118, 236, -1.0, .55),
           feixe(70, 30, 30, 330, 1.4, inclina=.5), feixe(132, 28, 40, 440, 1.8, inclina=.5), feixe(236, 30, 22, 300, 1.3, inclina=.5)])
ROCHA_FUNDA = [("#0c1448", .46), ("#161f62", .32), ("#2c3a84", .22), ("#a8b8e8", .14)]
CLARO = [("#1f2a6e", 1), ("#2f3d8c", 1), ("#4757a8", 1), ("#5c6cba", 1)]
FUNDO = [("#1a2362", 1)] * 4
HERA = [("#122c5e", .44), ("#2a5f8c", .40), ("#6fb0bc", .38), ("#c0e8dc", .40)]


def longe(T):
    """A cidade ao longe, em silhueta: torres e cúpulas dos dois lados da estátua, encosta abaixo."""
    L = [("#1a2566", 1), ("#202c70", 1), ("#26337a", 1), ("#2a3880", 1)]
    def fundo(Q):
        for cx, base, w, h, t in ((90, 150, 16, 84, "cone"), (126, 150, 14, 104, "cone"), (182, 150, 16, 96, "cupula"), (206, 150, 12, 70, "cone"), (352, 160, 14, 96, "cone"), (376, 160, 18, 118, "cupula"), (400, 160, 14, 84, "cone"), (424, 160, 18, 100, "cupula")): torre(Q, cx, base, w, h, 1, cx, t, (), L)
        Q.pinta({p for p in irregular([(-20, 128), (90, 124), (220, 138), (340, 134), (420, 120), (500, 118), (500, 236), (420, 230), (330, 250), (250, 236), (160, 250), (-20, 236)], 3, 9, 4)}, hx("#1d2969"))
    def serra(Q): Q.pinta({p for p in irregular([(-20, 330), (60, 344), (112, 362), (206, 364), (260, 384), (330, 372), (400, 352), (500, 330), (500, 500), (-20, 500)], 3, 10, 6)}, hx("#1f2b70"))
    def tolo(Q):                                             # o templo redondo do andar 11, no alto de uma praça em degraus
        for y, r, k in ((360, 74, 1), (354, 60, 2), (348, 48, 3)): parede(Q, 158 - r, 158 + r, y - 1, y + 7, 1, k, .6, CLARO, False)
        parede(Q, 124, 192, 318, 348, 1, 5, .5, FUNDO, False)
        for i in range(7): x = 120 + i * 12.8; w = 6 - abs(i - 3) * .6; parede(Q, x - w / 2, x + w / 2, 318, 348, 1, i, .55, CLARO, False)
        parede(Q, 114, 202, 311, 319, 1, 9, .55, CLARO); cupula(Q, 158, 311, 36, 20, 1, 2, 11, CLARO)
    camada(T, .55, fundo); camada(T, .5, serra); camada(T, .42, tolo)


def terraco(s=3):
    """A pedra que segura o palácio e, mais embaixo, a que segura o aqueduto."""
    alto = irregular([(-20, 128), (60, 132), (120, 136), (176, 133), (206, 140), (212, 150), (190, 158), (160, 164), (128, 172), (104, 188), (92, 214), (84, 250), (60, 262), (-20, 262)], 3, 9, s)
    meio = irregular([(-20, 246), (70, 250), (110, 262), (150, 258), (196, 262), (210, 270), (186, 280), (150, 284), (112, 290), (90, 306), (78, 340), (60, 370), (-20, 380)], 3, 9, s + 4)
    chao = irregular([(-20, 440), (50, 452), (96, 462), (150, 468), (214, 464), (260, 470), (330, 468), (388, 458), (440, 444), (500, 430), (500, 560), (-20, 560)], 4, 10, s + 9)
    return alto, meio, chao


def panorama():
    T = Quadro(LARG, 512, MAR); MAR.pinta(T)
    longe(T)
    alto, meio, chao = terraco()
    # Andar 9: o palácio da cúpula e as torres.
    torre(T, 186, 140, 16, 58, .72, 4, "cupula", (0,))
    torre(T, 98, 138, 22, 74, .84, 2, "cone", (0,))
    parede(T, 112, 180, 104, 140, .84, 6); parede(T, 122, 170, 92, 104, .84, 7, beiral=True); cupula(T, 146, 92, 27, 32, .86, 3)
    janelas(T, (122, 134, 146, 158, 170), 134, 7, 20, .9, (1, 2)); janelas(T, (130, 138, 146, 154, 162), 102, 4, 7, .9, (3,))
    paredao(T, alto, 26, 30, 5, ROCHA_FUNDA, volume=14)
    # Andar 10: o aqueduto que chega à estátua e se quebra antes dela.
    aqueduto(T, (52, 98, 144, 190), 174, 268, 13, .85, 5, 24)
    paredao(T, meio, 28, 30, 8, ROCHA_FUNDA, volume=13)
    musgo(T, {p for p in alto if p[1] < 160}, HERA, .8, 4, 5); musgo(T, {p for p in meio if p[1] < 284}, HERA, .75, 9, 4)
    franja(T, [(176, 162, 22, 3), (184, 160, 32, 4), (192, 158, 18, 3), (136, 172, 16, 3), (144, 170, 26, 3)], HERA, .8)
    # Andar 12: o portal, o chão de pedra e a base da estátua.
    portal(T, 136, 476, 62, 88, 18, .9, 4, .30)
    paredao(T, chao, 34, 26, 11, ROCHA_FUNDA, volume=16)
    parede(T, 238, 396, 462, 474, .9, 3, .7); parede(T, 228, 406, 474, 492, .86, 4, .7)
    estatua(T, 312, 52)
    # O recife que tomou a estátua e as ruínas.
    leque(T, 366, 146, 30, LILAS, .75, 3, inclina=.35); chifre(T, 352, 146, 18, AZUL, .72, 5); cerebro(T, 372, 156, 12, 9, HERA, .8, 2)
    cerebro(T, 262, 148, 8, 6, LILAS, .9, 4); chifre(T, 334, 40, 13, AZUL, .8, 9)
    franja(T, [(236, 316, 26, 3), (243, 324, 34, 4), (250, 322, 18, 3), (212, 78, 16, 3), (234, 78, 20, 3), (366, 276, 20, 3), (374, 280, 30, 4)], HERA, .95)
    for q in ((234, 474, 20, 11, 41), (394, 470, 22, 13, 43), (96, 470, 24, 13, 47), (180, 474, 18, 9, 51)): pedra(T, *q, material=ROCHA_FUNDA, luz=("#c8d8f8", .16))
    tubos(T, 98, 462, [(12, 9, 24, 2), (0, 12, 38, -2), (9, 9, 17, 1)], LILAS, .85); tubos(T, 196, 474, [(8, 8, 20, 2), (0, 10, 30, -1)], AZUL, .7); cerebro(T, 176, 474, 13, 10, HERA, .8, 5)
    leque(T, 392, 464, 36, LILAS, .85, 12, inclina=-.1); tubos(T, 372, 470, [(0, 8, 22, -1), (9, 7, 14, 1)], AZUL, .85)
    desfaz(T, True, True); enxuga(T)
    return T


PEIXE = [("#1c2c7c", .42), ("#8fa8e4", .34), ("#dfe8fa", .48)]
BICHO = [("#1a2a70", .36), ("#6f86cc", .36), ("#a9bfe8", .42), ("#e4ecfa", .48)]
LUME = [("#5f7fd8", .36), ("#9fd8ec", .46), ("#ecfff8", .56)]


def pecas():
    """(nome, quadros por segundo, ordem, quadros, enfeites (x, y, atraso, espelhado), nados (x, y, velocidade, onda)), em px do panorama."""
    def acesas(T, i):
        for x in (5, 17): porta(T, x, 21, 16.5, 3.5, .72, (.6, .7, .8)[i], (.26, .36, .46)[i])
    return [
        ("vivo-janelas", 2, VAIVEM, quadros(MAR, 129, 113, 22, 21, acesas, 3), [(129, 113, 0, 0)], []),
        ("cardume-torres", 4, GIRO, bando(MAR, 150, 60, 72, 38, [(56, 14, 0, 1), (38, 8, 1, 1), (36, 24, 2, 1), (16, 14, 3, 1), (14, 30, 1, .8), (28, 32, 2, .8)], PEIXE, rabudo=True), [], [(150, 44, 5, 2), (100, 290, 4, 1)]),
        ("vivo-plancton", 3, GIRO, ciscos(MAR, 210, 100, 56, 84, 12, 3, LUME), [(196, 30, 0, 0), (346, 34, 2, 1), (196, 180, 1, 0), (190, 296, 2, 0), (150, 390, 0, 1)], []),
        ("bicho-lua", 3, GIRO, nada(MAR, 100, 190, 58, 66, peixe_lua, BICHO), [], [(98, 186, 3, 2)]),
        ("vivo-cortina", 3, GIRO, pendentes(MAR, 110, 190, 34, 42, [(4, 18, 3), (11, 36, 4), (19, 27, 4), (28, 16, 3)], HERA, .95), [(104, 190, 0, 0), (150, 190, 2, 1), (112, 286, 1, 0), (354, 272, 3, 1)], []),
        ("vivo-coroa", 3, GIRO, coroa(MAR, 248, 440, 36, 24, 18, AZUL, .9, 7), [(236, 442, 0, 0), (148, 446, 2, 1), (342, 128, 1, 0)], []),
        ("vivo-borbulhas", 4, GIRO, bolhinhas(MAR, 200, 390, 16, 76, 5, 2), [(204, 372, 0, 0), (104, 346, 2, 1)], []),
    ]


if __name__ == "__main__":
    import time; t = time.time(); T = panorama(); print(f"{time.time() - t:.1f} s"); png(sys.argv[1], T.imagem(), 2)
