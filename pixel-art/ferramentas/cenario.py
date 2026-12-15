"""Tiles com bordas, fundo por andar, raios de luz, bolhas, enfeites e pérola, em Assets/Sprites.

Uso: python cenario.py [previa.png]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixels import ler, cores, png, folha, hx, pasta, ARTE as R
CENARIO, EFEITOS, COLETAVEIS = (pasta("Sprites", n) for n in ("Cenario", "Efeitos", "Coletaveis"))
spr = lambda n: ler(f"{R}/sprites/{n}.txt")
PERFIL = [0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1]     # recorte da borda, em pixels

def borda(g, esq, dir, linhas=range(16)):
    s = [list(l) for l in g]
    for y in linhas:
        r = PERFIL[y]
        if esq:
            for x in range(r): s[y][x] = "."
            if s[y][r] != ".": s[y][r] = "k"
        if dir:
            for x in range(r): s[y][15 - x] = "."
            if s[y][15 - r] != ".": s[y][15 - r] = "k"
    return ["".join(l) for l in s]

# Folha de 4 tiles por material: meio, borda esquerda, borda direita, sozinho.
for nome in ("areia", "rocha"):
    pal, g = spr(nome)
    png(f"{CENARIO}/tile-{nome}.png", folha([cores(pal, borda(g, e, d)) for e, d in ((0, 0), (1, 0), (0, 1), (1, 1))]))
# Segunda areia, deslocada e com uma concha, para o chão não repetir.
pal, g = spr("areia")
g2 = [l[5:] + l[:5] for l in g]
pal["r"], pal["w"] = hx("#ee6a9a"), hx("#ffe1dc")
for y, t in ((2, "rwr"), (3, "wrw")): g2[y] = g2[y][:7] + t + g2[y][10:]
concha = cores(pal, g2); png(f"{CENARIO}/tile-areia-concha.png", concha)

png(f"{CENARIO}/coral.png", cores(*spr("coral")))
png(f"{COLETAVEIS}/perola.png", cores(*spr("perola")))
# Alga em 2 quadros, balançando: o segundo é o primeiro espelhado.
pal, g = spr("alga"); png(f"{CENARIO}/alga-balanco.png", folha([cores(pal, g), cores(pal, [l[::-1] for l in g])]))

# Fundo: 16x80 por andar, repete na horizontal. 3 tons por andar, com passagem pontilhada.
TONS = [("#63bde0", "#3f9fd0", "#3590c6"), ("#2f80c2", "#2873b5", "#2266a6"),
        ("#205599", "#1c4d8f", "#194581"), ("#173875", "#142f66", "#102654")]
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
for i, (a, b, c) in enumerate(TONS):
    a, b, c = hx(a), hx(b), hx(c); img = []
    for y in range(80):
        def tom(x):
            for t0, de, para in ((18, a, b), (50, b, c)):
                if y < t0: return de
                if y < t0 + 10: return para if (y - t0 + .5) / 10 * 16 > BAYER[y % 4][x % 4] else de
            return c
        img.append([tom(x) for x in range(16)])
    png(f"{CENARIO}/fundo-andar-{i + 1}.png", img)
# Raio de luz: faixa inclinada que enfraquece até o fundo do andar 1.
for n, larg in (("largo", 16), ("fino", 8)):
    W, H = larg + 32, 64; img = []
    for y in range(H):
        ini = 31 - y // 2; forca = 70 if y < 28 else 46 if y < 46 else 24
        img.append([(232, 250, 236, forca) if ini <= x < ini + larg else None for x in range(W)])
    png(f"{CENARIO}/raio-{n}.png", img)
# Bolhas em 3 tamanhos, numa folha de 8x8.
B = {".": None, "o": hx("#c8f0f5"), "w": hx("#ffffff"), "d": hx("#7cc4e0")}
b = [["........"] * 2 + ["...oo...", "..o..o..", "..o..d..", "...dd..."] + ["........"] * 2,
     ["........", "...oo...", "..w..o..", ".o....d.", ".o....d.", "..o..d..", "...dd...", "........"],
     ["..oooo..", ".o....o.", "o.ww...d", "o.w....d", "o......d", "o......d", ".o....d.", "..dddd.."]]
png(f"{EFEITOS}/bolhas.png", folha([[[B[c] for c in l] for l in q] for q in b]))

# Prévia, só quando o caminho dela vem na linha de comando.
if len(sys.argv) < 2: sys.exit()
F = sys.argv[1]; T = [[None] * 176 for _ in range(150)]
def por(img, x0, y0):
    for j, l in enumerate(img):
        for i, c in enumerate(l):
            if c and 0 <= y0 + j < 150 and 0 <= x0 + i < 176:
                f = T[y0 + j][x0 + i] or (0, 0, 0, 255); al = c[3] / 255
                T[y0 + j][x0 + i] = tuple(round(f[k] + (c[k] - f[k]) * al) for k in range(3)) + (255,)
pal, g = spr("areia"); pr, gr = spr("rocha")
for i, t in enumerate(TONS):
    for y in range(80):
        for x in range(i * 44, i * 44 + 44): T[y][x] = (hx(t[0]) if y < 18 else hx(t[1]) if y < 50 else hx(t[2]))
for y in range(80, 150):
    for x in range(176): T[y][x] = hx("#3f9fd0")
for k, x in enumerate(range(16, 80, 16)): por(cores(pal, borda(g, k == 0, k == 3)), x, 130)
por(concha, 48, 130)
for y in (86, 102): por(cores(pr, borda(gr, 1, 0)), 100, y); por(cores(pr, gr), 116, y); por(cores(pr, borda(gr, 0, 1)), 132, y)
por(cores(pr, borda(gr, 1, 1)), 154, 100)
for k in range(3): por([[B[c] for c in l] for l in b[k]], 20 + k * 14, 90)
png(F, T, 5)
