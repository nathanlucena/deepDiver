"""A Topete quadro a quadro (DIVE-51), em peças. Cada peça é só a cor; o contorno de 1 px sai sozinho.

As coordenadas contam do canto de cima, à esquerda, do COLISOR (18x20 px), e não do quadro. A linha 20
é o chão. Cabeça, máscara, olhos, sorriso e snorkel são as mesmas peças da pose aprovada em todos os quadros.
"""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(os.path.dirname(AQUI))
for p in ("proporcao", "protagonista", "icones"): sys.path.insert(0, os.path.join(ARTE, p))
from opcoes import TOPETE_ROSTO, TOPETE_VIDRO
from pecas import SNORKEL_RETO
from gerar import COR

QW, QH = 48, 40                      # quadro único
CX, CY, CW, CH = 15, 10, 18, 20      # colisor dentro do quadro: o centro dele é o centro do quadro

# ---------------------------------------------------------------- montagem
def P(x, y, txt, contorno=True):
    return ({(x + i, y + j): c for j, l in enumerate(txt.strip("\n").split("\n")) for i, c in enumerate(l) if c != "."}, contorno)
def mover(pecas, dx, dy): return [({(x + dx, y + dy): c for (x, y), c in d.items()}, k) for d, k in pecas]
def inclinar(pecas, eixo, sobe, por):
    """Cada coluna à esquerda do eixo sobe (ou desce, se negativo) em degraus iguais, sem girar os pixels."""
    return [({(x, y - (max(0, eixo - x) * sobe) // por): c for (x, y), c in d.items()}, k) for d, k in pecas]
def montar(pecas, w=QW, h=QH, ox=CX, oy=CY):
    g = [["."] * w for _ in range(h)]
    def por(x, y, c):
        assert 0 <= x + ox < w and 0 <= y + oy < h, ("saiu do quadro", x, y)
        g[y + oy][x + ox] = c
    for px, contorno in pecas:
        if contorno:
            for x, y in px:
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + a, y + b) not in px: por(x + a, y + b, "k")
        for (x, y), c in px.items(): por(x, y, c)
    return ["".join(l) for l in g]

# ---------------------------------------------------------------- cabeça
# Só as pontas do cabelo mudam: as três primeiras linhas. O resto é o cabelo aprovado.
BASE_CABELO = """
.lllllllooooooO.
..lllllooooooooO
...llloooooooOO.
...loooooooo....
...OOoo.........
...OOo..........
...OO..........."""
PONTAS = {
"base":  "......l.........\n......ll....l...\n......llo...lo..\n.ll..lllo..loo..",      # a pose aprovada
"tras":  ".....l..........\n.....ll....l....\n.....lllo..lo...\n.ll..lllo..loo..",      # água empurra para trás
"frente":".......l........\n......ll.....l..\n......llo...lo..\n.ll..lllo..loo..",
"baixo": "................\n......l.........\n......llo...l...\n.ll..lllo..loo..",      # assentado: sobe contra a água
"alto":  ".....l.....l....\n.....ll....ll...\n.l...lllo..llo..\n.ll..lllo..loo..",      # puxado para cima: desce
"susto": "......l.......l.\n......ll.....ll.\n..l..lllo..llo..\n.lll.lllo.lloo..",
}
def cabelo(n): return PONTAS[n] + BASE_CABELO
VIDRO_DOR = """
iiiiiiiiii
iikiiiikii
iiikiikiii
.ikiiiiki."""
VIDRO_X = """
ikikiikiki
iikiiiikii
ikikiikiki
.iiiiiiii."""
ROSTOS = {
"feliz": (TOPETE_VIDRO, (7, 12, "wwwww\n.kkk.")),
"dor":   (VIDRO_DOR, (7, 11, ".kkkk.\nkkrrkk\n.kkkk.")),
"x":     (VIDRO_X, (7, 12, ".kkk.\nk...k")),
}
def cabeca(x, y, pontas="base", rosto="feliz"):
    vidro, (bx, by, boca) = ROSTOS[rosto]
    return [P(x - 1, y, SNORKEL_RETO), P(x + 3, y + 8, TOPETE_ROSTO), P(x, y, cabelo(pontas)), P(x + 5, y + 7, vidro),
            P(x + bx, y + by, boca, False)]

# ---------------------------------------------------------------- em pé
CALCAO = "woowoow\nwoowooO\nwo...oO"
TRONCO_PE = "mmmmmmm\nmmmmmmM\nmmmmmmM\n" + CALCAO + "\nMM...mm\nMM...mM\nMM...mM"
PE_TRAS, PE_FRENTE = "..ffF.\nfffFFF", "..fffF.\nffffFFF"
MAO = "mm.mm\nmmmmm\n.MMm."
def em_pe(dy=0, pontas="base"):
    """dy = 1 no fim da expiração: cabeça, braços e faca descem, e os pés ficam no chão."""
    return [P(3, 17, PE_TRAS), P(4, 9 + dy, ".MM\nMM.\n.MM"), P(6, 8, TRONCO_PE), P(10, 17, PE_FRENTE),
            *cabeca(2, -7 + dy, pontas), P(12, 9 + dy, MAO)], (16, 9 + dy)

# ---------------------------------------------------------------- nadando
# Volta da perna: desce atrasando a nadadeira para cima, sobe atrasando a nadadeira para baixo.
PERNA = [      # (y, desenho), com o quadril à direita
(13, "...ffmmm\n.ffffmmm\nfffF....\nfF......"),        # 0 embaixo (pose aprovada)
(11, "....mmmm\n..ffmmmm\nffffF...\nfFF....."),        # 1 subindo
(9,  "...fmmmm\n.fffmmmm\nfffFF...\nfF......"),        # 2 subindo, cruza
(6,  "fff.....\nffffmmmm\n.FFFmmmm"),                  # 3 em cima (pose aprovada)
(6,  "ff......\nffff....\n.fffmmmm\n..FFmmmm"),        # 4 descendo
(8,  "ff......\nffff....\n.fffmmmm\n..FFmmmm"),        # 5 descendo, cruza
]
def perna(fase, longe=False, dx=0, dy=0):
    y, t = PERNA[fase % 6]
    return P(-13 + dx, y + dy, t.replace("m", "M") if longe else t)
CALCAO_NADO = "wwwwww\nwoowoo\nwoowoo\nwOOwOO"
TRONCO_NADO = "mmmmm\nmmmmm\nmmmmm\nMMMMM"
BRACO_NADO = "mmmmmmm.mm\n.mmmmmmmmmm\n...MMMMMmm."
def corpo_nado(fase, dx=0, dy=0, longe=None):
    return [perna(fase + 3 if longe is None else longe, True, dx, dy), perna(fase, False, dx, dy),
            P(-6 + dx, 9 + dy, CALCAO_NADO), P(dx, 9 + dy, TRONCO_NADO)]
def nadando(fase, dy=0, quadril=0, pontas="base"):
    return [*corpo_nado(fase, 0, quadril), *cabeca(2, -5 + dy, pontas), P(5, 12 + dy, BRACO_NADO)], (15, 12 + dy)

# ---------------------------------------------------------------- braçada, mergulho, ataque, dano e morto
# Braçada: o braço de trás puxa a água de cima para trás, e as pernas se recolhem, chutam e se juntam.
BRACO_LONGE = [
(16, 0, "....MM\n...MMM\n...MM.\n..MMM.\n.MMM..\nMMM..."),         # 0 lá na frente, no alto
(7, 12, "MMM.\n.MMM\n.MMM\n..MM\n..MM"),                          # 1 embaixo, no meio da puxada
(-2, 14, "...MMM\n.MMMMM\nMMMM..\nMM...."),                       # 2 atrás, no fim da puxada
(-7, 5, ".....MMM\n..MMMMM.\nMMMMM...\nMM......"),                 # 3 ao lado do corpo, deslizando
]
PERNAS_BRACADA = [      # (longe, perto)
((-11, 10, "fff.MM\nffffMM\n.FFF.."), (-10, 13, "....mmm\nff.mmmm\nffffmm.\n.fFF...")),
((-13, 9, "fff.....\nffffMMMM\n.FFFMMMM"), (-10, 13, "....mmm\n...mmm.\n..ffm..\n.fff...\nffF....\nfF.....")),
((-13, 11, ".....MMM\n..fMMMM.\n.fffM...\nfffF....\nfF......"), (-12, 13, "....mmm\n...mmm.\n..ffm..\n.fff...\nffF....\nfF.....")),
((-13, 11, ".....MMM\n..fMMMM.\nffffM...\nffF....."), (-13, 13, "....mmmm\n...mmmm.\n..fff...\nffffF...\nffF.....")),
]
def bracada(n, pontas):
    longe, perto = PERNAS_BRACADA[n]
    tronco = inclinar([P(-6, 7, CALCAO_NADO), P(0, 7, TRONCO_NADO)], 4, -1, 2)
    return [P(*BRACO_LONGE[n]), P(*longe), P(*perto), *tronco, *cabeca(2, -7, pontas), P(5, 10, BRACO_NADO)], (15, 10)
PERNA_ALTA = "ff.....\nfff....\n.fff...\n..fFm..\n...mmmm\n....mmm"
PERNA_MEIO = "ff......\nffff....\n.fffmm..\n..FFmmmm\n....mmmm"
PERNA_BAIXA = "fff.....\nffffmmmm\n.FFFmmmm"
PERNAS_MERGULHO = [((-12, 0, PERNA_ALTA), (-13, 7, PERNA_BAIXA)), ((-12, 2, PERNA_MEIO), (-13, 5, PERNA_MEIO)),
                   ((-13, 7, PERNA_BAIXA), (-12, 0, PERNA_ALTA))]
BRACO_MERGULHO = "mmmmmmm...\n.mmmmmm.mm\n..MMMmmmmm\n....MMMMmm."
def mergulho(n, pontas):
    longe, perto = PERNAS_MERGULHO[n]
    tronco = inclinar([P(-6, 11, CALCAO_NADO), P(0, 11, TRONCO_NADO)], 4, 1, 2)
    return [P(*longe[:2], longe[2].replace("m", "M")), P(*perto), *tronco, *cabeca(2, -3, pontas), P(5, 14, BRACO_MERGULHO)], (14, 15)
def ataque(fase, avanca, dx, pontas, longe=None):
    braco = "mm" + "m" * avanca + "mmmmm.mm\n.m" + "m" * avanca + "mmmmmmmmm\n..." + "M" * avanca + "MMMMMmm."
    return [*corpo_nado(fase, dx, 0, longe), *cabeca(2 + dx, -5, pontas), P(5 + dx, 12, braco)], (15 + dx + avanca, 12)
SUSTO_PERTO = [(13, 2, ".....mm.mm\n.....mmmmm\n.....mmmm.\n....mmm...\n...mmmm...\nmmmmmM....\n.mMMM....."),
               (13, 6, "......mm.mm\n....mmmmmmm\nmmmmmmmmmm.\n.mmMMMM....")]
SUSTO_LONGE = [(-6, 2, "MM.....\nMMM....\n.MMM...\n..MMMM.\n....MMM"), (-5, 7, "MMM....\nMMMMMM.\n...MMMM")]
def dano(n):
    """Braços e pernas se abrem de uma vez e, no segundo quadro, começam a voltar."""
    mao = [(22, 2), (23, 6)][n]
    return [P(*SUSTO_LONGE[n]), P(-1 + n, 14, "...MMM\n.ffMM.\n.fff..\nffF...\nfF...."),
            P(5, 8, "mmmmmmm\nmmmmmmM\nmmmmmmM\nwoowooO\nwoowooO\nwoo.ooO"), P(10 - n, 14, "mmm....\n.mmmf..\n..mfff.\n...fffF\n....fF."),
            *cabeca(1, -7 + n, "susto", "dor"), P(*SUSTO_PERTO[n])], mao
def morto():
    """De cabeça para baixo, boiando mole, como os peixes derrotados. A sombra já vem trocada de lado."""
    pecas = [P(-13, 6, ".ff.....\nffffMMMM\n.FFfMMMM"), P(-12, 12, "....mmm\n..fffmm\n.fffFm.\nffF...."), P(-6, 9, "wOOwOO\nwoowoo\nwoowoo\nwwwwww"), P(0, 9, "MMMMM\nmmmmm\nmmmmm\nmmmmm"),
             *cabeca(2, -5, "alto", "x"), P(5, 11, "..MMM..\nmmmmmm.\n.mmmmmm\n...mmmm\n....mmm\n....mm.")]
    return [({(x, 13 - y): c for (x, y), c in d.items()}, k) for d, k in pecas], None

# ---------------------------------------------------------------- faca e praia
FACA = """
.....kk.........
....kffkkkkkk...
.kkkkffwwwwwwkk.
krrrkffwwwwwwwwk
kRRRkFFggggggkk.
.kkkkFFggggkk...
....kFFkkkk.....
.....kk........."""
def faca_px(mao):
    """Centro da faca em relação ao centro do colisor, com y para cima. O cabo fica atrás da mão."""
    if not mao: return None
    x, y = mao
    return [x - 3 + 8 - CW // 2, CH // 2 - (y - 3 + 4)]

def agacha():
    return [P(3, 17, PE_TRAS), P(4, 12, "MMmmmmm\nmmmmmmM\nwoowooO\nwoowooO\nwoowoO."), P(9, 14, "mmmmm\nmmmmm\n..MMm"), P(10, 17, PE_FRENTE),
            *cabeca(2, -3, "tras"), P(-2, 11, "....mmm\n..mmmm.\nmmmmM..\nmm.....")]
def salta(): return [*bracada(2, "baixo")[0][1:], P(*BRACO_LONGE[0])]
def vira():
    p = mergulho(1, "alto")[0]
    return [P(9, 14, "MMMMMM...\n..MMMMMM.\n....MMMMM"), *p]
PERNA_RETA = "ff.......\nfff......\n.fff.....\n..fFmm...\n...Fmmm..\n....mmmm.\n.....mmmm"
def cabeca_na_agua():
    tronco = inclinar([P(-5, 20, "wwwwwww\nwoowoow\nwoowoow\nwoowoow\nwoowoow\nwOOwOOw"), P(2, 20, "mmmmm\nmmmmm\nmmmmm\nmmmmm\nMMMMM")], 6, 1, 1)
    return [P(-10, 2, PERNA_RETA.replace("m", "M")), P(-12, 4, PERNA_RETA), *tronco, *cabeca(4, 12, "alto")]
def so_as_pernas():
    return [P(11, 1, "..ff.\n.ffff\n.fffF\n.ffF.\n.MM..\n.MM..\n.MM..\n.MM..\nMMM.."), P(2, 3, "ff...\nfff..\nffff.\n.ffF.\n..mm.\n..mm.\n..mm.\n..mmm\n..mmm"),
            P(5, 11, "woowoow\nwoowooO\nwoowooO\nwoowooO\nwoowooO\nmmmmmmM\nmmmmmmM\nmmmmmmM")]

ANIM = {      # nome: (fps, repete, quadros)
"parado":   (4, True,  [em_pe(0, "base"), em_pe(0, "tras"), em_pe(1, "base"), em_pe(1, "frente")]),
"nadando":  (8, True,  [nadando(0), nadando(1, 0, -1, "tras"), nadando(2, -1, -1, "tras"),
                        nadando(3, -1, -1, "base"), nadando(4, -1, 0, "frente"), nadando(5, 0, 0, "frente")]),
"bracada":  (10, False, [bracada(0, "base"), bracada(1, "baixo"), bracada(2, "baixo"), bracada(3, "tras")]),
"mergulho": (8, True,  [mergulho(0, "alto"), mergulho(1, "tras"), mergulho(2, "alto")]),
"ataque":   (12, False, [ataque(0, 3, 0, "base"), ataque(1, 5, 1, "tras"), ataque(2, 1, 0, "tras")]),
"dano":     (8, False, [dano(0), dano(1)]),
"morto":    (1, False, [morto()]),
}
SEQUENCIA = {"mergulho": [0, 1, 2, 1]}      # o quadro do meio toca na ida e na volta da perna
PE_NA_PRAIA = [em_pe(0, "base")[0], em_pe(1, "tras")[0]]
ENTRADA = [("agacha", agacha()), ("salta", salta()), ("vira", vira()), ("cabeca na agua", cabeca_na_agua()), ("pernas", so_as_pernas()),
           ("respingo", []), ("anel", [])]
