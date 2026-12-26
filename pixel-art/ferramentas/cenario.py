"""Bolhas e pérola, em Assets/Sprites. Leva também as peças do cenário (cenario/), do fundo, da praia e do navio.

Uso: python cenario.py [previa.png]
"""
import glob, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixels import ler, cores, png, folha, hx, pasta, ARTE as R
sys.path.append(f"{R}/icones")
from tela import abrir
CENARIO, FUNDO, EFEITOS, COLETAVEIS = (pasta("Sprites", n) for n in ("Cenario", "Fundo", "Efeitos", "Coletaveis"))
spr = lambda n: ler(f"{R}/sprites/{n}.txt")

# Piso, parede, rocha da base, coral e alga, a 32 px por unidade: desenhados em cenario/ (montar.py). Aqui eles só são copiados.
for nome in ("tile-piso", "tile-parede", "base-rocha", "coral", "alga-balanco"): shutil.copyfile(f"{R}/cenario/{nome}.png", f"{CENARIO}/{nome}.png")
png(f"{COLETAVEIS}/perola.png", cores(*spr("perola")))
# Desenhados em drops/ (drops.py). Aqui eles só são copiados.
for nome in ("bolha-grande-folha", "bolha-estouro-folha", "coracao-drop"): shutil.copyfile(f"{R}/drops/{nome}.png", f"{COLETAVEIS}/{nome}.png")
shutil.copyfile(f"{R}/drops/falta-de-ar-folha.png", f"{EFEITOS}/falta-de-ar-folha.png")

# Peças desenhadas em panoramas/ (montar.py), praia/ (praia.py) e navio/ (navio.py). Aqui elas só são copiadas. Do fundo/
# (fundo.py), o fundo antigo da fase, só vai o que aparece debaixo da água na praia.
PRAIA, NAVIO, MAR = pasta("Sprites", "Praia"), pasta("Sprites", "Navio"), pasta("Sprites", "Mar")
for n in ("planta-recife", "cardume-recife"): shutil.copyfile(f"{R}/fundo/pecas/{n}.png", f"{FUNDO}/{n}.png")
for nome, destino in (("panoramas", MAR), ("praia", PRAIA), ("navio", NAVIO)):
    for origem in sorted(glob.glob(f"{R}/{nome}/pecas/*.png")): shutil.copyfile(origem, f"{destino}/{os.path.basename(origem)}")
# Na praia os raios começam na superfície: perdem as linhas de cima, que ficariam no céu.
for c in json.load(open(f"{R}/praia/pecas/praia.json", encoding="utf-8"))["camadas"]:
    if "corte" in c: png(f"{PRAIA}/{c['peca']}.png", abrir(f"{R}/fundo/pecas/{c['peca']}.png")[c["corte"]:])
# Bolhas em 3 tamanhos, numa folha de 8x8.
B = {".": None, "o": hx("#c8f0f5"), "w": hx("#ffffff"), "d": hx("#7cc4e0")}
b = [["........"] * 2 + ["...oo...", "..o..o..", "..o..d..", "...dd..."] + ["........"] * 2,
     ["........", "...oo...", "..w..o..", ".o....d.", ".o....d.", "..o..d..", "...dd...", "........"],
     ["..oooo..", ".o....o.", "o.ww...d", "o.w....d", "o......d", "o......d", ".o....d.", "..dddd.."]]
png(f"{EFEITOS}/bolhas.png", folha([[[B[c] for c in l] for l in q] for q in b]))

# Prévia a 32 px por unidade, só quando o caminho dela vem na linha de comando. As bolhas, de 16, entram dobradas.
if len(sys.argv) < 2: sys.exit()
F = sys.argv[1]
TONS = [("#63bde0", "#3f9fd0", "#3590c6"), ("#2f80c2", "#2873b5", "#2266a6"),
        ("#205599", "#1c4d8f", "#194581"), ("#173875", "#142f66", "#102654")]
T = [[None] * 352 for _ in range(300)]
dobro = lambda img: [[c for c in l for _ in (0, 1)] for l in img for _ in (0, 1)]
recorte = lambda img, x, w, h: [l[x:x + w] for l in img[:h]]
def por(img, x0, y0):
    for j, l in enumerate(img):
        for i, c in enumerate(l):
            if c and c[3] and 0 <= y0 + j < 300 and 0 <= x0 + i < 352:
                f = T[y0 + j][x0 + i] or (0, 0, 0, 255); al = c[3] / 255
                T[y0 + j][x0 + i] = tuple(round(f[k] + (c[k] - f[k]) * al) for k in range(3)) + (255,)
for i, t in enumerate(TONS):
    for y in range(160):
        for x in range(i * 88, i * 88 + 88): T[y][x] = (hx(t[0]) if y < 36 else hx(t[1]) if y < 100 else hx(t[2]))
for y in range(160, 300):
    for x in range(352): T[y][x] = hx("#3f9fd0")
piso, parede, rocha = (abrir(f"{R}/cenario/{n}.png") for n in ("tile-piso", "tile-parede", "base-rocha"))
for y in range(160, 268, 32): por(recorte(parede, 32, 16, 32), 0, y); por(recorte(parede, 16, 16, 32), 336, y)
for x in range(16, 336, 32): por(recorte(piso, 0, 32, 16), x, 252)
for x in range(0, 352, 32): por(rocha, x, 268)
for k in range(3): por(dobro([[B[c] for c in l] for l in b[k]]), 40 + k * 28, 180)
png(F, T, 3)
