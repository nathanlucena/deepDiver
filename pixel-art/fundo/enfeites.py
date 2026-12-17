"""Enfeites animados, cardumes e raios de luz do fundo (DIVE-56).

Cada peça é (nome, andar, quadros por segundo, ordem dos quadros, paleta, quadros). Nenhuma tem contorno.
"""
import math
from cenas import BAYER
vazio = lambda w, h: [["."] * w for _ in range(h)]
def ponto(g, x, y, s):
    if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = s
juntar = lambda g: ["".join(l) for l in g]

# ---------------------------------------------------------------- plantas, 4 quadros
def balanco(fase, v, forca, onda):
    """Desvio para o lado: zero na raiz, maior na ponta, com a onda subindo pela planta."""
    return forca * v ** 1.2 * math.sin(fase * math.pi / 2 - v * onda)
def alga_folhas(f, w=16, h=38):
    """Alga alta do recife: talo fino com folhas dos dois lados."""
    g = vazio(w, h)
    for y in range(h):
        x = round(w / 2 - 1 + balanco(f, y / h, 3, 2.6)); yy = h - 1 - y
        if y > 3 and y % 5 == 0:
            lado = 1 if y % 10 else -1; n = 4 if y < h * .75 else 3
            for i in range(1, n + 1):
                ponto(g, x + lado * i + (lado > 0), yy - i // 2, "l" if lado < 0 else "m")
                if i < n: ponto(g, x + lado * i + (lado > 0), yy - i // 2 + 1, "m" if lado < 0 else "s")
        ponto(g, x, yy, "m")
        if y < h * .8: ponto(g, x + 1, yy, "s")
    return juntar(g)
def fitas(f, w=16, h=26):
    """Fitas da ruína: cinco tiras que sobem do chão, cada uma na sua altura."""
    g = vazio(w, h)
    for i, (x0, alt) in enumerate(((2, 14), (12, 17), (5, 21), (9, 25))):
        for y in range(alt):
            x = round(x0 + balanco(f + i * .5, y / alt, 2.4, 2.2)); c = "sm"[i % 2] if i < 2 else "ml"[i % 2]
            ponto(g, x, h - 1 - y, c)
            if y < alt - 5: ponto(g, x + 1, h - 1 - y, "s")
    return juntar(g)
def raizes(f, w=20, h=22):
    """Raízes penduradas no teto da caverna."""
    g = vazio(w, h)
    for i, (x0, alt) in enumerate(((3, 12), (7, 20), (11, 15), (15, 21), (17, 9))):
        for y in range(alt):
            x = round(x0 + balanco(f + i * .7, y / alt, 1.8, 1.6)); ponto(g, x, y, "l" if y > alt - 4 else "m" if i % 2 else "s")
            if y % 5 == 3 and y < alt - 3: ponto(g, x + (1 if y % 2 else -1), y + 1, "s")
    return juntar(g)
def penas(f, w=22, h=18):
    """Penas-do-mar do abismo: talos finos com a ponta acesa."""
    g = vazio(w, h)
    for i, (x0, alt) in enumerate(((3, 9), (8, 15), (13, 11), (18, 14))):
        for y in range(alt):
            x = round(x0 + balanco(f + i * .6, y / alt, 1.6, 1.4)); yy = h - 1 - y
            ponto(g, x, yy, "s" if y < alt - 4 else "m" if y < alt - 1 else "l")
            if y >= alt - 5 and y < alt - 1 and y % 2: ponto(g, x - 1, yy - 1, "m"); ponto(g, x + 1, yy - 1, "m")
    return juntar(g)

# ---------------------------------------------------------------- cristal, 3 desenhos, e fumaça, 4 quadros
CRISTAL = """
.........ll.......
........lmms......
........lmms......
........lmms......
...l....lmms..l...
..lms...lmms.lms..
..lms...lmms.lms..
..lmms..lmmslmms..
...lms..lmmslms...
...lmms.lmmslms...
....lms.lmsslms...
.ll.lmmslmslms.ll.
.lmmslmslmslmslms.
..lmsslmmsmmsslss.
"""
def cristal(f):
    """O brilho sobe pelas pontas: só muda a cor, o desenho fica parado."""
    g = [list(l) for l in CRISTAL.split()]
    for y, l in enumerate(g):
        for x, s in enumerate(l):
            if s == "l" and f == 0: l[x] = "m"
            if s == "m" and f == 2 and y < 9: l[x] = "l"
    return juntar(g)
def fumaca(f, w=14, h=30):
    """Fumaça da chaminé: rolos que sobem 10 px por volta, e a volta fecha no quadro 0."""
    g = vazio(w, h)
    for n in range(-1, 5):
        y = h - 2 - (n * 10 + f * 2.5); u = 1 - y / h
        if not -3 < u < 1.4: continue
        for lado in (0, 1):
            cy = y - lado * 5; v = max(0, 1 - cy / h); r = (1.2 + 3 * v) if cy > 4 else (1.2 + 3 * v) * max(0, cy) / 4
            cx = w / 2 + 1.6 * math.sin(cy * .22) + (-1.2 if lado else 1.2) * v
            for yy in range(h):
                for x in range(w):
                    d = math.hypot(x - cx, yy - cy)
                    if d <= r and (v < .62 or BAYER[yy % 4][x % 4] < 16 * (1.5 - v)): g[yy][x] = "m" if x - cx < r * .2 and yy <= cy else "s"
    return juntar(g)

# ---------------------------------------------------------------- peixinhos: 3 caudas (aberta, meia, fechada)
PEIXE = {
    "recife": ("s..lll.. ss.mmmm. .smmmmml s..sss..", "...lll.. ss.mmmm. .smmmmml .s.sss..", "...lll.. .s.mmmm. .smmmmml ...sss.."),
    "ruinas": ("...mm... s.lmmm.. ssmmmmml s.smms.. ...ss...", "...mm... .slmmm.. .smmmmml .ssmms.. ...ss...", "...mm... ..lmmm.. .smmmmml ..smms.. ...ss..."),
    "caverna": ("..llll...... ss..mmllllll ....ss..mmm.", ".....llll... s.mmm..lllll .ss.....mmm.", "...lll...... .smm.mllllll s......smmm."),
    "abismo": ("......ee. s.mmm..e. ssmmmmm.. s.sss....", "......ee. .smmm..e. .smmmmm.. .ssss....", "......ee. ..mmm..e. .smmmmm.. ..sss...."),
}
NADO = (0, 1, 2, 1)
def cardume(especie, w, h, lugares):
    """Vários peixinhos num quadro só: (x, y, atraso da cauda). Todos olham para a direita."""
    r = []
    for f in range(4):
        g = vazio(w, h)
        for x, y, atraso in lugares:
            d = PEIXE[especie][NADO[(f + atraso) % 4]].split()
            sobe = 1 if (f + atraso) % 4 in (1, 2) and especie != "abismo" else 0
            for j, l in enumerate(d):
                for i, s in enumerate(l):
                    if s != ".": ponto(g, x + i, y + j - sobe, s)
        r.append(juntar(g))
    return r

quatro = lambda f: [f(i) for i in range(4)]
LACO = [0, 1, 2, 3]
PECAS = (
    ("planta-recife", 1, 3, LACO, {"m": "#3095a8 folha", "s": "#2b7f9b folha sombra", "l": "#55b2b6 folha luz"}, quatro(alga_folhas)),
    ("planta-ruinas", 2, 3, LACO, {"m": "#2f8596 fita", "s": "#25718a fita sombra", "l": "#469da2 fita luz"}, quatro(fitas)),
    ("planta-caverna", 3, 2, LACO, {"m": "#2b659a raiz", "s": "#1f4f84 raiz sombra", "l": "#3a7fa6 raiz luz"}, quatro(raizes)),
    ("planta-abismo", 4, 2, LACO, {"m": "#1f5674 talo aceso", "s": "#1a3f69 talo", "l": "#2f8b96 ponta acesa"}, quatro(penas)),
    ("cristal", 3, 2, [0, 1, 2, 1], {"m": "#375fa2 cristal", "s": "#284a8a cristal sombra", "l": "#4c79b4 cristal luz"}, [cristal(i) for i in range(3)]),
    ("fumaca", 4, 3, LACO, {"m": "#1c3d78 fumaça", "s": "#18356c fumaça sombra"}, quatro(fumaca)),
    ("cardume-recife", 1, 5, LACO, {"m": "#2a78ac peixinho", "s": "#2a6496 peixinho sombra", "l": "#62a5c6 peixinho luz"},
     cardume("recife", 38, 18, ((28, 7, 0), (17, 2, 1), (16, 11, 2), (5, 7, 3), (2, 14, 1)))),
    ("cardume-ruinas", 2, 4, LACO, {"m": "#5c9fca peixinho", "s": "#468abc peixinho sombra", "l": "#78b2d2 peixinho luz"},
     cardume("ruinas", 30, 16, ((20, 5, 0), (8, 1, 2), (3, 10, 1)))),
    ("cardume-caverna", 3, 4, LACO, {"m": "#3f78ae peixinho", "s": "#31639b peixinho sombra", "l": "#5690bd peixinho luz"},
     cardume("caverna", 32, 12, ((19, 4, 0), (4, 1, 2), (7, 8, 1)))),
    ("cardume-abismo", 4, 3, LACO, {"m": "#2c5490 peixinho", "s": "#223f75 peixinho sombra", "e": "#3f9aa0 luz do peixinho"},
     cardume("abismo", 26, 13, ((16, 2, 0), (2, 8, 2)))),
)

# ---------------------------------------------------------------- raios de luz
ALTO_DO_RAIO, ACIMA, COR_DO_RAIO = 200, 80, (232, 250, 236)
def raio(larg):
    """Começa 80 px acima da fase, o bastante para 9:24, e some antes do piso do andar 1.

    A força cai em quatro passagens pontilhadas, sem linha de corte, e a inclinação é a de antes: 1 px a cada 4 linhas."""
    quedas = ((ACIMA + 28, 62, 44), (ACIMA + 58, 44, 28), (ACIMA + 84, 28, 14), (ACIMA + 102, 14, 0)); img = []
    for y in range(ALTO_DO_RAIO):
        ini, l = ALTO_DO_RAIO // 4 - y // 4, []
        for x in range(larg + ALTO_DO_RAIO // 4):
            forca = quedas[0][1]
            for t0, _, para in quedas:
                if y >= t0 + 16 or (y >= t0 and (y - t0 + .5) > BAYER[y % 4][x % 4]): forca = para
            l.append((*COR_DO_RAIO, forca) if forca and ini <= x < ini + larg else None)
        img.append(l)
    return img
