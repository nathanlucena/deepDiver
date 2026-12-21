"""Bolha grande que recarrega o oxigênio e coração que o peixe solta (DIVE-69), estouro da bolha e bolhinhas de falta de ar (DIVE-89). Uso: python -X utf8 -B drops.py

Grava aqui as grades, os PNG, os SVG, as folhas e o drops.json. Não grava em Assets/: quem leva as peças para
lá é o ferramentas/cenario.py.
"""
import json, math, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "icones"))
from tela import gravar_grade, lista_cores, png, svg, folha, ler, cores
QUADROS, FPS = 4, 6
QUADROS_ESTOURO, FPS_ESTOURO = 4, 12

PALETA = {"k": "#1b1a33 contorno", "c": "#3fa9c9 vidro", "b": "#7cc4e0 bolha sombra", "i": "#a5ecec vidro luz", "B": "#c8f0f5 bolha",
          "W": "#ffffff brilho", "R": "#7d1f4a vermelho sombra", "r": "#d9304a vermelho", "l": "#ff7a5c vermelho luz", "w": "#e8f4f2 borda clara"}

# ---- bolha. As distâncias contam do centro, entre os quatro pixels do meio.
def disco(n):
    c = (n - 1) / 2; return {(x, y) for y in range(n) for x in range(n) if (x - c) ** 2 + (y - c) ** 2 <= (n / 2) ** 2}
def borda(p): return {(x, y) for x, y in p if any(v not in p for v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))}
def pinta(g, desenho, x, y, s="W"):
    for j, l in enumerate(desenho):
        for i, c in enumerate(l):
            if c != ".": g[y + j][x + i] = s

def bolha(f):
    """20x20 sem contorno escuro, da família das bolhas do mergulhador: anel claro, três bolhinhas e o brilho que cresce até a faísca."""
    n = 20; g = [["."] * n for _ in range(n)]; c = (n - 1) / 2
    d = disco(n); fora = borda(d); anel = borda(d - fora)
    for x, y in d - fora - anel: g[y][x] = "b" if math.hypot(x - c - 2, y - c - 2) > 8.4 else "c"
    for x, y in anel: g[y][x] = "B" if x + y < 2 * c + 5 else "i"
    for x, y in fora: g[y][x] = "W" if x + y < 2 * c + 7 else "B"
    pinta(g, ["..##", ".##.", "##..", "#..."], 5, 4)
    if f in (1, 3): pinta(g, ["#"], 9, 4); pinta(g, ["#"], 5, 8)
    if f == 2: pinta(g, ["##"], 9, 4); pinta(g, ["#", "#"], 5, 8)
    if f == 3: pinta(g, [".#.", "###", ".#."], 13, 5)
    sobe = (0, 1, 2, 1)[f]                                    # sobem e descem, para o laço não dar salto
    pinta(g, [".##.", "#..#", "#..#", ".##."], 10, 11 - sobe, "B")
    pinta(g, ["##", "##"], 6, 13 - sobe, "i")
    pinta(g, ["#"], 9, 15 - sobe, "B")
    return ["".join(l) for l in g]

def estouro(f):
    """32x32, com o centro da bolha de 20x20: ela incha e clareia, o anel se parte, e oito gotas saem para fora e somem."""
    n = 32; g = [["."] * n for _ in range(n)]; c = (n - 1) / 2
    tom = lambda x, y: "W" if x + y < 2 * c + 7 else "B"       # a mesma divisão de luz do anel da bolha
    def centrado(d): return {(x, y) for y in range(n) for x in range(n) if math.hypot(x - c, y - c) <= d / 2}
    def quadrantes(pontos):                                    # os pontos contam do centro e se repetem nos quatro lados
        for dx, dy in pontos:
            for x in (15 - dx, 16 + dx):
                for y in (15 - dy, 16 + dy): g[y][x] = tom(x, y)
    if f == 0:
        d = centrado(22); fora = borda(d); anel = borda(d - fora)
        for x, y in d: g[y][x] = "i"
        for x, y in anel | fora: g[y][x] = tom(x, y)
        pinta(g, ["...##", ".###.", ".##..", "##...", "#...."], 9, 9)
    if f == 1:
        for x, y in centrado(26):
            if math.hypot(x - c, y - c) > 10.4 and 10 < math.degrees(math.atan2(y - c, x - c)) % 45 < 35: g[y][x] = tom(x, y)
        quadrantes([(0, 8), (0, 9), (8, 0), (9, 0)])
    if f == 2: quadrantes([(0, 12), (0, 13), (0, 14), (12, 0), (13, 0), (14, 0), (8, 9), (9, 8), (9, 9), (10, 9), (9, 10), (10, 10)])
    if f == 3: quadrantes([(0, 15), (15, 0), (11, 11), (11, 12), (12, 11)])
    return ["".join(l) for l in g]

# Bolhinhas de falta de ar, em células de 6x6. São cheias: as da braçada e do aviso de peixe são anéis vazios.
FALTA_DE_AR = [["......", ".WWW..", "WWWBB.", "WWBBB.", "WBBBb.", ".BBb.."],
               ["......", "......", ".WW...", "WWBB..", "WBBb..", ".Bb..."],
               ["......", "......", "......", "......", "WB....", "Bb...."]]

CORACAO = """
.kkk.kkk.
kllrkrrrk
klwrrrrRk
klrrrrrRk
.krrrrRk.
..krrRk..
...kRk...
....k....""".split()
def com_borda(g):
    """Uma linha clara em volta do contorno: separa o coração do peixe vermelho e segura a leitura na água escura."""
    w, h = len(g[0]) + 2, len(g) + 2; q = ["." * w] + ["." + l + "." for l in g] + ["." * w]
    perto = lambda x, y: any(0 <= x + a < w and 0 <= y + b < h and q[y + b][x + a] == "k" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    return ["".join("w" if q[y][x] == "." and perto(x, y) else q[y][x] for x in range(w)) for y in range(h)]

def gravar(nome, titulo, g):
    usa = {c for l in g for c in l}; cam = f"{AQUI}/{nome}"
    gravar_grade(cam + ".txt", f"{titulo}, {len(g[0])}x{len(g)}, luz de cima à esquerda", [(s, v) for s, v in PALETA.items() if s in usa], g)
    img = cores(*ler(cam + ".txt")); png(cam + ".png", img); svg(cam + ".svg", img)
    print(nome, f"{len(g[0])}x{len(g)}", len(lista_cores(img)), "cores"); return img
b = [gravar(f"bolha-grande-{f}", f"bolha grande, quadro {f + 1} de {QUADROS}", bolha(f)) for f in range(QUADROS)]
png(f"{AQUI}/bolha-grande-folha.png", folha(b))
c = gravar("coracao-drop", "coração de drop", com_borda(CORACAO))
e = [gravar(f"bolha-estouro-{f}", f"bolha grande estourando, quadro {f + 1} de {QUADROS_ESTOURO}", estouro(f)) for f in range(QUADROS_ESTOURO)]
png(f"{AQUI}/bolha-estouro-folha.png", folha(e))
a = [gravar(f"falta-de-ar-{n}", f"bolhinha de falta de ar {n + 1} de {len(FALTA_DE_AR)}", g) for n, g in enumerate(FALTA_DE_AR)]
png(f"{AQUI}/falta-de-ar-folha.png", folha(a))
json.dump({"bolha-grande": {"quadro": [len(b[0][0]), len(b[0])], "fps": FPS, "repete": True, "quadros": list(range(QUADROS))},
           "coracao-drop": {"tamanho": [len(c[0]), len(c)]},
           "bolha-estouro": {"quadro": [len(e[0][0]), len(e[0])], "fps": FPS_ESTOURO, "repete": False, "quadros": list(range(QUADROS_ESTOURO))},
           "falta-de-ar": {"quadro": [len(a[0][0]), len(a[0])], "desenhos": list(range(len(a)))}},
          open(f"{AQUI}/drops.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
