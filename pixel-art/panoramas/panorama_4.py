"""Panorama 4, andares 13 a 16: o abismo vivo. Uma água-viva gigante desce pelos andares até a baleia que dorme no rio de luz."""
from base import *
from flora import *
from abismo import *
from vivos import *

ALTURAS = (128,) * 4
TONS = ["#1d5298", "#1b488b", "#193f7e", "#163672", "#142f66"]
MAR = Mar(512, TONS, [(0, 4), (22, 4), (60, 3.4), (128, 2.9), (230, 2.6), (330, 2.7), (420, 3.0), (484, 4), (511, 4)],
          [clarao(236, 84, 170, 78, 1.5), clarao(236, 220, 120, 120, 1.0, .1), clarao(120, 214, 90, 60, .7, .1), clarao(356, 220, 80, 60, .7, .1),
           clarao(306, 296, 74, 70, .8, .1), clarao(236, 420, 186, 60, 3.6, .3)])
FUNDA = [("#0a1a4e", .46), ("#10255f", .34), ("#1d3f80", .26), ("#7fb8e0", .11)]


def longe(T):
    def fundo(Q):
        c = hx("#12295e"); L = [("#112659", 1), ("#132a60", 1), ("#163068", 1), ("#193872", 1)]
        for x, b, w, h in ((96, 400, 26, 110), (130, 400, 20, 78), (176, 402, 24, 96), (214, 402, 16, 60), (344, 400, 22, 88), (384, 400, 28, 124)): chamine(Q, x, b, w, h, x, L)
        Q.pinta({p for p in irregular([(-20, 372), (70, 380), (140, 388), (230, 396), (330, 390), (420, 376), (500, 364), (500, 424), (400, 414), (300, 406), (180, 408), (70, 414), (-20, 424)], 3, 9, 4)}, c)
    camada(T, .72, fundo)


def beiras():
    """As duas paredes do abismo, com as prateleiras do jardim, e o cânion lá embaixo."""
    esq = irregular([(-20, 74), (50, 82), (92, 92), (110, 106), (98, 122), (84, 150), (80, 190), (92, 224), (140, 232), (184, 236), (196, 246), (176, 258), (132, 268), (100, 282), (82, 312), (74, 360), (66, 400), (-20, 420)], 4, 10, 3)
    dire = irregular([(500, 92), (430, 98), (388, 112), (384, 130), (400, 160), (402, 204), (380, 230), (326, 236), (298, 242), (292, 252), (316, 264), (358, 272), (390, 292), (402, 330), (412, 380), (420, 420), (500, 430)], 4, 10, 6)
    chao = irregular([(-20, 424), (60, 430), (104, 446), (134, 468), (176, 478), (230, 482), (300, 480), (344, 470), (372, 450), (420, 432), (500, 420), (500, 560), (-20, 560)], 4, 10, 9)
    return esq, dire, chao


def rio(T):
    """O rio de luz: plâncton aceso que corre no fundo do cânion, por baixo da baleia."""
    for y in range(446, 486):
        for x in range(LARG):
            meio = 465 + 7 * math.sin(x / 46 + 1); d = abs(y - meio) / (9 + 3 * math.sin(x / 31))
            if d < 1 and (1 - d) * 1.5 > bayer(x, y): T.por(x, y, mistura(T.g[y][x], hx("#3f9cc8"), .28 if d > .5 else .38))
    for k in range(150):
        x = int(acaso(k, 1, 5) * LARG); y = int(465 + 7 * math.sin(x / 46 + 1) + (acaso(k, 2, 5) - .5) * 20); vidro(T, {(x, y), (x + 1, y)} if k % 3 else {(x, y)}, hx("#b8f8f0" if k % 4 else "#b8a8f4"), .38)


def panorama():
    T = Quadro(LARG, 512, MAR); MAR.pinta(T)
    longe(T)
    esq, dire, chao = beiras()
    def outras(Q):
        for l, m in zip(Q.g, T.g): l[:] = m[:]
        agua_viva(Q, 372, 62, 20, .9, 5, [((-3, 2), (-4, 18), (0, 36)), ((4, 2), (4, 20), (8, 40))], [((-13, 2), (-14, 20), (-10, 36)), ((13, 2), (15, 20), (18, 34))])
    camada(T, .6, outras)
    chamine(T, 296, 404, 34, 72, 3, FUNDA); chamine(T, 277, 404, 18, 46, 8, FUNDA)
    rio(T)
    baleia(T, 118, 424, 232, [("#0a1846", .80), ("#0e2156", .80), ("#1a4484", .70), ("#5fb0d8", .28)])
    paredao(T, chao, 36, 26, 7, FUNDA, volume=16); paredao(T, esq, 28, 34, 5, FUNDA, volume=18); paredao(T, dire, 28, 34, 12, FUNDA, volume=18)
    for q in ((386, 380, 22, 10, 61), (408, 374, 20, 12, 63)): pedra(T, *q, material=FUNDA, luz=("#c8e8f8", .16))
    # O jardim do andar 14.
    for a in ((120, 236, 26, 58, -3), (146, 238, 20, 40, 2), (342, 242, 28, 62, 4), (318, 244, 18, 36, -2)): cesto(T, a[0], a[1], a[2], a[3], inc=a[4], forca=.85)
    lirio(T, 98, 232, 44, 18, forca=.8, inc=-4); lirio(T, 398, 232, 40, 16, forca=.8)
    agua_viva(T, 236, 98, 80, 1, 1,
              [((-26, 6), (-34, 60), (-20, 120), (-32, 180), (-22, 226)), ((-8, 8), (-4, 70), (-14, 140), (0, 210), (-6, 262)), ((10, 8), (18, 60), (8, 124), (22, 184), (14, 236)), ((28, 6), (38, 50), (30, 104), (42, 150), (38, 190))],
              [((-72, 6), (-78, 70), (-62, 150), (-74, 230)), ((-58, 12), (-60, 90), (-46, 190), (-56, 230), (-48, 262)), ((-42, 14), (-48, 100), (-36, 200), (-44, 278)), ((44, 14), (52, 90), (44, 180), (54, 260)), ((60, 12), (66, 80), (56, 160), (62, 210)), ((74, 6), (82, 60), (74, 120), (80, 170)), ((0, 16), (6, 120), (-2, 200), (6, 270))])
    desfaz(T, True, True); enxuga(T)
    return T


PEIXE = [("#12306e", .42), ("#6fb4dc", .36), ("#d0f8f4", .50)]
LUME = [("#4f9fd8", .36), ("#8fe4ec", .48), ("#f0fff8", .58)]


def pecas():
    """(nome, quadros por segundo, ordem, quadros, enfeites (x, y, atraso, espelhado), nados (x, y, velocidade, onda)), em px do panorama."""
    def corre(T, i):                                         # faíscas que andam para a direita, no meio do rio de luz
        for k in range(16):
            x = (acaso(k, 1, 4) * T.w + i * T.w / 32) % T.w; y = 11 + 7 * math.sin((x + 140) / 46 + 1) + (acaso(k, 2, 4) - .5) * 12; g = (k + i) % 4; c = T.tons(LUME if k % 3 else VIOLETA[1:], x, y)
            if g: T.por(int(x), int(y), c[min(2, g)]); T.por(int(x) + 1, int(y), c[min(1, g - 1)])
    return [
        ("bicho-medusa", 3, GIRO, nada(MAR, 100, 60, 44, 62, medusa, CIANO), [], [(100, 44, 2, 3), (330, 268, -2, 3)]),
        ("vivo-fagulhas", 3, GIRO, ciscos(MAR, 210, 180, 60, 84, 12, 7, LUME, -6), [(330, 36, 0, 0), (150, 34, 2, 1), (196, 150, 1, 0), (120, 276, 0, 1), (300, 388, 2, 0)], []),
        ("vivo-lirio", 3, GIRO, quadros(MAR, 144, 158, 60, 86, lambda T, i: lirio(T, 29, 86, 54, 22, inc=3, fase=volta(i))), [(146, 157, 0, 0), (342, 153, 2, 1)], []),
        ("cardume-lanterna", 4, GIRO, bando(MAR, 240, 200, 60, 32, [(46, 10, 0, 1), (28, 18, 2, 1), (12, 8, 1, 1), (12, 24, 3, .8), (38, 26, 1, .8)], PEIXE, corpo=(12, 4), rabudo=True), [], [(250, 206, -4, 2), (290, 392, -3, 1)]),
        ("vivo-fumaca", 3, GIRO, quadros(MAR, 274, 258, 60, 78, lambda T, i: fumaca(T, 22, 80, 80, 30, fase=i / 4, s=1)), [(274, 256, 0, 0)], []),
        ("vivo-tubos", 2, VAIVEM, quadros(MAR, 366, 330, 38, 46, lambda T, i: vermes(T, 19, 46, [(-12, 22, -2), (-4, 34, -1), (5, 26, 1), (12, 31, 2)], .9, (.35, .7, 1)[i]), 3), [(368, 330, 0, 0), (77, 399, 1, 1)], []),
        ("vivo-rio", 4, GIRO, quadros(MAR, 140, 454, 96, 24, corre), [(138, 454, 0, 0), (236, 455, 2, 0)], []),
    ]


if __name__ == "__main__":
    import time; t = time.time(); T = panorama(); print(f"{time.time() - t:.1f} s"); png(sys.argv[1], T.imagem(), 2)
