"""Gera as pranchas em previa/: pecas.png, na-fase.png e escuro.png. Uso: python -X utf8 -B previa.py

Lê as folhas desta pasta (rode o drops.py antes), as antigas em antes/, que entram dobradas, e monta a fase com o
panoramas/previa.py. Na tela do celular, 1 px da imagem dá cerca de 3 px: é a ampliação da na-fase.png e da escuro.png.
"""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "panoramas"))      # o previa importado aqui é o de lá
from previa import abrir, recorte, tela, por, png, hx, amplia, legenda, espelho, fase, bicho, BASE, CENARIO, VEU, PAINEL, OURO
SAIDA = f"{AQUI}/previa"; os.makedirs(SAIDA, exist_ok=True)
CELULA = {"perola": 16, "bolhas": 16, "bolha-grande-folha": 40, "bolha-estouro-folha": 64, "coracao-drop": 22, "falta-de-ar-folha": 12}


def ler(pasta, vezes):
    r = {}
    for n, w in CELULA.items(): f = amplia(abrir(f"{pasta}/{n}.png"), vezes); r[n.replace("-folha", "")] = [recorte(f, x, 0, w, len(f)) for x in range(0, len(f[0]), w)]
    return r
ANTES, DEPOIS = ler(f"{AQUI}/antes", 2), ler(AQUI, 1)
ACIMA_DO_VEU = ("bolhas", "falta-de-ar", "mergulhador")
escurece = lambda T, v: [[tuple(round(a + (b - a) * v) for a, b in zip(c[:3], VEU)) + (255,) for c in l] for l in T]


def andar(k, itens, x0, w, veu=0.0, arte=DEPOIS):
    """Um pedaço da fase no andar k, a partir da coluna x0, com o piso. itens: (nome, quadro, x e y do centro, contado do piso para cima)."""
    alto = 128; T = fase(k, gente=False); por(T, CENARIO["coral"], 300, BASE[0] - 16 - 26) if k == 1 else None
    def cola(nome, q, x, y):
        q = arte[nome][q] if nome in arte else espelho(bicho(nome, *q[:2])[0]) if len(q) > 2 else bicho(nome, *q)[0]
        por(T, q, x - len(q[0]) // 2, BASE[0] - 16 - y - len(q) // 2)
    for i in itens:
        if i[0] not in ACIMA_DO_VEU: cola(*i)
    if veu: T = escurece(T, veu)
    for i in itens:
        if i[0] in ACIMA_DO_VEU: cola(*i)
    return recorte(T, x0, BASE[0] - alto, w, alto + 12)


def pecas():
    M, X = 880, 24; T = tela(2 * M, 1056, PAINEL); mar = hx("#2873b5")
    def linha(x, y, quadros, e, folga):
        w = sum(len(q[0]) + folga for q in quadros) + folga; h = max(len(q) for q in quadros) + 8; c = tela(w, h, mar); a = folga
        for q in quadros: por(c, q, a, (h - len(q)) // 2); a += len(q[0]) + folga
        por(T, amplia(c, e), x, y)
    def tira(x, y, quadros, e):                              # um painel por quadro, para o fim de um não se juntar ao começo do outro
        for i, q in enumerate(quadros): linha(x + i * (len(q[0]) + 6) * e, y, [q], e, 2)
    for i, (P, t) in enumerate(((ANTES, "Antes  16 px por unidade"), (DEPOIS, "Depois  32 px por unidade"))):
        x = X + i * M; legenda(T, x, 24, t, OURO, 4)
        legenda(T, x, 74, "Pérola  coração  bolhas do nado  falta de ar"); linha(x, 100, P["perola"] + P["coracao-drop"] + P["bolhas"] + P["falta-de-ar"], 5, 4)
        legenda(T, x, 268, "Bolha grande  4 quadros em laço"); tira(x, 294, P["bolha-grande"], 4)
        legenda(T, x, 516, "Estouro  4 quadros, uma vez"); tira(x, 542, P["bolha-estouro"], 3)
        legenda(T, x, 792, "Do tamanho que aparece no celular e no tamanho do arquivo")
        linha(x, 818, P["perola"] + P["coracao-drop"] + P["bolhas"] + P["falta-de-ar"] + [P["bolha-grande"][2]], 3, 6)
        linha(x, 984, P["perola"] + P["coracao-drop"] + P["bolhas"] + P["falta-de-ar"] + [P["bolha-grande"][2]], 1, 6)
        linha(x + 280, 984, P["bolha-grande"], 1, 6)
    png(f"{SAIDA}/pecas.png", T)


CENA = {1: (60, 0, [("bolha-grande", 0, 100, 84), ("perola", 0, 160, 8), ("coracao-drop", 0, 276, 14), ("peixe-passivo", ("nadando", 1), 206, 34),
                    ("mergulhador", ("nadando", 3), 262, 82), ("bolhas", 2, 212, 94), ("bolhas", 1, 194, 84), ("bolhas", 0, 204, 70)]),
        5: (40, .12, [("bolha-grande", 2, 286, 84), ("perola", 0, 70, 58), ("perola", 0, 206, 8), ("coracao-drop", 0, 170, 88), ("peixe-agressivo", ("nadando", 1), 126, 44),
                      ("mergulhador", ("nadando", 1), 224, 36), ("falta-de-ar", 0, 232, 74), ("falta-de-ar", 1, 246, 84), ("falta-de-ar", 2, 236, 94)]),
        9: (40, .24, [("bolha-grande", 1, 88, 62), ("bolha-estouro", 1, 180, 66), ("bolha-estouro", 2, 262, 66), ("perola", 0, 140, 8), ("coracao-drop", 0, 222, 14), ("perola", 0, 290, 8)]),
        13: (40, .36, [("bolha-grande", 2, 98, 44), ("bolha-grande", 0, 226, 80), ("coracao-drop", 0, 214, 26), ("peixe-agressivo", ("perseguindo", 2, 1), 274, 32), ("perola", 0, 160, 8)])}


def na_fase():
    E, m, w = 3, 24, 280; h = 140 * E + 60; T = tela(2 * w * E + 3 * m, 2 * h + 10, PAINEL)
    for i, (k, (x0, v, itens)) in enumerate(CENA.items()):
        x, y = m + i % 2 * (w * E + m), i // 2 * h
        legenda(T, x, y + 26, f"Andar {k}  " + (f"véu de {round(v * 100)} por cento" if v else "sem véu"), OURO, 4); por(T, amplia(andar(k, itens, x0, w, v), E), x, y + 56)
    png(f"{SAIDA}/na-fase.png", T)


FILA = [("perola", 0, 66, 8), ("perola", 0, 66, 54), ("coracao-drop", 0, 96, 40), ("bolha-grande", 2, 138, 50), ("bolha-estouro", 1, 200, 52),
        ("bolhas", 2, 252, 74), ("bolhas", 1, 252, 54), ("bolhas", 0, 252, 38), ("falta-de-ar", 0, 280, 72), ("falta-de-ar", 1, 281, 54), ("falta-de-ar", 2, 283, 42)]


def escuro():
    E, m, w = 3, 24, 256; T = tela(2 * w * E + 3 * m, 3 * (140 * E + 56) + 10, PAINEL)
    for i, (P, t) in enumerate(((ANTES, "Antes"), (DEPOIS, "Depois"))):
        for j, v in enumerate((0, .4, .8)):
            x, y = m + i * (w * E + m), j * (140 * E + 56); legenda(T, x, y + 24, f"{t}  andar 13  " + (f"véu de {round(v * 100)} por cento" if v else "sem véu"), OURO, 4)
            por(T, amplia(andar(13, FILA, 48, w, v, P), E), x, y + 52)
    png(f"{SAIDA}/escuro.png", T)


if __name__ == "__main__": pecas(); na_fase(); escuro()
