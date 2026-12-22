"""Os dois peixes quadro a quadro (DIVE-52), em peças. Cada peça é só a cor; o contorno de 1 px sai sozinho.

O quadro 0 do nado é a pose aprovada em proporcao/pecas.py, e as peças vêm de lá. Aqui ficam só as partes
que se mexem (cauda, nadadeiras, mandíbula) e os três quadros da derrota.
"""
import math, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI)
for p in ("proporcao", "protagonista", "protagonista/animacoes", "icones"): sys.path.insert(0, os.path.join(ARTE, p))
from pecas import PASSIVO, AGRESSIVO_B, COR_PASSIVO, COR_AGRESSIVO
from topete import P, montar, mover

# ---------------------------------------------------------------- movimento
BALANCO = [0, 0, -1, -1, -1, 0]                             # corpo inteiro: no máximo 1 px
def abanar(peca, fase, raiz, forca, encolhe=0, atraso=.16):
    """A cauda varre para cima e para baixo: a raiz puxa, e a ponta chega atrasada.

    Cada coluna anda inteira, sem girar os pixels. encolhe tira colunas perto da raiz: a cauda aponta
    para o lado de quem olha nos extremos da batida."""
    d, k = peca; ponta = min(x for x, _ in d); s = {}
    tira = {raiz - 1 - i for i in range(encolhe)}
    for (x, y), c in d.items():
        if x in tira: continue
        nx = x + (encolhe if x < min(tira, default=-99) else 0)
        dist = (raiz - x) / (raiz - ponta)
        dy = round(forca * dist * math.sin(fase * math.pi / 3 + atraso * (x - ponta))) if fase else 0
        s[nx, y + dy] = c
    return s, k
def inclinar_tudo(pecas, eixo, por):
    """Focinho para cima: uma linha a cada `por` colunas, em degraus iguais. Peça pequena (olho, boca) sobe inteira."""
    r = []
    for d, k in pecas:
        a, b = min(x for x, _ in d), max(x for x, _ in d); junto = (a + b) // 2 if b - a < 6 else None
        r.append(({(x, y - ((x if junto is None else junto) - eixo) // por): c for (x, y), c in d.items()}, k))
    return r
def virar(pecas, soma, luz, dorsal):
    """De barriga para cima, com a luz refeita: a barriga clareia e as costas escurecem. dorsal: troca só da primeira peça."""
    return [({(x, soma - y): (luz if n else dorsal).get(c, c) for (x, y), c in d.items()}, k) for n, (d, k) in enumerate(pecas)]
def branco(g): return ["".join(c if c in ".k" else "W" for c in l) for l in g]

# ---------------------------------------------------------------- peixe passivo
DORSAL_P = ["....yyyyy..\n..yyyooooo.\n.yyoooooooo\nyoooooooooo", "...yyyyy...\n.yyyyooooo.\n.yyoooooooo\nyoooooooooo",
            "...yyyyy...\n.yyyyoooo..\nyyyoooooooo\nyoooooooooo"]
VENTRE_P = ["oooooo\nooooo.\n.ooo..\n..o...", "oooooo\nooooo.\n.oo...\n.o....", "oooooo\nooooo.\n..oo..\n...o.."]
PEITO_P = ["YY.\nyyY\n.yy", "YYY\n.yy\n..y", "YY.\nyY.\nyyY\n.y.", "YY.\nyyY\n.yy"]
def passivo(fase, rosto="vivo", dorsal=None, ventre=None, peito=None):
    d = [0, 1, 2, 1, 0, 0][fase] if dorsal is None else dorsal
    v = [0, 1, 1, 0, 2, 2][fase] if ventre is None else ventre
    q = [0, 2, 2, 3, 1, 1][fase] if peito is None else peito
    r = []
    for n, (x, y, t, *s) in enumerate(PASSIVO):
        if n == 0: t = DORSAL_P[d]
        if n == 1: t = VENTRE_P[v]
        if n == 10: t = PEITO_P[q]
        if rosto == "x":
            if n == 6: t = "wwww.\nwkwkw\nwwkww\nwkwkw\nwwww."
            if n == 7: continue                    # brilho do olho
            if n == 9: x, y, t = 18, 12, "kk\nkk"   # boca aberta
        p = P(x, y, t, not s)
        if n == 2: p = abanar(p, fase, 6, 3.2, [0, 0, 1, 0, 0, 1][fase])
        r.append(p)
    return mover(r, 0, BALANCO[fase])

# ---------------------------------------------------------------- peixe agressivo
DORSAL_A = [AGRESSIVO_B[0][2], "L...L....L.....\nLrR.LrR..LrR...\n.LrrRrrR..rrR..\n..rrrrrrrrrrrrr\n..rrrrrrrrrrrrr",
            "..L...L....L...\n.LrR.LrR..LrR..\n..rrR.rrR..rrR.\n..rrrrrrrrrrrrr\n..rrrrrrrrrrrrr"]
VENTRE_A = ["RrRRR\nRRRR.\n.RRR.\n..R..", "RrRRR\nRRRR.\nRRR..\n.R...", "RrRRR\nRRRR.\n.RRR.\n...R."]
PEITO_A = ["RR.\nrRR\nrR.", "RRR\nrRR\n.R.", "RR.\nrR.\nrRR\n.R."]
MANDIBULA = [0, 0, 1, 2, 2, 1]
def queda(x, abre):
    """Quanto a mandíbula desce em cada coluna: a dobradiça fica atrás, e a ponta abre mais."""
    return 0 if x < 14 else round(abre * min(1, (x - 12) / 7))
def abrir_boca(d, abre):
    s = {}; fundo = {}
    for (x, y), c in d.items():
        if c == "A": fundo[x] = max(fundo.get(x, 0), y)
    for (x, y), c in d.items():
        baixo = y > fundo[x] if x in fundo else x >= 24 and y >= 14
        s[x, y + (queda(x, abre) if baixo else 0)] = c
    for x, y in fundo.items():
        for j in range(1, queda(x, abre) + 1): s[x, y + j] = "A"
    return s
def agressivo(fase, rosto="vivo", abre=None, dorsal=None, ventre=None, peito=None):
    abre = MANDIBULA[fase] if abre is None else abre
    d = [0, 1, 1, 0, 2, 2][fase] if dorsal is None else dorsal
    v = [0, 1, 1, 0, 2, 2][fase] if ventre is None else ventre
    q = [0, 2, 2, 0, 1, 1][fase] if peito is None else peito
    r = []
    for n, (x, y, t, *s) in enumerate(AGRESSIVO_B):
        if n == 0: t = DORSAL_A[d]
        if n == 1: t = VENTRE_A[v]
        if n == 8: t = PEITO_A[q]
        if n == 7 and rosto == "x":
            r.append(P(17, 6, ".555.\n5k5k5\n55k55\n5k5k5\n.555.")); continue
        px, k = P(x, y, t, not s)
        if n == 2: px, k = abanar((px, k), fase, 6, 3.2, [0, 0, 1, 0, 0, 1][fase])
        if n == 3: px = abrir_boca(px, abre)
        if n in (5, 6): px = {(a, b + queda(a, abre)): c for (a, b), c in px.items()}      # dentes de baixo
        r.append((px, k))
    return mover(r, 0, BALANCO[fase])

# ---------------------------------------------------------------- peixe-espada (DIVE-96)
# Costas azul-escuras, barriga prateada e um bico cor de osso de 18 px: o bico é a parte que só dá dano, e
# o comprimento dele passa do alcance da faca (0,74 unidade, 12 px, à frente do mergulhador).
COR_ESPADA = {"k": "#1b1a33 contorno", "D": "#24507e costas", "m": "#3f7fb8 costas luz", "s": "#c4d8e6 barriga",
              "S": "#eef6fa barriga luz", "g": "#7f9cb4 barriga sombra", "v": "#2a2f63 nadadeira",
              "V": "#4b56a8 nadadeira luz", "b": "#e6dfc2 bico", "B": "#a59a78 bico sombra", "w": "#e8f4f2 olho"}
ESPADA = [
 (14, -1, "..vv.....\n.vVv.....\n.vVVv....\nvVVVvv...\nvvvvvvvvv"),                        # 0 vela
 (0, 3, "vv......\n.vV.....\n..vVv...\n...vvvvv\n....vvvv\n...vvvvv\n..vvv...\n.vv.....\nvv......"),  # 1 cauda
 (8, 4, """
.....DDDDDDDDDDDDD........
...DDmmmDDDDDDDDDDDD......
.DDmmmmmmDDDDDDDDDDDDD....
DDDDDDDDDDDDDDDDDDDDDDDDD.
ssssssssssssssssssssssssss
sSSSSSSSSSSSssssssssssssss
ssssssssssssssssssssssss..
..gggssssssssssssssssg....
.....ggggggggggggggg......"""),                                                             # 2 corpo
 (34, 7, "bbbbbbbbbbbbbbbbbb\nBBBBBBBBBBBBBB...."),                                          # 3 bico
 (22, 10, "vv.\n.vV\n..v"),                                                                   # 4 nadadeira do peito
 (27, 5, "www\nwkk\nwkk", False),                                                              # 5 olho
 (30, 9, "kkk", False),                                                                        # 6 boca
]
VELA_E = [ESPADA[0][2], "...vv....\n..vVv....\n.vVVv....\nvVVVvv...\nvvvvvvvvv", ".vv......\n.vVv.....\n.vVVv....\nvVVVvv...\nvvvvvvvvv"]
PEITO_E = ["vv.\n.vV\n..v", "vvv\n.vV\n...", "vv.\nvV.\n.v."]
def espada(fase, rosto="vivo", vela=None, peito=None):
    a = [0, 1, 1, 0, 2, 2][fase] if vela is None else vela
    q = [0, 1, 1, 0, 2, 2][fase] if peito is None else peito
    r = []
    for n, (x, y, t, *s) in enumerate(ESPADA):
        if n == 0: t = VELA_E[a]
        if n == 4: t = PEITO_E[q]
        if n == 5 and rosto == "x": t = "kwk\nwkw\nkwk"
        p = P(x, y, t, not s)
        if n == 1: p = abanar(p, fase, 8, 2.4, [0, 0, 1, 0, 0, 1][fase])
        r.append(p)
    return mover(r, 0, BALANCO[fase])

# ---------------------------------------------------------------- quadros
# colisor: (x, y, largura, altura) no quadro. O centro dele é o centro do quadro, que é o pivô da Unity.
PEIXES = {
"peixe-passivo": {
    "quadro": (32, 24), "origem": (3, 3), "colisor": (7, 5.5, 18, 13), "fps": 6, "cor": COR_PASSIVO, "aprovado": "peixe-passivo",
    "nadando": [passivo(i) for i in range(6)],
    "dano": [passivo(0), inclinar_tudo(passivo(1, "x", 2, 0, 1), 12, 8), virar(passivo(4, "x", 1, 0, 2), 17, {"Y": "o", "o": "Y", "b": "B", "B": "b"}, {"y": "o", "o": "y"})]},
"peixe-agressivo": {
    "quadro": (40, 32), "origem": (3, 5), "colisor": (9.5, 8, 21, 16), "fps": 8, "cor": COR_AGRESSIVO, "aprovado": "peixe-agressivo-b",
    "nadando": [agressivo(i) for i in range(6)],
    "dano": [agressivo(0, abre=2), inclinar_tudo(agressivo(1, "x", 3, 2, 0, 1), 14, 8), virar(agressivo(4, "x", 2, 1, 0, 2), 21, {"L": "R", "R": "L"}, {"L": "R", "R": "r"})]},
# bico: x 34 a 51 das peças, 18 px à frente do corpo. O colisor é só o corpo; o do bico fica no prefab.
"peixe-espada": {
    "quadro": (68, 24), "origem": (13, 4), "colisor": (21, 7.5, 26, 9), "fps": 8, "cor": COR_ESPADA, "aprovado": None,
    "bico_px": (47, 11, 18, 2),
    "nadando": [espada(i) for i in range(6)],
    "dano": [espada(0), inclinar_tudo(espada(1, "x", 2, 0), 21, 8), virar(espada(4, "x", 2, 1), 14, {"D": "g", "m": "s", "s": "D", "S": "m", "g": "D"}, {})]},
}
def grades(nome):
    """Os quadros em texto: 6 de nado e 3 de derrota. O primeiro da derrota é o clarão."""
    f = PEIXES[nome]; m = lambda p: montar(p, *f["quadro"], *f["origem"])
    d = [m(p) for p in f["dano"]]
    return [m(p) for p in f["nadando"]], [branco(d[0]), *d[1:]]
