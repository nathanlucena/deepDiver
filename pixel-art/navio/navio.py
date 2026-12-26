"""Navio naufragado, 192x92 px a 32 px por unidade (96x46 px do jogo). Usado pelo montar.py.

Casco de lado, proa à esquerda, quebrado na popa e afundado na areia. As tábuas correm em fiadas: u é a distância da
borda para baixo, em px, e a função linha() diz em que altura cada u passa em cada coluna. Nada é sorteado: a variação
sai de uma conta com semente, e o resultado é sempre o mesmo. As medidas dos comentários são em px da imagem.
"""
import math, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(ARTE, "peixes", "comum"))
from motor_a2 import *

W, H = 192, 92
# ---------------------------------------------------------------- cores: da paleta do guia ou entre dois tons dela
FUNDO, DENTRO, CLARAO = "#292848", "#34345c", "#4b4f7d"              # escuro de dentro do casco
MAD = ["#451e32", "#6e2130", "#7c3630", "#8a4a30", "#a1653e", "#b87f4c", "#cf9c5a"]      # madeira: da junta à quina
LATAO = ["#8c6228", "#b98a2e", "#e3b96c", "#f9e6a6"]
FERRO = ["#4b4f7d", "#54627f", "#8fa3b8", "#bccbd5"]
PANO = ["#4b4f7d", "#8fa3b8", "#bccbd5", "#e8f4f2"]
FOLHA = ["#14353d", "#1f6e5a", "#3da86a", "#a6dc6a"]
AREIA = ["#b87f4c", "#cf9c5a", "#e3b96c", "#f0d28a", "#f9e6a6"]      # a mesma de cenario/piso.py


def acaso(i, j=0, s=0):
    """Número de 0 a 1 que depende só dos inteiros dados."""
    n = (i * 374761393 + j * 668265263 + s * 2147483647 + 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 16)) * 2246822519) & 0xffffffff
    return ((n ^ (n >> 15)) & 0xffffff) / 0xffffff


def pontos(pares, x):
    """Linha quebrada pelos pontos (x, y)."""
    for (a, p), (b, q) in zip(pares, pares[1:]):
        if a <= x <= b: return p + (q - p) * (x - a) / ((b - a) or 1)
    return pares[0][1] if x < pares[0][0] else pares[-1][1]


def escurece(T, q, n=1):
    """Desce n tons de madeira no pixel q."""
    c = T.p.get(q)
    if c in MAD: T.por(*q, MAD[max(0, MAD.index(c) - n)])


# ---------------------------------------------------------------- casco
def linha(u, x):
    """Altura em que a linha u passa na coluna x. As de baixo são mais retas, e por isso os degraus não se alinham."""
    k = 1 - .16 * max(0, (62 - x) / 46)                              # as fiadas fecham na proa
    curva_ = -(14 - .11 * u) * ((94 - x) / 78) ** 2 if x < 94 else (2.4 + .03 * u) * ((x - 94) / 60) ** 2
    return math.floor(42.5 + u * k + curva_ + .33 * math.sin(u * 1.7))
def roda(y): return 17 + 36 * (max(0, y - 28) / 63) ** 1.55           # a curva da proa

# fiadas: (u de cima, tom, x onde a tábua quebra na popa, emendas). A segunda é a cinta, a viga grossa que salta do casco
FIADAS = [(4, 3.3, 146, (63, 116)), (10, 4.5, 158, (90,)), (16, 3.1, 151, (46, 99, 141)), (22, 2.9, 146, (66, 92)), (28, 2.6, 154, (80, 142)),
          (34, 2.3, 160, (52, 95)), (40, 1.9, 156, (74, 138)), (46, 1.6, 162, ()), (52, 1.4, 165, ())]
CINTA = 1
LASCA = [(0, 2, 3, 1, -1, -2), (-2, 0, 1, 3, 2, 0), (1, 3, 1, 0, -2, -1), (-1, -2, 0, 2, 4, 1)]      # ponta quebrada, linha a linha
# o rasgo desce na diagonal até a areia: (fiada, começo, fim)
RASGO = {2: (118, 126), 3: (111, 131), 4: (105, 128), 5: (100, 123), 6: (97, 119), 7: (95, 115), 8: (94, 112)}


def fiada(x, y):
    """(fiada, linha dentro dela) no ponto; a borda é a fiada -1."""
    if y < linha(0, x): return None
    if y < linha(4, x): return -1, y - linha(0, x)
    for i, (u, *_) in enumerate(FIADAS):
        if linha(u, x) <= y < linha(u + 6, x): return i, y - linha(u, x)
    return None


def fim_da_tabua(i, q): return FIADAS[i][2] + LASCA[i % 4][min(q, 5)]


def casco(T):
    m, furo, tras = {}, set(), set()
    for y in range(H):
        for x in range(int(roda(y)), W):
            f = fiada(x, y)
            if not f or x + .5 < roda(y): continue
            i, q = f; j = max(i, 0)
            if x < (150 + (0, 2, 1, -1)[min(q, 3)] if i < 0 else fim_da_tabua(i, q)): m[x, y] = f
            if i in RASGO:
                a, b = RASGO[i]
                if a + LASCA[(i + 1) % 4][min(q, 5)] <= x < b - LASCA[(i + 2) % 4][min(q, 5)]: furo.add((x, y)); del m[x, y]
            if j >= 2 and x >= 138 and x < 156 + 1.6 * j + (0, 1, 3, 2, 1, 0)[(y + j) % 6] and (x, y) not in m: tras.add((x, y))
    # o outro bordo, visto pela quebra da popa: tábuas no escuro
    T.contorno(tras | set(m))
    for x, y in tras: T.por(x, y, FUNDO if fiada(x, y)[1] in (0, 5) else DENTRO)
    for x, y in tras:
        if any((x - a, y) in m or (x - a, y - 1) in m for a in (1, 2)) or (x, y - 1) in m: T.por(x, y, K)
    T.linhas |= {MAD[0]}
    for (x, y), (i, q) in m.items():
        if i < 0: T.por(x, y, (MAD[6] if x < 112 else MAD[5], MAD[5] if x < 104 else MAD[4], MAD[3], MAD[0])[min(q, 3)]); continue
        _, tom, _, emendas = FIADAS[i]; n = sum(x >= e for e in emendas); ultima = linha(FIADAS[i][0] + 6, x) - 1 == y
        t = tom + (.4 if n == 0 else 0) - (.4 if x > 138 and n else 0) + .9 * (acaso(i, n, 3) - .5)
        b = max(1, min(5, round(t)))
        if ultima: T.por(x, y, K if i == CINTA else MAD[0]); continue
        if x in emendas: T.por(x, y, MAD[0]); continue
        if q == 0: c = b - 1 if i in (0, CINTA + 1) else b + 1 if acaso((x + 5 * i) // 9, i, 5) < .7 or x - 1 in emendas else b
        elif q == 1 and i == CINTA: c = b
        elif q >= 4: c = b - 1
        else: c = b
        T.por(x, y, MAD[max(1, min(6, c))])
    # veios: riscos curtos no sentido da tábua, e um nó de vez em quando
    for i in range(len(FIADAS)):
        for k in range(11):
            x0 = 22 + 13 * k + int(9 * acaso(k, i, 7)); n = 5 + int(8 * acaso(k, i, 8)); q = 1 + int(3 * acaso(k, i, 9))
            if acaso(k, i, 11) < .25: continue
            for x in range(x0, x0 + n):
                y = linha(FIADAS[i][0], x) + q
                if m.get((x, y)) == (i, q) and T.p.get((x, y)) in MAD[2:]: escurece(T, (x, y))
    # pinos de ferro na cinta
    for x in (30, 44, 58, 72, 86, 100, 114, 128, 149):
        y = linha(FIADAS[CINTA][0], x) + 1
        if m.get((x, y), (0,))[0] == CINTA: T.pinta({(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}, FERRO[1]); T.ponto(x, y, FERRO[3])
    # a peça da frente, que fecha a proa
    for x, y in m:
        d = x - math.ceil(roda(y) - .5)
        if d < 5 and m[x, y][0] >= 0: T.por(x, y, (MAD[6] if y < 60 else MAD[5], MAD[5] if y < 72 else MAD[4], MAD[4] if y < 72 else MAD[3], MAD[3] if y < 72 else MAD[2], MAD[0])[max(0, d)])
    return m, furo


def rasgo(T, furo):
    """Por dentro do rasgo: escuro, com as cavernas do outro lado e a espessura das tábuas acesa embaixo."""
    T.pinta(furo, FUNDO)
    for x0 in (102, 113, 124):
        for x, y in furo:
            d = x - x0 - round(1.6 * math.sin((y - 56) / 11))
            if 0 <= d < 5: T.por(x, y, (CLARAO, DENTRO, DENTRO, DENTRO, K)[d])
    for x, y in furo:
        if (x, y - 1) not in furo or (x, y - 2) not in furo or (x - 1, y) not in furo: T.por(x, y, K)
    for x, y in furo:
        if (x, y + 1) not in furo and T.p.get((x, y + 1)): T.por(x, y + 1, MAD[5])


def vigia(T, cx, cy):
    """Vigia redonda, com aro de latão e vidro escuro."""
    T.carimbo(cx - 5, cy - 5, ["...kkkkk...", "..kaYyybk..", ".kYykkkybk.", "kaykddDkybk", "kYkdnndDkbk", "kykdnddDkbk", "kykddddDkbk", "kbykDDDkbck", ".kbbkkkbck.", "..kcbbcck..", "...kkkkk..."],
              {"k": K, "a": LATAO[2], "Y": LATAO[3], "y": LATAO[2], "b": LATAO[1], "c": LATAO[0], "d": DENTRO, "D": FUNDO, "n": CLARAO})


def ancora(T, x, y):
    """Âncora pendurada na proa, com o cepo de madeira."""
    for j in range(int(y - linha(0, x + 7))): T.por(x + 7, y - j, FERRO[2] if j % 3 else K)
    T.carimbo(x, y, ["......kkk......", ".....kabck.....", ".....kbkck.....", ".....kabck.....", "..kkkkkbkkkkk..", ".kLuuumbmmmuMk.", "..kkkkkbkkkkk..", "......kbk......", "......kbk......", "......kbk......",
                     "..k...kbk...k..", ".kak..kbk..kbk.", "kabbk.kbk.kbbck", "kkbkk.kbk.kkbkk", ".kabk.kbk.kbck.", "..kabkkbkkbck..", "...kabbbbbck...", "....kkbbbkk....", "......kkk......"],
              {"k": K, "a": FERRO[3], "b": FERRO[2], "c": FERRO[1], "L": MAD[6], "u": MAD[5], "m": MAD[4], "M": MAD[3]})


def escada(T, x0):
    """Escada de corda, caída da borda até a areia, com um degrau partido."""
    y0 = linha(0, x0)
    for y in range(y0, H):
        d = round(.8 * math.sin((y - y0) / 9)); a, b = x0 + d, x0 + 8 + d
        for x in (a, b): T.por(x, y, LATAO[2] if (y - y0) % 4 < 2 else LATAO[0]); T.por(x + 1, y, MAD[0])
        if (y - y0) % 7 != 6: continue
        for x in range(a - 1 if y - y0 != 27 else b - 3, b + 2): T.por(x, y, MAD[6] if x < b - 2 else MAD[5]); T.por(x, y + 1, MAD[0])


# ---------------------------------------------------------------- mastro, verga, vela e cabos
def verga_y(x): return 17 - (x - 64) // 8                              # um degrau a cada 8 px


def mastro(T):
    m, v, t, _ = tubo([(95, 46, 4.4), (98, 26, 4), (103, 0, 3.6)])
    topo = {99: 6, 100: 4, 101: 5, 102: 2, 103: 1, 104: 3, 105: 7, 106: 10, 107: 12}
    m = {(x, y) for x, y in m if y >= topo.get(x, 0) and y < 46}
    T.parte(m, MAD[1:6], v=v, cortes=(-.02, .3, .6, .86))
    for x0, y0, n in ((99, 24, 9), (102, 21, 8), (97, 35, 7), (103, 5, 6)):
        for i in range(n):
            if (x0 - i // 6, y0 + i) in m: escurece(T, (x0 - i // 6, y0 + i))
    for y0 in (31, 32, 38, 39):                                        # cintas de ferro
        l = sorted(x for x, y in m if y == y0)
        for i, x in enumerate(l): T.por(x, y0, FERRO[3 if i in (1, 2) and y0 in (31, 38) else 2 if i < 4 else 1 if i < len(l) - 1 else 0])
        if y0 in (32, 39): [escurece(T, (x, y0 + 1)) for x in l]


def verga(T):
    m = {}
    for x in range(64, 140):
        a = 1 if x < 66 or x > 135 else 0; y0 = verga_y(x) - 2
        for j in range(a, 5): m[x, y0 + j] = j
    T.contorno(set(m))
    for (x, y), j in m.items():                                        # as faixas de luz trocam de linha fora dos degraus da borda
        a = y - (15 - (x - 60) / 8); T.por(x, y, MAD[1] if j == 4 else MAD[6] if a < .3 and 68 < x < 112 else MAD[5] if a < 1.4 else MAD[4] if a < 2.7 else MAD[3])
    for x0 in (70, 81, 92, 111, 121, 130):                             # amarras da vela
        for x in (x0, x0 + 1):
            for j in range(5): T.por(x, verga_y(x) - 2 + j, LATAO[2] if j < 2 else LATAO[1] if j < 4 else LATAO[0])
    for j in range(7):                                                 # a corda que prende a verga ao mastro
        for i in (0, 1): T.por(98 + j + i, verga_y(100) + 3 - j, LATAO[2 - i]); T.por(104 - j + i, verga_y(100) + 3 - j, LATAO[1 - i])


def vela(T, x0, x1, barra, s):
    """Pano rasgado, preso à verga. barra: pontos (x, comprimento) da ponta de baixo."""
    m = {}
    for x in range(x0, x1):
        y0 = verga_y(x) + 3; n = round(pontos(barra, x))
        for j in range(n): m[x, y0 + j] = j / max(1, n)
    T.contorno(set(m)); cor = {}
    for (x, y), t in m.items():
        j = y - verga_y(x) - 3
        f = math.sin(2 * math.pi * (x + s - j * .16) / 10.5)
        v = 1.15 + 1.55 * f - (1.2 if j < 2 else 0) - (.7 if t > .82 else 0)
        cor[x, y] = max(0, min(3, round(v)))
    for _ in range(3):
        for (x, y), c in list(cor.items()):
            viz = [cor[x + a, y + b] for a, b in V8 if (x + a, y + b) in cor]
            if len(viz) > 3 and viz.count(c) <= 2: cor[x, y] = max(sorted(set(viz)), key=viz.count)
    for q, c in cor.items(): T.por(*q, PANO[c])


def cabo(T, a, b, barriga):
    """Corda solta de a até b, caída no meio. Só aparece onde ainda não há desenho."""
    for q in risco([(a[0] + (b[0] - a[0]) * t / 40, a[1] + (b[1] - a[1]) * t / 40 + barriga * 4 * (t / 40) * (1 - t / 40)) for t in range(41)], False):
        if q not in T.p: T.por(*q, LATAO[0])


def gurupes(T):
    """O mastro curto da proa, com a ponta quebrada e as voltas de corda."""
    m, v, _, _ = tubo([(29, 32, 2.8), (4, 19.5, 2)]); m -= {(2, 17), (2, 18), (3, 17), (2, 20)}; T.parte(m, MAD[1:3] + MAD[4:7], v=v, cortes=(-.02, .28, .55, .84))
    for x0 in (12, 15): T.linha([(x0 + 1, x0 / 2 + 15), (x0 - 1, x0 / 2 + 21)], LATAO[2], m)


def beque(T):
    """O entalhe curvo que liga a roda da proa ao gurupés. Vem depois do casco e só ganha contorno do lado da água."""
    m = cheio(curva([(10, 26, 1), (12, 30), (15.5, 34), (18.5, 41, 1), (21, 38, 1), (18, 27.5, 1)]))
    T.contorno(m, onde=lambda x, y: (x, y) not in T.p)
    for x, y in m: T.por(x, y, MAD[6] if (x - 1, y) not in m else MAD[5] if (x - 2, y) not in m else MAD[3] if (x + 1, y) in m else MAD[1])


def cabeco(T, x, y):
    """O toco onde o gurupés se amarra."""
    T.carimbo(x, y, [".kkkk.", "kLLuMk", "kuummk", ".kkkk.", ".kumk.", ".kumk.", ".kumk.", ".kumk."], {"k": K, "L": MAD[6], "u": MAD[5], "m": MAD[4], "M": MAD[3]})


# ---------------------------------------------------------------- popa: cavernas soltas na areia
def cavernas(T):
    """Vigas de duas faces: a da esquerda pega a luz. As pontas de cima caem em diagonal, como a borda que falta."""
    def tabua(x0, x1, y, dy=0):                                        # as tábuas que ainda as unem
        m = {(x, y + j + round((x - x0) * dy)) for x in range(x0, x1) for j in range(4) if x < x1 - (0, 1, 3, 2)[j]}; T.contorno(m)
        for x, q in m: T.por(x, q, (MAD[5], MAD[4], MAD[3], MAD[1])[q - y - round((x - x0) * dy)])
    for pts, larg in ((((184, 70), (186.5, 78), (186, 93)), 4), (((173, 57), (177, 67), (178, 79), (176, 93)), 5), (((161, 46), (166, 57), (168, 70), (167, 82), (165, 93)), 5)):
        m = {}
        for x, y in curva(pts, False, 60):
            for i in range(larg): m[math.floor(x) + i, math.floor(y)] = i / larg
        topo = min(y for _, y in m); m = {(x, y): t for (x, y), t in m.items() if y - topo >= (2, 0, 1, 3, 4)[min(4, int(t * larg))]}
        T.contorno(set(m))
        for (x, y), t in m.items(): T.por(x, y, MAD[6] if t == 0 and y < topo + 22 else MAD[5] if t < .4 else MAD[4] if t < .6 else MAD[2] if t < .8 else MAD[1])
        if larg == 5 and pts[0][0] == 173: tabua(150, 184, 78)
    tabua(150, 172, 63, .1)


# ---------------------------------------------------------------- plantas
def musgo(T, x0, x1, topo, s, longo=9):
    """Franja de algas pendurada numa quina. topo(x): a linha de onde ela cai."""
    alt = {}; x = x0
    while x < x1:                                                      # mechas de 2 ou 3 px, de comprimentos variados
        l = 2 + int(2 * acaso(x, s, 4)); meio = 1 - abs((x + l / 2 - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2
        n = 2 + round(longo * (.25 + .75 * acaso(x, s, 1)) * meio)
        for i in range(l): alt[x + i] = max(1, n - (2 if i == l - 1 else i == 0)), i == l - 1
        x += l
    for x, (n, _) in alt.items(): T.por(x, topo(x) + n, FOLHA[0])
    for x, (n, dobra) in alt.items():
        for j in range(n): T.por(x, topo(x) + j, FOLHA[0] if dobra and j > 1 else FOLHA[3] if j == 0 and acaso(x // 4, s, 2) > .4 else FOLHA[2] if j < max(2, n * .6) else FOLHA[1])


def capim(T, folhas):
    """Folhas finas e curvas que saem da areia, como a alga do cenário. folhas: (x do pé, y do pé, ida do meio, ida da ponta, altura)."""
    for x, y, meio, ponta, h in folhas:
        m, v, t, lado = tubo([(x, y + 4, 1.7), (x + meio, y - h * .4, 1.6), (x + ponta * .6 + meio * .3, y - h * .75, 1.2), (x + ponta, y - h, .5)]); T.contorno(m, FOLHA[0])
        for q in m: T.por(*q, FOLHA[2] if lado[q] < -.05 and t[q] > .3 else FOLHA[1])


def cracas(T, lugares):
    for x, y in lugares: T.carimbo(x, y, ["..a...", ".abca.", "abcabc", ".c.cc."], {"a": FERRO[3], "b": FERRO[2], "c": FERRO[1]})


def lanterna(T, x, y):
    """Lampião apagado, pendurado na ponta da verga."""
    T.carimbo(x, y, ["...b...", "...c...", "..kkk..", ".kaybk.", "kkkkkkk", ".knddk.", "kyndDbk", "kyddDbk", ".kdDDk.", "kkkkkkk", ".kybck.", "..kkk.."],
              {"k": K, "a": LATAO[3], "y": LATAO[2], "b": LATAO[1], "c": LATAO[0], "n": FERRO[2], "d": FERRO[0], "D": DENTRO})


# ---------------------------------------------------------------- areia
MONTE = [(4, 0), (14, 1.5), (26, 3), (38, 5), (50, 8), (64, 9), (78, 7), (92, 5), (106, 5), (120, 7), (134, 10), (148, 11), (160, 9), (172, 6), (182, 3), (191, 0)]


def monte():
    c = curva(MONTE, False, 12); return {x: max(0, round(pontos(c, x + .5))) for x in range(W)}


def areia(T, alt):
    for x, n in alt.items():                                           # sombra do contato, na madeira
        for j, d in ((1, 2), (2, 1), (3, 1)): escurece(T, (x, H - n - j), d)
    for x, n in alt.items():
        for j in range(n):
            sobe = alt.get(x + 3, 0) - alt.get(x - 3, 0)
            luz = 2 if sobe >= 0 else 1
            T.por(x, H - n + j, AREIA[4 if j < luz else 3 if j < luz + 1 else 2])
    for k in range(60):                                                # grão fino, de 2 px, como no piso
        x = 6 + 3 * k + int(3 * acaso(k, 1, 20)); n = alt.get(x, 0)
        if n < 5 or x > W - 8: continue
        y = H - n + 3 + int((n - 3) * acaso(k, 2, 20))
        for i in (0, 1):
            if T.p.get((x + i, y)) == AREIA[2]: T.por(x + i, y, AREIA[1 if acaso(k, 3, 20) < .55 else 3])


def limpa(T):
    """Tira a quina que sobra no contorno de fora e dá ao pixel sozinho a cor da vizinhança, dentro do mesmo material."""
    vazio = lambda q: q not in T.p and 0 <= q[1] < H
    for x, y in sorted(q for q in T.traco if T.p.get(q) == K):
        viz = [(x + a, y + b) for a, b in V4]
        if any(map(vazio, viz)) and all(vazio(q) or T.p.get(q) == K for q in viz): del T.p[x, y]
    for familia in (MAD[1:], PANO):
        for _ in range(2):
            troca = {}
            for (x, y), c in T.p.items():
                if c not in familia or (x, y) in T.brilho: continue
                viz = [T.p.get((x + a, y + b)) for a, b in V8]; op = [v for v in viz if v in familia]
                if c not in viz and len(op) > 2: troca[x, y] = max(sorted(set(op)), key=op.count)
            T.p.update(troca)


def navio():
    T = Tela(W, H)
    cabo(T, (7, 20), (99, 9), 9); cabo(T, (105, 14), (143, 43), 5)
    gurupes(T); cavernas(T); mastro(T)
    vela(T, 69, 95, [(69, 6), (72, 13), (75, 10), (79, 18), (83, 20), (86, 15), (89, 19), (92, 12), (95, 7)], 0)
    vela(T, 109, 132, [(109, 6), (112, 13), (115, 20), (119, 24), (122, 16), (125, 18), (128, 9), (132, 4)], 4); lanterna(T, 134, 12)
    verga(T)
    m, furo = casco(T); rasgo(T, furo); beque(T)
    for x in (58, 73, 88): vigia(T, x, linha(22, x) + 1)
    b = lambda x: linha(0, x)
    cabeco(T, 28, 26); ancora(T, 31, 45); escada(T, 134)
    musgo(T, 50, 66, b, 1, 7); musgo(T, 84, 91, b, 2, 5); musgo(T, 114, 131, b, 3, 12)
    alt = monte()
    capim(T, ((74, H - 7, 1, 6, 9), (64, H - 8, -2, -5, 11), (69, H - 8, 1, -1, 17), (152, H - 10, 2, 5, 9), (147, H - 10, -1, 1, 15)))
    cracas(T, ((90, 75), (53, 74), (127, 74)))
    areia(T, alt); limpa(T)
    return T
