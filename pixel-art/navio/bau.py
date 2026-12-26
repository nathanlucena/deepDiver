"""Baú do tesouro, 40x34 px a 32 px por unidade (20x17 px do jogo), e os 8 quadros do brilho, de 52x46. Usado pelo montar.py.

Fica com as cores puras: não escurece com o andar, porque é o que o jogador procura.
"""
from navio import Tela, K

W, H = 40, 34
QW, QH, CX, CY = 52, 46, 6, 12                                        # o quadro do brilho e o canto do baú dentro dele
MAD = ["#6e2130", "#8a4a30", "#a1653e", "#b87f4c", "#cf9c5a"]
OURO = ["#8c6228", "#d98a3a", "#e7ab40", "#f5c945", "#fff0a0", "#ffffff"]
QUINA = [11, 8, 6, 5, 4, 3, 3, 2, 2, 2, 1, 1, 1]                       # onde o contorno da tampa começa, linha a linha
FAIXA = 9                                                            # largura da cantoneira dourada, com o contorno
O_TOPO, O_CORPO = 13, 17                                             # friso da tampa e começo da caixa


def bau():
    T = Tela(W, H); p = T.por
    esq = lambda y: QUINA[y] if y < O_TOPO else 0
    for y in range(H):
        a = esq(y)
        for x in range(a, W - a): p(x, y, K)
    # tampa: quatro ripas curvas, da luz para a sombra
    ripa = [4, 4, 3, 1, 4, 3, 3, 1, 3, 2, 2, 0]
    for y in range(1, O_TOPO):
        a = max(FAIXA, QUINA[y - 1])
        for x in range(a, W - a): p(x, y, MAD[ripa[y - 1]])
    # caixa: duas tábuas, com a sombra da tampa em cima
    tabua = [0, 1, 2, 2, 2, 1, 0, 3, 2, 2, 1, 1]
    for y in range(O_CORPO, 29):
        for x in range(FAIXA, W - FAIXA): p(x, y, MAD[tabua[y - O_CORPO]])
    for x0, y, n, c in ((11, 2, 5, 3), (20, 3, 7, 4), (12, 6, 7, 2), (24, 6, 5, 2), (10, 10, 4, 1), (26, 9, 4, 3), (10, 20, 4, 1), (27, 20, 3, 1), (10, 25, 4, 3), (28, 26, 3, 1)):
        for x in range(x0, x0 + n): p(x, y, MAD[c])
    # cantoneiras: a da esquerda pega a luz, a da direita fica na sombra
    for y in range(1, 29):
        if O_TOPO <= y < O_CORPO: continue
        tampa = y < O_TOPO; a = max(esq(y) + 1, QUINA[y - 1]) if tampa else 1; t = y - (1 if tampa else O_CORPO)
        for x in range(a, FAIXA - 1):
            i = x - a; p(x, y, OURO[4 if i < 2 and (t < 9) or t < 2 and tampa else 3 if x < FAIXA - 3 else 2 if x == FAIXA - 3 else 1])
        for x in range(W - FAIXA + 1, W - a):
            i = W - a - 1 - x; p(x, y, OURO[4 if t < 2 and tampa and i > 0 else 1 if i == 0 else 2 if i == 1 else 4 if x == W - FAIXA + 1 and t < 9 else 3])
        if not tampa and t == 0:
            for x in list(range(a, FAIXA - 1)) + list(range(W - FAIXA + 1, W - a)): p(x, y, OURO[1])
        if a < FAIXA: p(FAIXA - 1, y, MAD[0]); p(W - FAIXA, y, MAD[0])
    # frisos de cima e de baixo, de ponta a ponta
    for y, c in ((13, 4), (14, 3), (15, 1), (29, 4), (30, 3), (31, 3), (32, 1)):
        for x in range(1, W - 1): p(x, y, OURO[c if x < 30 or c == 1 else c - 1])
        p(W - 2, y, OURO[1])
    for x in range(FAIXA, W - FAIXA): p(x, 28, MAD[0])
    # rebites
    for x, y in ((4, 9), (33, 9), (4, 23), (33, 23)):
        for a, b, c in ((0, 0, 5), (1, 0, 4), (0, 1, 4), (1, 1, 1), (2, 1, 0), (1, 2, 0), (2, 0, 1), (0, 2, 1)): p(x + a, y + b, OURO[c])
    # fecho, com o buraco da chave
    T.carimbo(13, 11, ["..kkkkkkkkkk..", ".kYYYYYYYYyok.", "kYwYyyyyyyyyok", "kYYyyyyyyyyook", "kYyyyykkyyyook", "kYyyykkkkyyook", "kYyyykkkkyyook", "kYyyyykkoyyook", "kYyyyykkoyyook", "kYyyykkkkoyook", "kYyyyooooyyook", "kyyyyyyyyyyook", ".kyyyyyyyoook.", "..kooooooook..", "...kkkkkkkk..."],
              {"k": K, "Y": OURO[4], "w": OURO[5], "y": OURO[3], "o": OURO[1]})
    return T


def estrela(T, x, y, n):
    """Cintilação de quatro pontas; n é o tamanho do braço."""
    for i in range(1, n + 1):
        for a, b in ((i, 0), (-i, 0), (0, i), (0, -i)): T.por(x + a, y + b, OURO[5] if i <= n // 2 else OURO[4])
    if n >= 4:
        for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)): T.por(x + a, y + b, OURO[4])
    T.por(x, y, OURO[5])


def quadro(base, faixa=None, pontas=()):
    """faixa: a posição do reflexo inclinado, que corre só pelas ferragens; na madeira ele quase não aparece."""
    T = Tela(QW, QH); ouro = {c: i for i, c in enumerate(OURO)}; mad = {c: i for i, c in enumerate(MAD)}
    for (x, y), c in base.p.items():
        d = None if faixa is None else x + y // 2 - faixa
        if d is not None and c != K:
            if c in ouro and 0 <= d < 6: c = OURO[5] if 1 <= d < 4 else OURO[4]
            elif c in ouro and d == 7: c = OURO[5]
            elif c in mad and 1 <= d < 4: c = MAD[min(4, mad[c] + 1)]
        T.por(x + CX, y + CY, c)
    for p in pontas: estrela(T, *p)
    return T


def brilho():
    """Parado; o reflexo em quatro passos; a cintilação grande na quina de cima e a pequena embaixo."""
    b = bau(); A, B = (43, 14), (10, 37)
    return [quadro(b), quadro(b, 3), quadro(b, 17), quadro(b, 31), quadro(b, 45, ((*A, 2),)), quadro(b, None, ((*A, 6), (*B, 1))), quadro(b, None, ((*A, 4), (*B, 4))), quadro(b, None, ((*A, 2), (*B, 2)))]
