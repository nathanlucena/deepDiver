"""Panorama 1, andares 1 a 4: a encosta do recife. O recife no alto, o templo na encosta, a gruta embaixo dele e a planície funda."""
from base import *
from flora import *
from pedraria import *
from bichos import esqueleto
from vivos import *

ALTURAS = (176, 128, 128, 128)
TONS = ["#63bde0", "#51aed8", "#429fd0", "#3590c6", "#2f84c0", "#2a78b6", "#256caa", "#22609f", "#205599", "#1c4d8f", "#194581", "#173c78", "#15356e", "#142f66"]
MAR = Mar(560, TONS, [(0, 0), (56, 0), (176, 3.5), (304, 7.2), (432, 10.6), (526, 13), (559, 13)],
          [clarao(282, 376, 142, 74, 2.5), feixe(120, 280, 26, 420, 1.6, inclina=.7), feixe(299, 322, 32, 545, 2.2, inclina=.25)])
SERRA = [("#174a94", 1)] * 4


def longe(T):
    """O recife e a serra ao longe, em dois planos com a água por cima."""
    chao = lambda y0, s: irregular([(40, 700), (40, 158 + y0), (170, 146 + y0), (206, 154 + y0), (236, 148 + y0), (262, 139 + y0), (300, 141 + y0), (330, 150 + y0), (372, 142 + y0), (450, 146 + y0), (450, 700)], 3, 9, s)
    def serra(Q):
        Q.pinta({q for q in chao(-6, 3) if q[1] < 330}, hx("#174a94"))
        leque(Q, 212, 150, 34, SERRA, 1, 5); chifre(Q, 256, 136, 30, SERRA, 1, 2); tubos(Q, 294, 138, [(0, 8, 30, 1), (9, 7, 20, 2)], SERRA); leque(Q, 336, 150, 28, SERRA, 1, 9)
    def recife_do_meio(Q):
        # Um arco de pedra liga os dois lados e segura os corais: sem ele, boiam quando a areia do andar 1 some.
        baixo = irregular([(84, 250), (150, 214), (182, 196), (214, 180), (250, 172), (286, 171), (318, 177), (346, 190), (420, 236), (420, 400), (84, 400)], 3, 9, 12)
        paredao(Q, {q for q in chao(14, 8) if 84 < q[0] < 420} - baixo, 24, 20, 9, volume=9)
        leque(Q, 236, 166, 36, ROSA, 1, 4); leque(Q, 312, 160, 32, LILAS, 1, 7, inclina=.15); cerebro(Q, 270, 160, 19, 15, VERDE); tubos(Q, 200, 174, [(0, 9, 30, -1), (9, 8, 18, 1)], AZUL)
        chifre(Q, 294, 164, 22, AZUL, s=3); chifre(Q, 340, 168, 24, VERDE, s=8); cerebro(Q, 216, 172, 13, 10, LILAS, s=4)
    camada(T, .17, serra); camada(T, .42, recife_do_meio)


def pico(T, x, y, w, h, sinal, forca=1.0, s=0, m=ROCHA):
    """Estalactite (sinal 1, a partir do teto) ou estalagmite (sinal -1): cone torto, com anéis."""
    c = T.tons(m, x, y + sinal * h * .5, forca); n = {}
    for j in range(h):
        t = j / h; q = w / 2 * ((1 - t) ** 1.35 + .1 * (1 - t)) + .4 * math.sin(j * .7 + s); a = x + 1.4 * math.sin(j * .11 + s)
        for xx in range(round(a - q), max(round(a - q) + 1, round(a + q))):
            u = (xx + .5 - a) / max(.6, q); k = 3 if u < -.45 and .1 < t else 2 if u < -.05 else 1 if u < .55 else 0
            n[xx, y + sinal * j] = max(0, k - ((j + int(2 * u * u)) % 11 < 2))
    for p, k in limpa(n, 1).items(): T.por(*p, c[k])


def fundo_da_gruta(Q):
    """A crista de pedra que se vê pela boca da gruta, entre ela e a planície."""
    m = irregular([(150, 520), (150, 404), (196, 418), (232, 434), (262, 448), (296, 452), (326, 442), (356, 428), (400, 410), (440, 520)], 4, 9, 13)
    for x, y in m: Q.por(x, y, Q.tons(ROCHA, x, min(y, 470), 1)[1])
    for x, y, w, h in ((206, 424, 16, 30), (222, 434, 11, 18), (252, 450, 20, 42), (268, 452, 12, 22), (346, 436, 18, 46), (362, 428, 12, 24), (332, 444, 10, 18)): pico(Q, x, y, w, h, -1, 1, x)
    for x, y, w, h in ((212, 328, 14, 34), (262, 332, 10, 24), (274, 332, 14, 40), (344, 336, 12, 30)): pico(Q, x, y, w, h, 1, 1, x)


def dunas(T):
    """O chão da planície: três ondas de areia funda, sem linha clara corrida."""
    for base, amp, passo, q, s in ((494, 5, 60, .035, 1), (512, 5, 46, .06, 2), (528, 4, 70, -.10, 3)):
        for x in range(LARG):
            y0 = round(base + amp * math.sin(x / passo + s * 2) + 2 * ruido(x / 14, s))
            for y in range(y0, T.h):
                a = T.mar.cor(x, max(y, 440)); T.por(x, y, mistura(a, hx("#a8dce8" if q > 0 else "#0c1c4c"), abs(q) * (1.8 if y < y0 + 2 and ruido(x / 11, s + 5) > .1 else 1)))


def claraboia(T):
    """A fenda no teto da gruta por onde entra a luz."""
    f = irregular([(292, 303), (297, 300), (301, 309), (307, 317), (310, 327), (315, 340), (284, 340), (285, 328), (288, 316)], 1.4, 6, 2)
    for x, y in f: T.por(x, y, mistura(T.mar.cor(298 + (y - 300) * .2, 352), hx("#0e2a60"), max(0, .30 - (y - 300) * .012)))


def nicho(T):
    """O nicho dos cristais, ao pé da escada, e a beira de pedra do outro lado da gruta."""
    for (cx, cy, rx, ry), q, s in (((142, 386, 40, 27), .34, 3), ((140, 389, 33, 20), .20, 5), ((139, 393, 24, 14), .32, 7)):
        m = irregular([(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in (i * math.pi / 5 for i in range(10))], 2, 8, s); T.pinta(m, T.tons([("#081638" if s == 3 else "#5fb4e0", q)], cx, cy)[0])
    cristais(T, 122, 402, [(0, 6, 15, -4), (6, 7, 22, -1)], forca=.7); cristais(T, 164, 402, [(0, 6, 17, 4)], forca=.7)
    for q in ((112, 407, 18, 9, 71), (140, 410, 26, 10, 73), (170, 408, 18, 9, 75), (352, 414, 16, 9, 79), (396, 412, 24, 13, 81), (374, 416, 22, 12, 83)): pedra(T, *q, luz=("#c8eef0", .16))


def encosta():
    esq = irregular([(-20, 88), (40, 84), (84, 92), (120, 106), (156, 116), (184, 136), (180, 160), (150, 178), (124, 196), (112, 226), (106, 262), (92, 284), (92, 300, 0), (110, 300),
                     (222, 394), (226, 410), (204, 430), (176, 446), (150, 462), (118, 484), (92, 512), (76, 570), (-20, 570)], 4, 11, 3)
    laje = irregular([(148, 288, 0), (490, 288, 0), (490, 470), (438, 478), (410, 446), (404, 410), (394, 376), (368, 350), (338, 338), (306, 334), (272, 338), (226, 334), (186, 326), (156, 308)], 4, 11, 5)
    dire = irregular([(490, 100), (430, 98), (388, 110), (352, 130), (342, 152), (364, 178), (392, 206), (398, 250), (396, 300), (490, 300)], 4, 11, 7)
    pe = irregular([(490, 440), (436, 468), (412, 494), (396, 530), (384, 570), (490, 570)], 4, 11, 8)
    return esq | laje | dire | pe


def recife(T):
    # Monte da esquerda, de trás para a frente.
    leque(T, 104, 100, 40, LILAS, .7, 12)
    tubos(T, 80, 98, [(0, 12, 46, -3), (14, 10, 32, 2)], VERDE)
    leque(T, 140, 116, 52, ROSA, s=2)
    tubos(T, 168, 128, [(10, 10, 32, 3), (-2, 13, 48, -1), (7, 10, 22, 1)], AZUL)
    cerebro(T, 108, 116, 21, 19, VERDE, s=3)
    barril(T, 84, 126, 26, 32, LILAS)
    chifre(T, 146, 138, 28, VERDE, s=3)
    for p in ((98, 128, 15, 8, 4), (128, 128, 14, 8, 9), (166, 138, 16, 9, 6)): pedra(T, *p, luz=("#c8eef0", .16))
    mesa(T, 186, 152, 25, AZUL, s=1)
    cerebro(T, 126, 146, 15, 12, ROSA, s=8)
    chifre(T, 92, 146, 20, ROSA, s=7)
    for p in ((108, 150, 15, 8, 14), (142, 150, 12, 7, 19), (82, 152, 14, 9, 16)): pedra(T, *p, luz=("#c8eef0", .16))
    # Recife da direita, em volta da coluna.
    tubos(T, 396, 112, [(8, 11, 36, 2), (-4, 13, 50, -2)], VERDE)
    chifre(T, 384, 146, 34, LILAS, s=11)
    chifre(T, 354, 144, 28, ROSA, s=5)
    cerebro(T, 398, 146, 20, 18, AZUL, s=5)
    for p in ((390, 114, 13, 6, 28), (410, 115, 14, 7, 33), (362, 146, 14, 7, 21), (386, 150, 13, 7, 25)): pedra(T, *p, luz=("#c8eef0", .16))


def panorama():
    T = Quadro(LARG, 560, MAR); MAR.pinta(T)
    longe(T)
    camada(T, .45, fundo_da_gruta)
    dunas(T)
    templo(T, 268, 290, 32, 6, 60, 15, .9, 3, falta=34)
    m = paredao(T, encosta(), 34, 52, 3)
    claraboia(T); nicho(T)
    for x, y, w, h in ((170, 312, 12, 26), (184, 318, 8, 15), (232, 330, 14, 34), (247, 332, 9, 18), (330, 332, 11, 22), (356, 340, 15, 36), (370, 346, 9, 18)): pico(T, x, y, w, h, 1, 1, x)
    escada(T, 110, 298, 16, 7, 6, .95, 4)
    leque(T, 404, 276, 26, LILAS, .62, 17, inclina=-.75); cerebro(T, 402, 286, 13, 11, VERDE, .6, 6)
    coluna(T, 378, 142, 292, 24, 1.1, 21, quebra=16)
    recife(T)
    esqueleto(T, 118, 534, 250, 1.12)
    desfaz(T, False, True); enxuga(T)
    return T


BICHO = [("#0f3a70", .34), ("#4f9ab4", .34), ("#9fd8d0", .42), ("#d8f4e0", .48)]
PEIXE = [("#0f3f80", .42), ("#7fc4e0", .34), ("#d8f4f0", .50)]
PENA = [("#12406a", .40), ("#1f7a90", .50), ("#4fc0b0", .50), ("#d8ffe0", .60)]
LUME = [("#1f7a90", .40), ("#5fd0c0", .50), ("#dcfff0", .60)]


def pecas():
    """(nome, quadros por segundo, ordem, quadros, enfeites (x, y, atraso, espelhado), nados (x, y, velocidade, onda)), em px do panorama."""
    return [
        ("vivo-capim", 3, GIRO, balanca(MAR, 144, 110, 32, 40, [(-9, 22, 3, -3), (8, 26, 3, 4), (-4, 32, 4, -2), (4, 38, 4, 3), (0, 18, 3, 1)], VERDE), [(206, 124, 0, 0), (334, 118, 2, 1), (110, 114, 1, 0)], []),
        ("vivo-anemona", 3, GIRO, coroa(MAR, 118, 118, 32, 24, 19, AZUL, n=7), [(148, 126, 0, 0), (362, 126, 2, 1)], []),
        ("vivo-bolhas", 4, GIRO, bolhinhas(MAR, 250, 60, 16, 84), [(248, 58, 0, 0), (320, 30, 2, 1)], []),
        ("cardume-recife", 5, GIRO, bando(MAR, 200, 60, 84, 42, [(66, 17, 0, 1), (46, 9, 1, 1), (44, 25, 2, 1), (24, 16, 3, 1), (12, 29, 1, 1), (30, 35, 2, .8), (9, 9, 0, .8)], PEIXE, rabudo=True), [], [(170, 34, 6, 2), (270, 84, -5, 1)]),
        ("vivo-porta", 2, VAIVEM, quadros(MAR, 257, 231, 22, 52, lambda T, i: porta(T, 11, 52, 39.6, 9.6, .9, (.66, .74, .82)[i], (.34, .44, .54)[i]), 3), [(257, 231, 0, 0)], []),
        ("vivo-fitas", 3, GIRO, balanca(MAR, 156, 246, 30, 44, [(-8, 26, 4, -3), (7, 32, 4, 3), (-2, 42, 4, -2), (3, 20, 3, 4)], VERDE), [(148, 246, 0, 0), (346, 246, 2, 1)], []),
        ("bicho-cavalo", 4, GIRO, nada(MAR, 130, 210, 32, 50, cavalo_marinho, BICHO), [], [(120, 208, 2, 3)]),
        ("cardume-templo", 4, GIRO, bando(MAR, 200, 200, 64, 34, [(50, 14, 0, 1), (34, 8, 1, 1), (30, 22, 2, 1), (12, 13, 3, 1), (16, 28, 1, .8)], PEIXE, rabudo=True), [], [(236, 200, -4, 2)]),
        ("vivo-cristais", 2, VAIVEM, acende(MAR, 118, 368, 44, 34, [(-13, 8, 19, -6), (12, 8, 21, 6), (-5, 9, 28, -2), (5, 10, 25, 3), (-1, 7, 14, 0)]), [(119, 372, 0, 0), (358, 372, 1, 1)], []),
        ("vivo-raizes", 3, GIRO, pendentes(MAR, 220, 330, 28, 40, [(4, 14, 3), (11, 37, 4), (16, 22, 3), (24, 10, 3)], VERDE, .8), [(188, 322, 0, 0), (252, 332, 2, 1), (350, 338, 1, 0)], []),
        ("vivo-ciscos", 3, GIRO, ciscos(MAR, 300, 340, 44, 80, 12), [(298, 340, 0, 0), (204, 330, 2, 1)], []),
        ("cardume-gruta", 4, GIRO, bando(MAR, 240, 360, 56, 28, [(44, 10, 0, 1), (28, 18, 2, 1), (12, 8, 1, 1), (10, 22, 3, .8)], PEIXE, corpo=(12, 4), rabudo=True), [], [(230, 366, 4, 1)]),
        ("vivo-penas", 2, GIRO, penas(MAR, 350, 486, 40, 42, [(-12, 24, -4), (10, 28, 4), (0, 38, 1)], PENA), [(366, 488, 0, 0), (92, 490, 2, 1)], []),
        ("vivo-lumes", 2, GIRO, ciscos(MAR, 200, 450, 60, 60, 9, 4, LUME, -6), [(130, 446, 0, 0), (270, 440, 2, 1)], []),
        ("bicho-arraia", 3, GIRO, nada(MAR, 200, 440, 84, 44, arraia, BICHO), [], [(180, 440, 5, 2)]),
    ]


if __name__ == "__main__":
    import time; t = time.time(); T = panorama(); print(f"{time.time() - t:.1f} s"); png(sys.argv[1], T.imagem(), 2)
