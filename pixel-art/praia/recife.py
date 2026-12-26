"""O que se vê debaixo da água: o recife do andar 1 da fase, com as mesmas tintas, corais e pedra (panoramas/).

A janela é pequena: a areia cobre o canto esquerdo em diagonal. Por isso são poucas formas, no tamanho em que aparecem na
fase. x e y contam em px da imagem, a partir da linha da água.
"""
from comum import *
from flora import *
from panorama_1 import TONS, SERRA
from vivos import balanca, bando, GIRO
from montar import BAYER, COR_DO_RAIO

FUNDURA = 2 * (A - AGUA)
MAR = Mar(FUNDURA, TONS, [(0, 0), (14, 0), (FUNDURA, 3.6)])   # os mesmos tons, na mesma ordem e quase no mesmo passo da fase
FIO = ("#c8eef0", .16)
PEIXE = [("#123f80", .60), ("#2c6cb0", .52), ("#e4fbf6", .62)]  # perto da superfície a água é clara: aqui o corpo é escuro e o dorso, aceso


def longe(T):
    """Dois planos com a água por cima, como atrás do templo da fase."""
    def serra(Q):
        Q.pinta(irregular([(190, 200), (190, 96), (230, 92), (262, 86), (300, 92), (380, 84), (380, 200)], 3, 9, 3), hx("#174a94"))
        chifre(Q, 262, 90, 34, SERRA, 1, 2); tubos(Q, 296, 94, [(0, 9, 34, 1), (11, 8, 22, 2)], SERRA)
    def meio(Q):
        paredao(Q, irregular([(200, 200), (200, 120), (246, 116), (270, 110), (300, 114), (380, 104), (380, 200)], 3, 9, 12), 24, 20, 9, volume=9)
        leque(Q, 286, 114, 34, ROSA, 1, 9); cerebro(Q, 262, 118, 15, 12, VERDE); chifre(Q, 306, 116, 26, AZUL, s=3)
    camada(T, .17, serra); camada(T, .42, meio)


def encosta(T):
    """A pedra da direita: uma prateleira que segura os corais, e outra mais funda, que só aparece em 9:20."""
    m = irregular([(400, 50), (362, 54), (336, 60), (312, 66), (296, 74), (290, 86), (300, 100), (322, 112), (326, 128), (304, 138), (292, 150), (290, 200), (400, 200)], 3, 10, 6)
    paredao(T, m, 32, 34, 8, volume=20)
    return m


def recife(T):
    leque(T, 317, 70, 48, ROSA, s=14, inclina=-.08)
    tubos(T, 343, 64, [(12, 11, 34, 3), (-3, 14, 50, -2)], VERDE)
    cerebro(T, 328, 70, 15, 13, AZUL, s=5)
    for p in ((352, 66, 16, 8, 14), (330, 72, 15, 7, 4), (308, 74, 13, 7, 9)): pedra(T, *p, luz=FIO)
    chifre(T, 353, 71, 21, LILAS, s=7)
    # Prateleira de baixo.
    tubos(T, 346, 138, [(9, 9, 26, 2), (-1, 11, 36, -1)], AZUL)
    chifre(T, 324, 142, 24, VERDE, s=3)
    for p in ((338, 142, 17, 8, 21), (312, 146, 14, 8, 25), (360, 144, 14, 9, 28)): pedra(T, *p, luz=FIO)


def agua():
    T = Quadro(2 * L, FUNDURA, MAR); MAR.pinta(T)
    longe(T); encosta(T); recife(T); enxuga(T); return T


# ---------------------------------------------------------------- peças que se mexem. Cada uma: canto (x, y) em px do jogo
CAPIM, CARDUME = [(164, 332), (146, 371)], (60, 325)


def capim():
    """Tufo de 32x40, 4 quadros: a onda sobe pelas folhas e o pé fica parado."""
    x, y = CAPIM[0]; return balanca(MAR, 2 * x, 2 * (y - AGUA), 32, 40, [(-9, 20, 3, -3), (8, 24, 3, 4), (-4, 30, 4, -2), (4, 36, 4, 3), (0, 17, 3, 1)], VERDE)


def cardume():
    """Seis peixinhos em 84x40, 4 quadros. Nadam para a direita, o lado para o qual a pasta panoramas/ os desenha."""
    x, y = CARDUME; return bando(MAR, 300, 2 * (y - AGUA) + 10, 84, 40, [(68, 18, 0, 1), (50, 10, 1, 1), (45, 27, 2, 1), (27, 17, 3, 1), (13, 30, 1, 1), (10, 9, 2, .8)], PEIXE, rabudo=True)


def raio(larg):
    """O raio da fase (panoramas/montar.py), que aqui já começa na superfície: mesma cor, 1 px para a direita a cada 4 linhas,
    beira de 2 px com metade da força e queda pontilhada. É mais curto, porque a praia mostra só o começo da água."""
    alto = 160; quedas = ((40, 62, 44), (76, 44, 28), (112, 28, 14), (144, 14, 0)); img = []
    for y in range(alto):
        ini, l = y // 4, []
        for x in range(larg + alto // 4):
            forca = quedas[0][1]
            for t0, _, para in quedas:
                if (y - t0 + .5) / 2 > BAYER[y % 4][x % 4]: forca = para
            if not ini + 2 <= x < ini + larg - 2: forca //= 2
            l.append((*COR_DO_RAIO, forca) if forca and ini <= x < ini + larg else None)
        img.append(l)
    return img
