"""Bolha grande que recarrega o oxigênio e coração que o peixe solta (DIVE-69). Uso: python -X utf8 -B drops.py

Grava aqui as grades, os PNG, os SVG, a folha da bolha e o drops.json. Não grava em Assets/: quem leva as peças para
lá é o ferramentas/cenario.py.
"""
import json, math, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "icones"))
from tela import gravar_grade, lista_cores, png, svg, folha, ler, cores
QUADROS, FPS = 4, 6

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
json.dump({"bolha-grande": {"quadro": [len(b[0][0]), len(b[0])], "fps": FPS, "repete": True, "quadros": list(range(QUADROS))},
           "coracao-drop": {"tamanho": [len(c[0]), len(c)]}},
          open(f"{AQUI}/drops.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
