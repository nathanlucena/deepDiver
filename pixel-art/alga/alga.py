"""Alga que puxa (DIVE-98): desenho por script, em quadros de 32x40 com a base no meio de baixo.

Arte antiga, a 16 px por unidade, fora do jogo: a atual fica em peixes/alga-que-puxa/.

Uso: python -X utf8 -B alga.py

Grava nesta pasta a folha (alga-que-puxa-folha.png e .svg, e a prévia ampliada -x6), as grades em texto (quadros/), o animacoes.json e as
pranchas de conferência. A alga de enfeite (sprites/alga.txt) é fina, verde e sem olho: esta é roxa, grossa,
tem três tentáculos com gancho na ponta e um bulbo com olho amarelo, o amarelo de perigo do peixe agressivo.
"""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
ARTE = os.path.dirname(AQUI)
sys.path.insert(0, f"{ARTE}/ferramentas")
from pixels import png, folha, hx

W, H = 32, 40
BASE_Y = H - 1          # linha de baixo, encostada no piso
CX = W // 2             # centro da base

COR = {
    "k": "#1b1a33 contorno",
    "D": "#3a1f4f sombra funda",
    "p": "#6b2f7a sombra",
    "P": "#9b4596 base",
    "L": "#d27ac0 luz",
    "S": "#f2b6dc ventosa",
    "5": "#ffe25a olho",
    "W": "#ffffff clarão",
}

def nova(): return [["."] * W for _ in range(H)]

def tentaculo(g, pontos, r0=1.6, r1=0.7):
    """Pinta um tentáculo por uma lista de pontos (x, y) da base à ponta, afinando de r0 a r1."""
    n = len(pontos) - 1
    for i in range(n * 8 + 1):
        t = i / (n * 8); k = min(int(t * n), n - 1); f = t * n - k
        x = pontos[k][0] + (pontos[k + 1][0] - pontos[k][0]) * f
        y = pontos[k][1] + (pontos[k + 1][1] - pontos[k][1]) * f
        r = r0 + (r1 - r0) * t
        for yy in range(int(y - r) - 1, int(y + r) + 2):
            for xx in range(int(x - r) - 1, int(x + r) + 2):
                if 0 <= xx < W and 0 <= yy < H and (xx + .5 - x - .5) ** 2 + (yy + .5 - y - .5) ** 2 <= r * r:
                    g[yy][xx] = "P"

def curva(x0, y0, altura, curvo, fase, gancho, inclina=0, passos=10):
    """Centro do tentáculo: sobe a altura inclinado para o lado, ondula com a fase e, no fim, faz o gancho."""
    pts = []
    for i in range(passos + 1):
        t = i / passos
        x = x0 + inclina * t + curvo * math.sin(math.pi * t * 1.3 + fase) * t
        pts.append((x, y0 - altura * t))
    xt, yt = pts[-1]
    # o gancho: sobe e dobra para baixo, do lado do gancho
    pts += [(xt + gancho * 1.2, yt - 1.2), (xt + gancho * 2.6, yt - .6), (xt + gancho * 3.2, yt + 1), (xt + gancho * 2.8, yt + 2.4)]
    return pts

def bulbo(g, olho, piscando=False):
    """Bulbo redondo de 14x9 na base, com o olho no meio."""
    for y in range(BASE_Y - 8, BASE_Y + 1):
        for x in range(CX - 7, CX + 7):
            dx = (x + .5 - CX) / 7; dy = (y + .5 - (BASE_Y - 3)) / 5.5
            if dx * dx + dy * dy <= 1 or (y >= BASE_Y - 1 and abs(x + .5 - CX) < 6):
                g[y][x] = "P"
    ey = BASE_Y - 4
    if olho and piscando:
        for x in range(CX - 2, CX + 2): g[ey][x] = "D"
    elif olho:
        for y in (ey - 1, ey, ey + 1):
            for x in range(CX - 3, CX + 3):
                if not (y != ey and x in (CX - 3, CX + 2)): g[y][x] = "5"
        g[ey - 1][CX - 1] = g[ey][CX - 1] = g[ey + 1][CX - 1] = "D"   # pupila em fenda

def sombrear(g):
    """Luz de cima à esquerda: borda esquerda e de cima clara, direita e de baixo escura, e contorno por fora."""
    corpo = lambda x, y: 0 <= x < W and 0 <= y < H and g[y][x] not in ".k"
    saida = [l[:] for l in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] != "P": continue
            if not corpo(x - 1, y) or not corpo(x, y - 1): saida[y][x] = "L"
            elif not corpo(x + 1, y) or not corpo(x, y + 1): saida[y][x] = "p"
            if not corpo(x + 1, y) and not corpo(x, y + 1) and saida[y][x] == "p" and corpo(x - 1, y): saida[y][x] = "D"
    for y in range(H):
        for x in range(W):
            if g[y][x] == "." and any(corpo(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                saida[y][x] = "k"
    return saida

def ventosas(g, pontos, a_cada=4):
    """Pontinhos claros pelo meio do tentáculo, que somem perto da ponta."""
    for i in range(3, len(pontos) - 5, 3):
        x, y = int(pontos[i][0]), int(pontos[i][1])
        if 0 <= x < W and 0 <= y < H and g[y][x] in "Pp": g[y][x] = "S"

def quadro(tentaculos, olho=True, piscando=False):
    g = nova()
    linhas = []
    for t in tentaculos:
        if t[0] == "pontos":           # ("pontos", [(x, y), ...] a partir da base, grossura)
            _, p, r0 = t
        else:
            dx, altura, curvo, fase, gancho, r0, *inc = t
            p = curva(CX + dx, BASE_Y - 6, altura, curvo, fase, gancho, *inc)
        tentaculo(g, p, r0); linhas.append(p)
    bulbo(g, olho, piscando)
    for p in linhas: ventosas(g, p)
    g = sombrear(g)
    # as ventosas ficam por cima da sombra
    return ["".join(l) for l in g]

# (deslocamento na base, altura, quanto entorta, fase do balanço, lado do gancho, grossura)
def repouso(i):
    f = i / 4 * 2 * math.pi
    return quadro([(-4, 14, 2.2 * math.sin(f), 0, -1, 1.3, -5),
                   (0, 20, 2.0 * math.sin(f + 1.6), 0, 1, 1.4, 0),
                   (4, 13, 2.2 * math.sin(f + 3.1), 0, 1, 1.3, 5)])

def bote(i):
    """Os tentáculos sobem e se abrem para pegar quem passa por cima."""
    alt = (24, 31, 33)[i]; abre = (3, 6, 7)[i]
    return quadro([(-4, alt - 7, 0, 0, 1, 1.3, -abre),
                   (0, alt, 0, 0, -1, 1.4, 0),
                   (4, alt - 8, 0, 0, -1, 1.3, abre)])

def segurando(i):
    """Arcos fechados por cima do mergulhador, que fica preso no piso entre eles."""
    a = (0, 1)[i]                      # no segundo quadro o arco aperta 1 px
    arco = [(-4, 6), (-9 + a, 12), (-11 + a, 19), (-10 + a, 25), (-6 + a, 29), (-2 + a, 30), (0 + a, 28), (0 + a, 26)]
    esquerda = [(CX + x, BASE_Y - y) for x, y in arco]
    direita = [(CX - x - 1, BASE_Y - y) for x, y in arco]
    return quadro([("pontos", esquerda, 1.3), ("pontos", direita, 1.3), (0, 5, 0, 0, 1, 1.3, 0)])

def derrota(i):
    """Clarão, depois murcha e o olho fecha."""
    if i == 0:
        g = repouso(0)
        return ["".join("W" if c not in ".k" else c for c in l) for l in g]
    murcha = (0, 9, 15)[i]
    return quadro([(-4, 14 - murcha * .6, 0, 0, -1, 1.2, -5 - murcha * .5),
                   (0, 20 - murcha, 0, 0, 1, 1.3, 3 + murcha * .3),
                   (4, 13 - murcha * .6, 0, 0, 1, 1.2, 5 + murcha * .5)], olho=True, piscando=True)

ANIMACOES = {
    "repouso": {"fps": 4, "repete": True, "quadros": [repouso(i) for i in range(4)]},
    "bote": {"fps": 12, "repete": False, "quadros": [bote(i) for i in range(3)]},
    "segurando": {"fps": 6, "repete": True, "quadros": [segurando(i) for i in range(2)]},
    "dano": {"fps": 10, "repete": False, "quadros": [derrota(i) for i in range(3)]},
}

if __name__ == "__main__":
    pal = {c: hx(v.split()[0]) for c, v in COR.items()}; pal["."] = None
    os.makedirs(f"{AQUI}/quadros", exist_ok=True)
    todos, dados, n = [], {}, 0
    for nome, a in ANIMACOES.items():
        dados[nome] = {"fps": a["fps"], "repete": a["repete"], "quadros": list(range(n, n + len(a["quadros"])))}
        for i, g in enumerate(a["quadros"]):
            usa = sorted({c for l in g for c in l} - {"."})
            with open(f"{AQUI}/quadros/alga-que-puxa-{nome}-{i}.txt", "w", encoding="utf-8", newline="\n") as f:
                f.write(f"# alga-que-puxa, {nome}, quadro {i}, {W}x{H}, luz de cima à esquerda\npaleta:\n. = transparente\n")
                f.write("".join(f"{c} = {COR[c]}\n" for c in usa))
                f.write("grade:\n" + "\n".join(g) + "\n")
            todos.append([[pal[c] for c in l] for l in g]); n += 1
    img = folha(todos)
    png(f"{AQUI}/alga-que-puxa-folha.png", img)
    png(f"{AQUI}/alga-que-puxa-folha-x6.png", img, 6, hx("#2873b5"))
    # SVG da folha, um retângulo por pixel, sem suavização
    with open(f"{AQUI}/alga-que-puxa-folha.svg", "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(img[0])} {H}" shape-rendering="crispEdges">\n')
        for y, l in enumerate(img):
            for x, c in enumerate(l):
                if c: f.write(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>\n')
        f.write("</svg>\n")
    json.dump({"alga-que-puxa": {"quadro": [W, H], "ancora_px": [CX, H], "animacoes": dados}},
              open(f"{AQUI}/animacoes.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    print(f"{n} quadros")
