"""Tubarão que atravessa (DIVE-104): desenho por script.

Arte antiga, a 16 px por unidade, fora do jogo: a atual fica em peixes/tubarao/.

Uso: python -X utf8 -B tubarao.py

Grava nesta pasta duas folhas, cada uma com o .png, o .svg e a prévia ampliada -x4, mais as grades em texto
(quadros/), o animacoes.json e a prancha de conferência (prancha.png):
- tubarao-folha: quadros de 96x40 com a âncora no centro. O tubarão nada para a direita, de boca aberta, com o
  rabo batendo rápido. Tem cerca de 28 px de altura, meio andar, e 84 px de comprimento.
- rosto-folha: quadros de 32x40 com a âncora no meio da borda esquerda. É a cabeça do tubarão espiando da borda
  da tela, com a boca abrindo, durante o aviso. Para o lado direito, o jogo espelha.

Luz de cima. Dorso cinza-azulado, barriga clara, dentes brancos e a boca vermelho-escura.
"""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
ARTE = os.path.dirname(AQUI)
sys.path.insert(0, f"{ARTE}/ferramentas")
sys.path.insert(0, f"{ARTE}/icones")
from pixels import png, folha, hx

W, H = 96, 40
CX, CY = 48, 20
RW = 32                      # largura do quadro do rosto

COR = {
    "k": "#1b1a33 contorno",
    "D": "#2c3e5a sombra funda",
    "s": "#4a6485 sombra",
    "B": "#6f8fb0 base",
    "l": "#a9c3d9 luz",
    "b": "#e3eaef barriga",
    "c": "#9aa9b6 barriga sombra",
    "R": "#7a2632 boca",
    "W": "#ffffff dente e brilho",
}

COMPRIMENTO = 76                 # do começo do rabo à ponta do focinho, sem a nadadeira do rabo
X0 = CX - COMPRIMENTO // 2 + 6   # começo do corpo (o rabo fica à esquerda dele)
NARIZ = X0 + COMPRIMENTO - 1

def nova(w=W, h=H): return [["."] * w for _ in range(h)]

def pinta(g, x, y, c):
    if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = c

def meia(u):
    """Meia altura do corpo em u (0 no rabo, 1 no focinho): fino no rabo, cheio no meio, focinho em bico."""
    if u < 0.62: return 2 + 7.5 * math.sin(u / 0.62 * math.pi / 2) ** 1.3
    return 9.5 * math.sqrt(max(0, 1 - ((u - 0.62) / 0.38) ** 2.2))

def centro(u):
    """Meio do corpo: o focinho sobe um pouco."""
    return CY + 1 - 2.5 * max(0, u - 0.75) / 0.25

def corpo(g):
    for i in range(COMPRIMENTO):
        u = i / (COMPRIMENTO - 1); x = X0 + i; m = centro(u); h = meia(u)
        if h <= 0: continue
        cima, baixo = m - h, m + h * 0.85
        for y in range(int(cima), int(baixo) + 2):
            if not (cima <= y + .5 <= baixo): continue
            v = (y + .5 - m) / h
            linha = 0.15 + 0.12 * math.sin(u * math.pi)        # a barriga clara sobe um pouco no meio
            if v > linha: c = "b" if v < 0.62 else "c"
            else: c = "l" if v < -0.62 else "B" if v < -0.05 else "s"
            pinta(g, x, y, c)

def nadadeira(g, base_x, base_y, pontas, cor_borda="D", cor="s"):
    """Triângulo cheio entre a base (dois pontos) e a ponta."""
    (ax, ay), (bx, by), (px, py) = pontas
    xs = range(min(ax, bx, px), max(ax, bx, px) + 1)
    ys = range(min(ay, by, py), max(ay, by, py) + 1)
    def lado(x1, y1, x2, y2, x, y): return (x - x2) * (y1 - y2) - (x1 - x2) * (y - y2)
    for y in ys:
        for x in xs:
            d1 = lado(ax, ay, bx, by, x + .5, y + .5); d2 = lado(bx, by, px, py, x + .5, y + .5)
            d3 = lado(px, py, ax, ay, x + .5, y + .5)
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                if g[y][x] == ".": g[y][x] = cor

def x_de(u): return X0 + int(u * (COMPRIMENTO - 1))
def topo(u): return int(centro(u) - meia(u))
def fundo(u): return int(centro(u) + meia(u) * 0.85)

def barbatanas(g, fase):
    # dorsal: alta, varrida para trás
    a, b = x_de(0.44), x_de(0.60)
    nadadeira(g, 0, 0, ((a, topo(0.44) + 1), (b, topo(0.60) + 1), (a - 3, topo(0.5) - 9)), cor="B")
    # segunda dorsal, pequena, perto do rabo
    a, b = x_de(0.12), x_de(0.18)
    nadadeira(g, 0, 0, ((a, topo(0.12) + 1), (b, topo(0.18) + 1), (a - 2, topo(0.15) - 3)), cor="s")
    # peitoral: embaixo, varrida para trás e para baixo, bate com a fase
    bate = (0, 1, 2, 1)[fase % 4]
    lobo(g, x_de(0.68), fundo(0.68) - 1, -7, 7 - bate, 3.0, "s")
    # rabo em meia-lua: lobo de cima comprido, o de baixo curto, balançando
    balanco = (0, 2, 0, -2)[fase % 4]
    x = X0 + 1; m = int(centro(0))
    lobo(g, x, m - 1, -9, -11 + balanco, 3.2, "s")
    lobo(g, x, m + 1, -7, 7 + balanco, 2.6, "D")

def lobo(g, x0, y0, dx, dy, largura, cor):
    """Nadadeira em lâmina: sai da base com a largura dada e afina até a ponta, curvando um pouco para trás."""
    passos = int(max(abs(dx), abs(dy)) * 3) + 1
    nx, ny = -dy, dx; n = math.hypot(nx, ny) or 1; nx, ny = nx / n, ny / n
    for k in range(passos + 1):
        t = k / passos
        cx = x0 + dx * t - 1.5 * t * t * (1 if dx < 0 else -1); cy = y0 + dy * t
        w = largura * (1 - t) + 0.4
        for j in range(-8, 9):
            o = j / 4
            if abs(o) <= w / 2: pinta_vazio(g, int(round(cx + nx * o)), int(round(cy + ny * o)), cor)

def pinta_vazio(g, x, y, c):
    if 0 <= y < len(g) and 0 <= x < len(g[0]) and g[y][x] == ".": g[y][x] = c

def rosto(g, boca):
    """Olho, guelras e boca. boca: 0 fechada, 1 meio aberta, 2 aberta."""
    # guelras: três riscos escuros atrás da cabeça
    for u in (0.70, 0.73, 0.76):
        x = x_de(u); m = centro(u)
        for y in range(int(m - 3), int(m + 3)): pinta(g, x, y, "D")
    # olho: preto com brilho, acima do meio
    ex = x_de(0.87); ey = int(centro(0.87) - 3)
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): pinta(g, ex + a, ey + b, "k")
    pinta(g, ex + 1, ey, "W")
    # sobrancelha: risco descendo para a frente, cara de bravo
    for i in range(4): pinta(g, ex - 2 + i, ey - 2 + i // 2, "D")
    # boca: por baixo do focinho, de 0,8 a 0,97
    x1, x2 = x_de(0.80), x_de(0.97)
    for x in range(x1, x2 + 1):
        u = (x - X0) / (COMPRIMENTO - 1); base = int(centro(u) + 3)
        abre = boca * 2 * (x - x1) / (x2 - x1)          # abre mais na frente
        if boca == 0:
            pinta(g, x, base, "k"); continue
        for y in range(base, int(base + abre) + 1): pinta(g, x, y, "R")
        if (x - x1) % 2 == 0:
            pinta(g, x, base, "W"); pinta(g, x, int(base + abre), "W")   # dentes de cima e de baixo
        pinta(g, x, base - 1, "k"); pinta(g, x, int(base + abre) + 1, "k")

def contorno(g):
    vivo = lambda x, y: 0 <= y < len(g) and 0 <= x < len(g[0]) and g[y][x] not in ".k"
    s = [l[:] for l in g]
    for y in range(len(g)):
        for x in range(len(g[0])):
            if g[y][x] == "." and any(vivo(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                s[y][x] = "k"
    return s

def tubarao(fase=0, boca=2):
    g = nova()
    barbatanas(g, fase)
    corpo(g)
    rosto(g, boca)
    return contorno(g)

def cara(boca, avanco):
    """O rosto espiando da borda esquerda: a frente do tubarão, cortada na borda, avançando alguns px."""
    g = tubarao(0, boca)
    corte = NARIZ + 2 - RW + avanco        # coluna do tubarão que fica na borda do quadro
    return [(l[corte:corte + RW] + ["."] * RW)[:RW] for l in g]     # o quadro que passa do desenho completa com transparente

def texto(g): return ["".join(l) for l in g]

ANIMACOES = {
    # atravessando: rabo e peitoral batem rápido, boca aberta
    "nadando": {"fps": 12, "repete": True, "quadros": [texto(tubarao(i, 2)) for i in range(4)]},
}
ROSTO = {
    # aviso: chega na borda, abre a boca e balança, em 1 s
    "aviso": {"fps": 6, "repete": True,
              "quadros": [texto(cara(0, 6)), texto(cara(1, 3)), texto(cara(2, 0)), texto(cara(2, 1)),
                          texto(cara(2, 0)), texto(cara(1, 1))]},
}

def prancha(tubaroes, rostos):
    """Conferência no tamanho do jogo (x3): um andar de 10,25 unidades (164 px) e 3,5 livres (56 px), com o rosto
    na borda esquerda na metade de baixo, o tubarão atravessando na metade de cima e o peixe passivo."""
    from tela import abrir
    passivo = abrir(f"{ARTE}/peixes/peixe-passivo-folha.png")
    p0 = [l[:32] for l in passivo]
    fundo_ = hx("#2873b5"); linha = hx("#0f3a66"); piso = hx("#3a3550")
    larg, alt = 164, 8 + 56 + 8 + 56 + 8
    img = [[None] * larg for _ in range(alt)]
    for y in list(range(0, 8)) + list(range(64, 72)) + list(range(128, 136)): img[y] = [piso] * larg
    for y in (36, 100): img[y] = [linha if x % 4 < 2 else None for x in range(larg)]   # meio do andar
    def cola(q, x0, y0):
        for y, l in enumerate(q):
            for x, c in enumerate(l):
                if c and 0 <= y0 + y < alt and 0 <= x0 + x < larg: img[y0 + y][x0 + x] = c
    cola(tubaroes[0], 40, 8 + 14 - 20)       # andar de cima: atravessando na metade de cima
    cola(p0, 120, 8 + 36)
    cola(rostos[2], 0, 72 + 42 - 20)         # andar de baixo: rosto na borda, metade de baixo
    png(f"{AQUI}/prancha.png", img, 3, fundo_)

def gravar(nome, anims, w, h, ancora, pal):
    todos, dados, n = [], {}, 0
    for anim, a in anims.items():
        dados[anim] = {"fps": a["fps"], "repete": a["repete"], "quadros": list(range(n, n + len(a["quadros"])))}
        for i, g in enumerate(a["quadros"]):
            usa = sorted({c for l in g for c in l} - {"."})
            with open(f"{AQUI}/quadros/{nome}-{anim}-{i}.txt", "w", encoding="utf-8", newline="\n") as f:
                f.write(f"# {nome}, {anim}, quadro {i}, {w}x{h}, luz de cima\npaleta:\n. = transparente\n")
                f.write("".join(f"{c} = {COR[c]}\n" for c in usa))
                f.write("grade:\n" + "\n".join(g) + "\n")
            todos.append([[pal[c] for c in l] for l in g]); n += 1
    img = folha(todos)
    png(f"{AQUI}/{nome}-folha.png", img)
    png(f"{AQUI}/{nome}-folha-x4.png", img, 4, hx("#2873b5"))
    with open(f"{AQUI}/{nome}-folha.svg", "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(img[0])} {h}" shape-rendering="crispEdges">\n')
        for y, l in enumerate(img):
            for x, c in enumerate(l):
                if c: f.write(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>\n')
        f.write("</svg>\n")
    return todos, {"quadro": [w, h], "ancora_px": list(ancora), "animacoes": dados}

if __name__ == "__main__":
    pal = {c: hx(v.split()[0]) for c, v in COR.items()}; pal["."] = None
    os.makedirs(f"{AQUI}/quadros", exist_ok=True)
    tubaroes, dt = gravar("tubarao", ANIMACOES, W, H, (CX, CY), pal)
    rostos, dr = gravar("rosto", ROSTO, RW, H, (0, CY), pal)
    json.dump({"tubarao": dt, "rosto-do-tubarao": dr},
              open(f"{AQUI}/animacoes.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    prancha(tubaroes, rostos)
    print(f"{len(tubaroes)} quadros do tubarão, {len(rostos)} do rosto")
