"""Cartas do mar do baú (DIVE-74): ícones e a bolha do escudo, desenhados por script.

Uso: python -X utf8 -B cartas.py

Grava nesta pasta, cada um com o .png, o .svg e a prévia ampliada -x8, mais as grades em texto (quadros/) e a
prancha de conferência (prancha.png):
- icones-folha: os seis ícones de 16x16, na ordem Coração de Coral, Maré Rápida, Concha Ímã, Bolha Escudo,
  Guelras e Ostra da Sorte. Contorno #1b1a33, luz de cima à esquerda, até 8 cores cada.
- escudo-folha: a bolha do escudo em volta do mergulhador, em quadros de 40x40 com a âncora no centro: brilho
  parado (0 e 1) e o estouro ao bloquear (2 a 4). Bolha não tem contorno, como as outras bolhas do jogo. No jogo, o
  centro fica 4 px acima do centro do colisor do mergulhador, para cobrir a cabeça.

Os numerais I a V saem da fonte das telas (design/telas), junto com o nome e o efeito da carta, no DIVE-75.
"""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
ARTE = os.path.dirname(AQUI)
sys.path.insert(0, f"{ARTE}/ferramentas")
from pixels import png, folha, hx

COR = {
    "k": "#1b1a33 contorno",
    # coral
    "6": "#a03a78 coral sombra", "7": "#ee6a9a coral", "8": "#ffb3b8 coral luz",
    # água e vidro
    "D": "#2873b5 água funda", "c": "#3fa9c9 água", "i": "#a5ecec água luz", "w": "#e8f4f2 espuma",
    # concha e faísca
    "9": "#ffe1dc concha", "1": "#d98a3a ouro sombra", "2": "#f5c945 ouro", "3": "#fff0a0 ouro luz",
    # peixe
    "f": "#f5dc5a nadadeira", "F": "#b98a2e nadadeira sombra", "4": "#4fb4e0 listra", "r": "#d9304a guelra",
    # ostra e pérola
    "n": "#4b4f7d casca sombra", "m": "#6f7aa3 casca", "g": "#8fa3b8 casca luz",
    "v": "#b9a9d6 pérola sombra", "V": "#f3e6f0 pérola", "W": "#ffffff brilho",
}

def nova(w=16, h=16): return [["."] * w for _ in range(h)]

def contorno(g, cor="k"):
    vivo = lambda x, y: 0 <= y < len(g) and 0 <= x < len(g[0]) and g[y][x] not in ".k"
    s = [l[:] for l in g]
    for y in range(len(g)):
        for x in range(len(g[0])):
            if g[y][x] == "." and any(vivo(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                s[y][x] = cor
    return s

def grade(t): return [list(l) for l in t.strip("\n").split("\n")]

# ---------------------------------------------------------------- Coração de Coral
CORAL = """
................
..kkkk....kkkk..
.k8877k..k7776k.
k8w8777kk777766k
k88777777777766k
k87777767777766k
k77767777777666k
.k777777767766k.
.k776777777666k.
..k7777767666k..
...k77777666k...
....k776766k....
.....k7766k.....
......k66k......
.......kk.......
................
"""

def coral(): return grade(CORAL)

# ---------------------------------------------------------------- Maré Rápida
MARE = """
................
................
.......kkkkk....
.....kkiiwwwk...
....kiiwkkkiwk..
...kciwk...kwk..
..kcciik....k...
..kcciiik.......
.kDcciiwwk......
.kDDcciiiwkk....
kDDDDcciiiwwkk..
kDDDDDccciiiiwk.
.kkDDDDDDccciik.
...kkkkkkkkkkk..
................
................
"""

# ---------------------------------------------------------------- Concha Ímã
CONCHA = """
..2....3....2...
3...2.....2...3.
.2............2.
.....kkkkkk.....
...kk9989898kk..
..k99898787878k.
.k998987878766k.
.k998987878766k.
k99898787876766k
k98987878767666k
k98987878767666k
.k877878767666k.
...k66777766k...
...kkk6666kkk...
......kkkk......
................
"""

def concha(): return grade(CONCHA)

# ---------------------------------------------------------------- Bolha Escudo
def bolha():
    g = nova()
    for y in range(16):
        for x in range(16):
            r = math.hypot(x + .5 - 8, y + .5 - 8)
            if r <= 6.8:
                g[y][x] = ("i" if (x + y) < 15 else "c") if r > 5.7 else "."
    # escudo dentro da bolha
    ESC = ["kkkkkkk", "k32222k", "k32221k", "k22221k", ".k221k.", "..k1k..", "...k..."]
    for j, l in enumerate(ESC):
        for i, c in enumerate(l):
            if c != ".": g[4 + j][4 + i] = c
    for x, y in ((3, 5), (4, 4)): g[y][x] = "w"
    return contorno(g)

# ---------------------------------------------------------------- Guelras
GUELRAS = """
.i..............
i.i.............
....kkkk........
...kfFFFk.......
..kkffffkkkk..kk
.kffffff4fffkkfk
kfwkfr4fff4fffFk
kffffr4ff4fffFFk
kffffr44ffff4FFk
.kFfffff44fffkFk
..kFFFFFFFFkk.kk
...kkkFFFk......
......kkk.......
................
................
................
"""

def guelras():
    return grade(GUELRAS)

# ---------------------------------------------------------------- Ostra da Sorte
OSTRA = """
................
...kkkkkkkkk....
..kgggggmmmmk...
.kgmmmmmmmnnk...
.kmmnnnnnnnnk...
..kkkkkkkkkkk...
..k777VVv777k...
.k777VWVVv777k..
.k777VVVVv777k..
kgkkkkvvvkkkkgk.
kgggmmmmmmmmnnk.
kmmmmmmmmmnnnnk.
.knnnnnnnnnnnk..
..kkkkkkkkkkk...
................
................
"""

def ostra():
    g = grade(OSTRA)
    g = [l + ["."] * (16 - len(l)) for l in g]
    return g

# ---------------------------------------------------------------- escudo em volta do mergulhador
LE = 40                          # lado do quadro do escudo

def escudo(q):
    """q 0 e 1: bolha parada, com o brilho mudando de lugar. 2 a 4: estouro."""
    g = nova(LE, LE); C = LE / 2
    if q < 2:
        for y in range(LE):
            for x in range(LE):
                r = math.hypot(x + .5 - C, y + .5 - C)
                if 16.6 < r <= 18: g[y][x] = "i" if (x + y) < LE - 2 else "c"
        bx, by = (10, 9) if q == 0 else (11, 8)
        for x, y in ((bx, by), (bx + 1, by - 1), (bx + 2, by - 1), (bx - 1, by + 1), (bx - 1, by + 2)): g[y][x] = "w"
        g[29][29] = "w"
        return g
    # estouro: pedaços do anel indo para fora, cada vez mais longe e menores
    raio = (18.5, 19.2, 19.6)[q - 2]; tam = (3, 2, 1)[q - 2]
    for k in range(14):
        a = k / 14 * 2 * math.pi + (0.2 if q == 3 else 0)
        for t in range(tam):
            x = int(round(C - .5 + math.cos(a + t * 0.05) * raio)); y = int(round(C - .5 + math.sin(a + t * 0.05) * raio))
            if 0 <= x < LE and 0 <= y < LE: g[y][x] = "w" if k % 3 == 0 else "i"
    if q == 2:                                       # gotinhas soltas
        for x, y in ((8, 6), (31, 7), (5, 24), (34, 30), (20, 2), (19, 37)): g[y][x] = "w"
    return g

ICONES = [("coracao-de-coral", coral()), ("mare-rapida", [l + ["."] * (16 - len(l)) for l in grade(MARE)]),
          ("concha-ima", concha()), ("bolha-escudo", bolha()), ("guelras", guelras()), ("ostra-da-sorte", ostra())]

def texto(g): return ["".join(l) for l in g]

def gravar(nome, quadros, w, h, pal, escala, anims=None):
    todos = []
    for i, (rotulo, g) in enumerate(quadros):
        assert len(g) == h and all(len(l) == w for l in g), (rotulo, [len(l) for l in g])
        usa = sorted({c for l in g for c in l} - {"."})
        with open(f"{AQUI}/quadros/{nome}-{i}-{rotulo}.txt", "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# {nome}, {rotulo}, {w}x{h}, luz de cima à esquerda\npaleta:\n. = transparente\n")
            f.write("".join(f"{c} = {COR[c]}{' contorno' if c == 'k' else ''}\n" for c in usa))
            f.write("grade:\n" + "\n".join(texto(g)) + "\n")
        todos.append([[pal[c] for c in l] for l in g])
    img = folha(todos)
    png(f"{AQUI}/{nome}-folha.png", img)
    png(f"{AQUI}/{nome}-folha-x{escala}.png", img, escala, hx("#173875"))
    with open(f"{AQUI}/{nome}-folha.svg", "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(img[0])} {h}" shape-rendering="crispEdges">\n')
        for y, l in enumerate(img):
            for x, c in enumerate(l):
                if c: f.write(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>\n')
        f.write("</svg>\n")
    return todos

if __name__ == "__main__":
    pal = {c: hx(v.split()[0]) for c, v in COR.items()}; pal["."] = None
    os.makedirs(f"{AQUI}/quadros", exist_ok=True)
    icones = gravar("icones", ICONES, 16, 16, pal, 8)
    esc = gravar("escudo", [(f"q{q}", escudo(q)) for q in range(5)], LE, LE, pal, 6)
    json.dump({"escudo-da-bolha": {"quadro": [LE, LE], "ancora_px": [LE // 2, LE // 2], "animacoes": {
        "parado": {"fps": 3, "repete": True, "quadros": [0, 1]},
        "estouro": {"fps": 12, "repete": False, "quadros": [2, 3, 4]}}}},
        open(f"{AQUI}/animacoes.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    print(f"{len(icones)} ícones, {len(esc)} quadros do escudo")
