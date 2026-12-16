"""Tiles com bordas, fundo por andar, raios de luz, bolhas, enfeites e pérola, em Assets/Sprites.

Uso: python cenario.py [previa.png]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixels import ler, cores, png, folha, hx, pasta, ARTE as R
CENARIO, EFEITOS, COLETAVEIS = (pasta("Sprites", n) for n in ("Cenario", "Efeitos", "Coletaveis"))
spr = lambda n: ler(f"{R}/sprites/{n}.txt")
MARINHO, TINTA_DO_FUNDO = hx("#101e46"), 0.40      # tinta do andar 4, a mesma do MontarAndares.cs
misturar = lambda c, quanto: tuple(round(c[k] + (MARINHO[k] - c[k]) * quanto) for k in range(3)) + (255,)

# Folhas de 3 tiles: meio, ponta esquerda e ponta direita, as que o Rule Tile usa quando falta vizinho.
# Piso de 16x8. Nas pontas faltam 5 px, para o desenho avançar só 1 px sobre a parede, que ocupa
# 6 px da área da fase.
PONTA = 5
pal, g = spr("piso")
png(f"{CENARIO}/tile-piso.png", folha([cores(pal, t) for t in (
    g, ["." * PONTA + l[PONTA:] for l in g], [l[:-PONTA] + "." * PONTA for l in g])]))
# Parede de 8x16. O desenho tem a borda da água à direita; o meio só aparece em telas mais largas que 9:16.
pal, g = spr("parede")
png(f"{CENARIO}/tile-parede.png", folha([cores(pal, t) for t in (
    [l.replace(".", "k") for l in g], [l[::-1] for l in g], g)]))
# Rocha embaixo da fase, em telas mais altas que 9:16: escurece a cada 8 px. Repete na horizontal.
ALTURA_DA_BASE = 80
img = cores(*spr("rocha"))
png(f"{CENARIO}/base-rocha.png", [[misturar(c, min(.8, .45 + y // 8 * .1)) for c in img[y % 16]] for y in range(ALTURA_DA_BASE)])

png(f"{CENARIO}/coral.png", cores(*spr("coral")))
png(f"{COLETAVEIS}/perola.png", cores(*spr("perola")))
# Alga em 2 quadros, balançando: o segundo é o primeiro espelhado.
pal, g = spr("alga"); png(f"{CENARIO}/alga-balanco.png", folha([cores(pal, g), cores(pal, [l[::-1] for l in g])]))

# Fundo: 16 px de largura, repete na horizontal. 3 tons por andar, com passagem pontilhada.
# Altura da água mais o piso, e linha em que começa cada passagem. O andar 1 é mais alto que os outros.
PASSAGEM = 8
FAIXAS = [(88, 18, 52)] + [(64, 13, 38)] * 3
TONS = [("#63bde0", "#3f9fd0", "#3590c6"), ("#2f80c2", "#2873b5", "#2266a6"),
        ("#205599", "#1c4d8f", "#194581"), ("#173875", "#142f66", "#102654")]
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
for i, (a, b, c) in enumerate(TONS):
    a, b, c = hx(a), hx(b), hx(c); img = []
    altura, meio, baixo = FAIXAS[i]
    for y in range(altura):
        def tom(x):
            for t0, de, para in ((meio, a, b), (baixo, b, c)):
                if y < t0: return de
                if y < t0 + PASSAGEM: return para if (y - t0 + .5) / PASSAGEM * 16 > BAYER[y % 4][x % 4] else de
            return c
        img.append([tom(x) for x in range(16)])
    # A última linha do piso tem falhas. No último andar, atrás delas há rocha, e não água.
    if i == len(TONS) - 1: img[-1] = [misturar(spr("rocha")[0]["d"], TINTA_DO_FUNDO)] * 16
    png(f"{CENARIO}/fundo-andar-{i + 1}.png", img)
# Raio de luz: faixa inclinada que enfraquece do topo da tela até o piso do andar 1.
for n, larg in (("largo", 16), ("fino", 8)):
    W, H = larg + 32, 120; img = []
    for y in range(H):
        ini = 31 - y // 4; forca = 70 if y < 52 else 46 if y < 86 else 24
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
for i, t in enumerate(TONS):
    for y in range(80):
        for x in range(i * 44, i * 44 + 44): T[y][x] = (hx(t[0]) if y < 18 else hx(t[1]) if y < 50 else hx(t[2]))
for y in range(80, 150):
    for x in range(176): T[y][x] = hx("#3f9fd0")
piso, parede, rocha = cores(*spr("piso")), cores(*spr("parede")), cores(*spr("rocha"))
for x in range(8, 168, 16): por(piso, x, 126)
for y in range(80, 134, 16): por(parede, 0, y); por([l[::-1] for l in parede], 168, y)
for x in range(0, 176, 16): por(rocha, x, 134)
for k in range(3): por([[B[c] for c in l] for l in b[k]], 20 + k * 14, 90)
png(F, T, 5)
