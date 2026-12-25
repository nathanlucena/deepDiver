"""Baiacu que infla (DIVE-100): desenho por script, em quadros de 80x80 com a âncora no centro.

Arte antiga, a 16 px por unidade, fora do jogo: a atual fica em peixes/baiacu/.

Uso: python -X utf8 -B baiacu.py

Grava nesta pasta a folha (baiacu-folha.png e .svg, e a prévia ampliada -x4), as grades em texto (quadros/),
o animacoes.json e a prancha de conferência (prancha.png), com o baiacu ao lado do peixe passivo e dos andares.

Três momentos:
- pequeno: corpo de 12x10 px, menor que o peixe passivo (colisor 18x13), espinhos deitados;
- aviso: o corpo pulsa e os espinhos começam a sair, durante 1 s;
- grande: bola de 60 px com espinhos, cerca de 5 unidades de ponta a ponta, sobrancelha brava.
O corpo é ocre com pintas na cor da sombra funda e barriga creme; os espinhos são da cor da barriga, com contorno escuro.
"""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
ARTE = os.path.dirname(AQUI)
sys.path.insert(0, f"{ARTE}/ferramentas")
sys.path.insert(0, f"{ARTE}/icones")
from pixels import png, folha, hx

W = H = 80
CX = CY = 40

COR = {
    "k": "#1b1a33 contorno",
    "D": "#6b3f17 sombra funda",
    "o": "#b0702a sombra",
    "Y": "#e0a83c base",
    "L": "#f6d978 luz",
    "c": "#cbb98a barriga sombra",
    "b": "#f3ead0 barriga",
    "F": "#e07a3a nadadeira",
    "W": "#ffffff olho",
    "R": "#c0504a boca",
}
LUZ = (-0.45, -0.6, 0.66)          # de cima à esquerda, um pouco de frente

def nova(): return [["."] * W for _ in range(H)]

def pinta(g, x, y, c):
    if 0 <= x < W and 0 <= y < H: g[y][x] = c

def corpo(g, rx, ry, cy=CY):
    """Elipse sombreada como uma esfera. A barriga é o terço de baixo."""
    for y in range(H):
        for x in range(W):
            nx = (x + .5 - CX) / rx; ny = (y + .5 - cy) / ry
            d = nx * nx + ny * ny
            if d > 1: continue
            z = math.sqrt(max(0, 1 - d))
            luz = (nx * LUZ[0] + ny * LUZ[1] + z * LUZ[2])
            barriga = ny > 0.42 - 0.3 * nx * nx       # a barriga sobe pelos lados, como um sorriso
            if barriga: c = "b" if luz > 0.05 else "c"
            else: c = "L" if luz > 0.72 else "Y" if luz > 0.25 else "o" if luz > -0.15 else "D"
            g[y][x] = c

def manchas(g, rx, ry, cy=CY):
    """Pintas marrons nas costas, numa grade que cresce com o corpo."""
    if rx < 9:
        for px, py in ((-0.35, -0.55), (0.05, -0.7), (-0.6, -0.15)):
            x, y = int(CX + px * rx), int(cy + py * ry)
            if g[y][x] in "YLo": g[y][x] = "D"
        return
    # pintas espalhadas sem grade: posições fixas (em fração do raio) e tamanhos variados
    pintas = [(-0.62, -0.35, 3), (-0.35, -0.65, 4), (-0.02, -0.8, 3), (0.05, -0.45, 3), (-0.5, 0.0, 4),
              (-0.2, -0.18, 3), (-0.8, -0.05, 2), (0.3, -0.75, 2), (-0.15, -0.5, 2), (-0.62, -0.62, 2), (0.22, -0.12, 2)]
    k = rx / 30
    for px, py, t in pintas:
        t = max(1, round(t * k))
        x0, y0 = int(CX + px * rx), int(cy + py * ry)
        for a in range(t):
            for b in range(t):
                if (a, b) in ((0, 0), (t - 1, 0), (0, t - 1), (t - 1, t - 1)) and t > 3: continue
                if g[y0 + b][x0 + a] in "YLo": g[y0 + b][x0 + a] = "D"

def espinhos(g, rx, ry, comp, n=18, cy=CY, giro=0.0):
    """Espinhos retos para fora, da borda do corpo até comp px além dela."""
    for i in range(n):
        a = 2 * math.pi * i / n + giro
        ca, sa = math.cos(a), math.sin(a)
        if ca < -0.93: continue                       # o rabo fica livre
        r0 = 1 / math.sqrt((ca / rx) ** 2 + (sa / ry) ** 2)
        base = 1.6 if comp >= 6 else 0.6               # espinho em cone: largo no corpo, fino na ponta
        for t in range(0, comp * 4 + 1):
            r = r0 - 1 + t / 4; w = base * (1 - t / (comp * 4))
            for u in range(-4, 5):
                if abs(u / 2) > w + 0.01: continue
                pinta(g, int(CX + ca * r - sa * u / 2), int(cy + sa * r + ca * u / 2), "b")

def rabo(g, rx, cy, fase, tam):
    """Nadadeira do rabo, à esquerda, abanando com a fase."""
    x0 = int(CX - rx) + 1
    abre = (0, 1, 0, -1)[fase % 4]
    for i in range(tam + 1):
        for dy in range(-(i * 2 // 3) - 1, (i * 2 // 3) + 2):
            pinta(g, x0 - i, cy + dy + (abre if i > tam // 2 else 0), "F")

def nadadeira(g, rx, ry, cy, fase, tam):
    """Nadadeira do peito, no meio do corpo, que bate."""
    x = int(CX + rx * 0.05); y = int(cy + ry * 0.05)
    sobe = (0, -1, 0, 1)[fase % 4]
    for i in range(tam):                                # leque que abre para trás e para baixo
        for j in range(-(i // 2), i // 2 + 1):
            pinta(g, x - i, y + i // 2 + j + sobe, "F")

def olho(g, rx, ry, cy, modo):
    """Olho na frente, à direita. modo: vivo, bravo, arregalado ou tonto."""
    ex = int(CX + rx * 0.48); ey = int(cy - ry * 0.3)
    if rx < 11:
        if modo == "tonto":
            for a, b in ((-1, -1), (0, 0), (1, 1), (-1, 1), (1, -1)): pinta(g, ex + a, ey + b, "k")
            return
        grande = 1 if modo == "arregalado" else 0
        for a in range(-1, 1 + grande):
            for b in range(-1, 1 + grande): pinta(g, ex + a, ey + b, "W")
        pinta(g, ex + grande, ey, "k")
        return
    r = max(3, int(rx * 0.17))
    for y in range(ey - r, ey + r + 1):
        for x in range(ex - r, ex + r + 1):
            if (x - ex) ** 2 + (y - ey) ** 2 <= r * r + 1: pinta(g, x, y, "W")
    p = max(1, r // 2)
    for y in range(ey - p + 1, ey + p + 1):
        for x in range(ex + 1, ex + p + 2): pinta(g, x, y, "k")
    if modo == "bravo":
        # sobrancelha descendo para a frente, por cima do olho
        for i in range(-r - 1, r + 2):
            pinta(g, ex + i, ey - r - 1 + (i + r + 1) // 3 - 1, "k")
            pinta(g, ex + i, ey - r + (i + r + 1) // 3 - 1, "k")

def boca(g, rx, ry, cy, aberta):
    x = int(CX + rx) - 1; y = int(cy + ry * 0.15)
    if rx < 11:
        pinta(g, x, y, "R" if aberta else "k"); return
    # bico de lábios em "o", com o buraco escuro no meio
    x = int(CX + rx * 0.9) - 1; t = max(2, int(rx * 0.1))
    for a in range(-t, t + 1):
        for b in range(-t, t + 1):
            d = a * a + b * b
            if d <= t * t + 1: pinta(g, x + a, y + b, "R")
            elif d <= (t + 1) ** 2 + 1 and a <= 0: pinta(g, x + a, y + b, "D")
    pinta(g, x, y, "k"); pinta(g, x + 1, y, "k"); pinta(g, x, y - 1, "k"); pinta(g, x + 1, y - 1, "k")

def contorno(g):
    vivo = lambda x, y: 0 <= x < W and 0 <= y < H and g[y][x] not in ".k"
    s = [l[:] for l in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] == "." and any(vivo(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                s[y][x] = "k"
    return s

def baiacu(rx, ry, fase=0, espinho=0, modo="vivo", dy=0, giro=0.0):
    g = nova(); cy = CY + dy
    grande = rx >= 11
    if espinho: espinhos(g, rx, ry, espinho, 22 if grande else 10, cy, giro)
    rabo(g, rx, cy, fase, 7 if grande else 3)
    corpo(g, rx, ry, cy)
    manchas(g, rx, ry, cy)
    nadadeira(g, rx, ry, cy, fase, 8 if grande else 2)
    olho(g, rx, ry, cy, modo)
    boca(g, rx, ry, cy, grande)
    return ["".join(l) for l in contorno(g)]

def branco(q): return ["".join(c if c in ".k" else "W" for c in l) for l in q]

PEQUENO = (6, 5)
ANIMACOES = {
    # pequeno nadando: rabo e nadadeira batem, sobe e desce 1 px
    "pequeno": {"fps": 6, "repete": True,
                "quadros": [baiacu(*PEQUENO, fase=i, dy=(0, 0, 1, 1)[i]) for i in range(4)]},
    # aviso: pulsa e os espinhos começam a sair, olho arregalado
    "aviso": {"fps": 4, "repete": True,
              "quadros": [baiacu(6, 5, 0, 0, "arregalado"), baiacu(8.5, 7, 1, 2, "arregalado"),
                          baiacu(7, 5.5, 2, 1, "arregalado"), baiacu(9.5, 8, 3, 3, "arregalado")]},
    # inflar: cresce depressa até a bola
    "inflar": {"fps": 12, "repete": False,
               "quadros": [baiacu(14, 12, 0, 4, "bravo"), baiacu(21, 19, 1, 6, "bravo"), baiacu(27, 25, 2, 8, "bravo")]},
    # grande: a bola respira 1 px e os espinhos giram de leve
    "grande": {"fps": 4, "repete": True,
               "quadros": [baiacu(30, 28, 0, 8, "bravo"), baiacu(30, 29, 2, 9, "bravo", giro=0.06)]},
    # murchar: volta ao tamanho pequeno
    "murchar": {"fps": 10, "repete": False,
                "quadros": [baiacu(20, 18, 0, 5, "vivo"), baiacu(12, 10, 1, 2, "vivo"), baiacu(7, 5.5, 2, 0, "vivo")]},
    # dano: só morre pequeno; clarão e depois tonto
    "dano": {"fps": 10, "repete": False,
             "quadros": [branco(baiacu(*PEQUENO)), baiacu(*PEQUENO, modo="tonto", dy=1), baiacu(5.5, 4.5, modo="tonto", dy=2)]},
}

def prancha(todos, pal):
    """Conferência no tamanho do jogo (x3): baiacu pequeno, aviso e grande ao lado do peixe passivo, com as linhas dos andares."""
    from tela import abrir
    passivo = abrir(f"{ARTE}/peixes/peixe-passivo-folha.png")
    p0 = [l[:32] for l in passivo]
    fundo = hx("#2873b5"); linha = hx("#0f3a66")
    larg, alt = 80 * 4 + 40, 96
    img = [[None] * larg for _ in range(alt)]
    for y in range(alt):
        if y % 64 == 8: img[y] = [linha] * larg           # andares de 4 unidades (64 px)
    def cola(q, x0, y0):
        for y, l in enumerate(q):
            for x, c in enumerate(l):
                if c and 0 <= y0 + y < alt and 0 <= x0 + x < larg: img[y0 + y][x0 + x] = c
    cola(p0, 4, 28)
    idx = {n: i for i, n in enumerate(ANIMACOES)}
    base = []; n = 0
    for nome, a in ANIMACOES.items(): base.append(n); n += len(a["quadros"])
    cola(todos[base[0]], 20, 0)                       # pequeno
    cola(todos[base[1] + 3], 100, 0)                  # aviso
    cola(todos[base[3]], 200, 0)                      # grande
    png(f"{AQUI}/prancha.png", img, 3, fundo)

if __name__ == "__main__":
    pal = {c: hx(v.split()[0]) for c, v in COR.items()}; pal["."] = None
    os.makedirs(f"{AQUI}/quadros", exist_ok=True)
    todos, dados, n = [], {}, 0
    for nome, a in ANIMACOES.items():
        dados[nome] = {"fps": a["fps"], "repete": a["repete"], "quadros": list(range(n, n + len(a["quadros"])))}
        for i, g in enumerate(a["quadros"]):
            usa = sorted({c for l in g for c in l} - {"."})
            with open(f"{AQUI}/quadros/baiacu-{nome}-{i}.txt", "w", encoding="utf-8", newline="\n") as f:
                f.write(f"# baiacu, {nome}, quadro {i}, {W}x{H}, luz de cima à esquerda\npaleta:\n. = transparente\n")
                f.write("".join(f"{c} = {COR[c]}\n" for c in usa))
                f.write("grade:\n" + "\n".join(g) + "\n")
            todos.append([[pal[c] for c in l] for l in g]); n += 1
    img = folha(todos)
    png(f"{AQUI}/baiacu-folha.png", img)
    png(f"{AQUI}/baiacu-folha-x4.png", img, 4, hx("#2873b5"))
    with open(f"{AQUI}/baiacu-folha.svg", "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(img[0])} {H}" shape-rendering="crispEdges">\n')
        for y, l in enumerate(img):
            for x, c in enumerate(l):
                if c: f.write(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>\n')
        f.write("</svg>\n")
    json.dump({"baiacu": {"quadro": [W, H], "ancora_px": [CX, CY], "animacoes": dados}},
              open(f"{AQUI}/animacoes.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    prancha(todos, pal)
    print(f"{n} quadros")
