"""Panorama 2, andares 5 a 8: a floresta de algas gigantes. A copa, a clareira, os arcos de pedra e as raízes com as ânforas."""
from base import *
from flora import *
from pedraria import anfora
from vivos import *

ALTURAS = (128,) * 4
TONS = ["#1a5a7a", "#19527a", "#184a78", "#173f74", "#153670", "#142f66", "#122a5c"]
MAR = Mar(512, TONS, [(0, 5), (22, 5), (70, 3.6), (128, 2.7), (200, 2.0), (256, 2.4), (330, 3.4), (420, 4.2), (482, 5), (511, 5)],
          [clarao(236, 190, 140, 92, 1.0), feixe(120, 34, 26, 330, 1.7, inclina=.34), feixe(196, 30, 38, 420, 2.0, inclina=.34), feixe(306, 40, 20, 300, 1.5, inclina=.34),
           clarao(182, 376, 100, 58, 1.0, .1), clarao(346, 370, 36, 56, .9, .1)])


def longe(T):
    def fundo(Q):
        c = hx("#123a5e")
        for i, x in enumerate((92, 128, 158, 196, 228, 262, 290, 326, 352, 388)):
            y0 = 40 + 24 * acaso(i, 1, 7); p = [(x + 9 * math.sin(k * 1.1 + i * 2), 490 - (490 - y0) * k / 7) for k in range(8)]
            m = [("#123a5e", 1)] * 4; alga_gigante(Q, p, .9, 17, 4.4, 13, i * 5 + 2, 1, m, 2)
    def meio(Q):
        for i, (x, y1, y0) in enumerate(((176, 470, 44), (326, 470, 60), (252, 480, 36), (116, 470, 60))):
            p = [(x + (13 if x != 252 else 6) * math.sin(k * .9 + i * 2.4) + (18 * max(0, k - 4) if x != 252 else 0) * .5, y1 - (y1 - y0) * k / 7) for k in range(8)]
            alga_gigante(Q, p, 1.2, 25, 6.2, 14, i * 9 + 40, 1, KELP, 3)
    camada(T, .3, fundo); camada(T, .42, meio)


def arcos():
    m = irregular([(-20, 338), (40, 330), (90, 312), (140, 299), (190, 292), (238, 292), (284, 298), (330, 290), (372, 290), (420, 276), (490, 262), (490, 560), (-20, 560)], 3.5, 10, 4)
    v1 = irregular([(82, 420), (84, 374), (98, 342), (138, 324), (186, 317), (232, 321), (262, 338), (276, 368), (274, 412), (258, 442), (214, 470), (160, 474), (112, 456), (90, 440)], 3, 10, 6)
    v2 = irregular([(322, 408), (320, 364), (330, 334), (346, 322), (360, 329), (369, 356), (370, 404), (362, 430), (346, 438), (332, 428)], 2.5, 9, 8)
    return m - v1 - v2


ROCHA_VERDE = [("#081638", .50), ("#0e2a54", .34), ("#1f5a78", .24), ("#9fdcd0", .16)]
MUSGO = [("#0e4450", .42), ("#2c7f6c", .40), ("#7fc48e", .42)]
COPA = [("#0f3560", .50), ("#15466a", .50), ("#1c5a74", .50)]
ALTA = [("#0f3560", .44), ("#1d5f72", .44), ("#338a94", .36), ("#8fd0cc", .32)]      # azulada: a enguia, verde, salta à frente dela
PEDRAS = [(150, 474, 32, 18, 3), (252, 482, 40, 18, 7), (90, 456, 42, 32, 12), (302, 446, 46, 36, 15), (390, 450, 42, 36, 22), (346, 484, 30, 18, 31), (200, 494, 36, 16, 36), (116, 494, 32, 18, 41), (430, 490, 36, 20, 44), (298, 494, 32, 16, 52)]


def panorama():
    T = Quadro(LARG, 512, MAR); MAR.pinta(T)
    longe(T)
    m = arcos(); paredao(T, m, 30, 40, 5, volume=20); musgo(T, {q for q in m if q[1] < 330}, MUSGO, .9, 6, 6)
    franja(T, [(112, 336, 24, 3), (120, 331, 36, 4), (128, 328, 20, 3), (168, 320, 16, 3), (176, 320, 28, 4), (236, 323, 30, 4), (244, 327, 18, 3), (252, 332, 38, 4), (334, 332, 20, 3), (352, 326, 28, 3)], forca=.8)
    leque(T, 176, 296, 36, LILAS, .66, 14); tubos(T, 128, 304, [(12, 9, 26, 2), (0, 11, 36, -2), (8, 8, 16, 1)], LILAS, .66); barril(T, 226, 296, 26, 28, VERDE, .68)
    cerebro(T, 252, 299, 15, 12, AZUL, .64, 4); tubos(T, 372, 294, [(9, 8, 20, 2), (0, 10, 32, -1)], VERDE, .66); cerebro(T, 342, 296, 14, 12, LILAS, .64, 9)
    for k, p in enumerate(PEDRAS):
        q = saliencia(T, *p, material=ROCHA_VERDE)
        if k != 1: musgo(T, q, MUSGO, .9, k, 5)
    anfora(T, 208, 462, 58, 1.22, 1.25); anfora(T, 160, 452, 50, -.14, 1.25); anfora(T, 344, 462, 38, .42, 1.15)
    for p in ((166, 482, 17, 8, 67), (186, 484, 26, 13, 61), (240, 488, 24, 12, 62), (330, 488, 18, 11, 64)): pedra(T, *p, material=ROCHA_VERDE)
    B = [(392, 424), (386, 380), (394, 330), (384, 280), (398, 225), (390, 165), (400, 110), (408, 76), (440, 46)]
    A = [(302, 414), (296, 360), (306, 310), (316, 262), (340, 215), (354, 160), (346, 105), (354, 72), (380, 48)]
    C = [(90, 430), (84, 380), (90, 330), (86, 285), (102, 235), (118, 180), (108, 125), (118, 84), (148, 50)]
    # A copa: no meio, onde os peixes mais passam, tufos largos em tons próximos; as folhas claras ficam nos dois lados.
    for f, L in ((.62, ((60, 62, 50, 5), (118, 54, 52, 9), (178, 50, 50, 1), (240, 46, 52, 2), (300, 50, 50, 3), (362, 46, 52, 11), (424, 48, 50, 7))),
                 (1, ((40, 86, 52, 21), (100, 80, 54, 28), (166, 76, 56, 23), (300, 74, 54, 27), (372, 72, 54, 25), (436, 74, 52, 31)))):
        for x, y, R, s in L: moita(T, x, y, R, T.tons(COPA, x, y, f), s)
    for i, (p, q) in enumerate(((B, 36), (A, 40), (C, 38))):
        raiz(T, *p[0], q, s=i * 7 + 3); alga_gigante(T, p, 2.2, 46, 12, 13, 11 + 10 * i, 1, lambda y: entre(ALTA, KELP, suave((y - 90) / 80)))
    alga_gigante(T, [(20, 104), (60, 92), (96, 94), (128, 82)], 1.9, 44, 12, 14, 61, 1, ALTA, inicio=0, abre=.6, brilho=.6)
    alga_gigante(T, [(344, 98), (380, 86), (412, 88), (456, 68)], 1.9, 44, 12, 14, 71, 1, ALTA, inicio=0, abre=.6, brilho=.6)
    desfaz(T, True, True); enxuga(T)
    return T


PEIXE = [("#0f3a6a", .42), ("#6fc4bc", .34), ("#d8f8dc", .48)]
BICHO = [("#0c2f58", .36), ("#4a9a9c", .38), ("#8fd0b4", .46), ("#dcf6d0", .50)]
LUME = [("#2a8c80", .40), ("#7fdca8", .46), ("#ecffd8", .56)]


def pecas():
    """(nome, quadros por segundo, ordem, quadros, enfeites (x, y, atraso, espelhado), nados (x, y, velocidade, onda)), em px do panorama."""
    return [
        ("vivo-ramo", 3, GIRO, ramo(MAR, 147, 78, 64, 54, [(11, 6, 1.35, 38, 11), (9, 4, .75, 46, 12), (11, 5, .15, 46, 11)], ALTA), [(81, 72, 0, 0), (349, 66, 2, 0)], []),
        ("vivo-folhas", 3, GIRO, ramo(MAR, 113, 176, 64, 54, [(11, 6, 1.35, 38, 11), (9, 4, .75, 46, 12), (11, 5, .15, 46, 11)]), [(113, 176, 3, 0), (347, 158, 1, 0)], []),
        ("cardume-prata", 5, GIRO, bando(MAR, 200, 90, 84, 42, [(66, 17, 0, 1), (46, 9, 1, 1), (44, 25, 2, 1), (24, 16, 3, 1), (12, 29, 1, 1), (30, 35, 2, .8), (9, 9, 0, .8)], PEIXE, rabudo=True), [], [(210, 72, -6, 2)]),
        ("vivo-ciscos-verdes", 3, GIRO, ciscos(MAR, 210, 150, 54, 84, 13, 2, LUME), [(190, 30, 1, 0), (178, 140, 0, 0), (256, 150, 2, 1)], []),
        ("bicho-tartaruga", 3, GIRO, nada(MAR, 200, 160, 72, 50, tartaruga, BICHO), [], [(190, 156, 5, 2)]),
        ("vivo-anemona-verde", 3, GIRO, coroa(MAR, 200, 272, 32, 24, 18, VERDE, .72, 7), [(270, 276, 0, 0), (100, 284, 2, 1)], []),
        ("vivo-franja", 3, GIRO, pendentes(MAR, 160, 318, 34, 42, [(4, 20, 3), (11, 38, 4), (19, 28, 4), (28, 18, 3)], KELP, .9), [(140, 322, 0, 0), (204, 318, 2, 1), (330, 326, 1, 0)], []),
        ("cardume-arco", 4, GIRO, bando(MAR, 200, 340, 56, 28, [(44, 10, 0, 1), (28, 18, 2, 1), (12, 8, 1, 1), (10, 22, 3, .8)], PEIXE, corpo=(12, 4), rabudo=True), [], [(150, 286, 4, 1), (240, 404, -3, 1)]),
        ("vivo-broto", 3, GIRO, balanca(MAR, 130, 436, 34, 40, [(-10, 20, 4, -4), (9, 24, 4, 4), (-4, 32, 5, -2), (4, 37, 5, 3)], KELP), [(240, 444, 0, 0), (102, 442, 2, 1)], []),
        ("vivo-lumes-verdes", 2, GIRO, ciscos(MAR, 160, 410, 70, 60, 10, 5, LUME, -6), [(150, 396, 0, 0), (300, 392, 2, 1)], []),
    ]


if __name__ == "__main__":
    import time; t = time.time(); T = panorama(); print(f"{time.time() - t:.1f} s"); png(sys.argv[1], T.imagem(), 2)
