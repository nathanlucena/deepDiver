"""Enguia elétrica (DIVE-102): desenho por script.

Arte antiga, a 16 px por unidade, fora do jogo: a atual fica em peixes/enguia/.

Uso: python -X utf8 -B enguia.py

Grava nesta pasta duas folhas, cada uma com o .png, o .svg e a prévia ampliada -x4, mais as grades em texto
(quadros/), o animacoes.json e a prancha de conferência (prancha.png):
- enguia-folha: quadros de 64x32 com a âncora no centro. A enguia nada com o corpo em onda, a cabeça à direita.
- choque-folha: quadros de 32x56 com a âncora no centro, da altura livre do andar, que se repetem lado a lado
  na largura dele.

O aviso e o choque usam cores diferentes de propósito: o aviso é amarelo e fica só em volta da enguia (as pintas
acendem e soltam faíscas); o choque é azul-claro e branco e atravessa o andar todo em raios finos, sem preencher
o fundo, para não virar um clarão na tela.
"""
import json, math, os, random, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
ARTE = os.path.dirname(AQUI)
sys.path.insert(0, f"{ARTE}/ferramentas")
sys.path.insert(0, f"{ARTE}/icones")
from pixels import png, folha, hx

W, H = 64, 32
CX, CY = 32, 16
CW, CH = 32, 56            # quadro do choque: a altura livre de um andar (3,5 unidades)

COR = {
    "k": "#1b1a33 contorno",
    "D": "#1f3d4a sombra funda",
    "s": "#2f6170 sombra",
    "B": "#3f8a8a base",
    "l": "#7cc4a8 luz",
    "y": "#e8c23a pinta",
    "Y": "#fff59a pinta acesa",
    "e": "#7fdcff raio",
    "E": "#ffffff raio forte e olho",
}

COMPRIMENTO = 50           # da ponta do rabo à boca, em px
X0 = CX - COMPRIMENTO // 2  # rabo à esquerda

def nova(w=W, h=H): return [["."] * w for _ in range(h)]

def pinta(g, x, y, c):
    if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = c

def espinha(fase, amp):
    """Altura do meio do corpo em cada coluna: uma onda que corre do rabo para a cabeça e some perto dela."""
    ys = {}
    for i in range(COMPRIMENTO):
        t = i / (COMPRIMENTO - 1)                   # 0 no rabo, 1 na boca
        a = amp * (1 - t) ** 1.2                     # a cabeça quase não balança
        ys[X0 + i] = CY + a * math.sin(2 * math.pi * (1.4 * t - fase / 4))
    return ys

def grossura(i):
    """Meia altura do corpo na coluna i: fino no rabo, grosso atrás da cabeça, arredondado na boca."""
    t = i / (COMPRIMENTO - 1)
    if t > 0.94: return 4.2 * math.sqrt(max(0, (1 - t) / 0.06)) + 0.6
    return 1.0 + 3.6 * t ** 0.6

def corpo(g, ys, acesa):
    for i in range(COMPRIMENTO):
        x = X0 + i; m = ys[x]; h = grossura(i)
        for y in range(int(m - h - 1), int(m + h + 2)):
            v = (y + .5 - m) / h                     # -1 no dorso, 1 na barriga
            if abs(v) > 1: continue
            c = "l" if v < -0.45 else "B" if v < 0.2 else "s" if v < 0.7 else "D"
            pinta(g, x, y, c)
    # nadadeira comprida embaixo, da metade até perto do rabo
    for i in range(6, COMPRIMENTO // 2 + 6):
        x = X0 + i; y = int(ys[x] + grossura(i) + 1)
        if g[y][x] == ".": pinta(g, x, y, "s")
    # pintas da linha do flanco, que acendem no aviso
    for i in range(10, COMPRIMENTO - 8, 5):
        x = X0 + i; y = int(round(ys[x]))
        pinta(g, x, y, "Y" if acesa else "y")
        if acesa and i % 10 == 0: pinta(g, x + 1, y, "Y")

def cabeca(g, ys, modo):
    x = X0 + COMPRIMENTO - 6; y = int(round(ys[x] - 2))
    if modo == "tonto":
        for a, b in ((0, 0), (-1, -1), (1, 1), (-1, 1), (1, -1)): pinta(g, x + a, y + b, "k")
    else:
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): pinta(g, x + a, y + b, "E")
        pinta(g, x + 1, y, "k"); pinta(g, x + 1, y + 1, "k")
    # boca: risco escuro curto na frente, para baixo
    bx = X0 + COMPRIMENTO - 1; by = int(round(ys[bx] + 1))
    for a in range(3): pinta(g, bx - a, by, "k")

def contorno(g, cor="k"):
    vivo = lambda x, y: 0 <= y < len(g) and 0 <= x < len(g[0]) and g[y][x] not in ".ke"
    s = [l[:] for l in g]
    for y in range(len(g)):
        for x in range(len(g[0])):
            if g[y][x] == "." and any(vivo(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                s[y][x] = cor
    return s

def faiscas(g, ys, semente, cor):
    """Faíscas soltas pelo corpo: cruzinhas e tracinhos tortos, a 2 a 5 px da pele."""
    r = random.Random(semente)
    for _ in range(6):
        i = r.randrange(6, COMPRIMENTO - 4)
        x = X0 + i; lado = r.choice((-1, 1))
        y = int(ys[x] + lado * (grossura(i) + r.randint(3, 5)))
        if r.random() < 0.5:
            for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): pinta(g, x + a, y + b, cor)
        else:
            d = r.choice((-1, 1))
            for a in range(3): pinta(g, x + a, y + (a % 2) * d, cor)

def arcos(g, ys, semente):
    """No choque: arcos curtos que saem da pele, na cor do raio."""
    r = random.Random(semente)
    for _ in range(7):
        i = r.randrange(4, COMPRIMENTO - 2)
        x = X0 + i; lado = r.choice((-1, 1)); y = int(ys[x] + lado * (grossura(i) + 1))
        for p in range(r.randint(3, 6)):
            pinta(g, x, y, "e")
            x += r.choice((-1, 0, 1)); y += lado

def enguia(fase=0, amp=4.0, modo="vivo", semente=None):
    g = nova(); ys = espinha(fase, amp)
    corpo(g, ys, acesa=modo in ("aviso", "choque"))
    cabeca(g, ys, "tonto" if modo == "tonto" else "vivo")
    if modo == "choque":
        # o corpo carrega: o contorno vira raio e a pele clareia
        for y in range(H):
            for x in range(W):
                if g[y][x] in "sD": g[y][x] = "B"
                elif g[y][x] in "yY": g[y][x] = "E"
        g = contorno(g, "e")
        arcos(g, ys, semente)
        return ["".join(l) for l in g]
    g = contorno(g)
    if modo == "aviso": faiscas(g, ys, semente, "Y")
    return ["".join(l) for l in g]

def branco(q): return ["".join(c if c in ".k" else "E" for c in l) for l in q]

def raio(g, y0, semente, amp, forte=True):
    """Raio em zigue-zague de ponta a ponta do quadro, começando e terminando na mesma altura para emendar."""
    r = random.Random(semente)
    pontos = [(0, y0)]
    for x in range(4, CW, 4):
        pontos.append((x, y0 + r.randint(-amp, amp)))
    pontos.append((CW, y0))
    for (xa, ya), (xb, yb) in zip(pontos, pontos[1:]):
        for x in range(xa, xb):
            y = round(ya + (yb - ya) * (x - xa) / (xb - xa))
            pinta(g, x, y, "E" if forte else "e")
            if forte:
                pinta(g, x, y - 1, "e"); pinta(g, x, y + 1, "e")
    # um galho curto que sai do raio e some
    if forte:
        x, y = r.randrange(6, CW - 6), y0
        d = r.choice((-1, 1))
        for _ in range(r.randint(3, 5)):
            x += 1; y += d; pinta(g, x, y, "e")

def choque(n):
    g = nova(CW, CH)
    # três raios fortes do chão ao teto, com fios fracos entre eles: o andar todo carregado
    for i, y in enumerate((9, 28, 47)):
        raio(g, y, 100 * (i + 1) + n, 4)
    for i, y in enumerate((18, 38)):
        raio(g, y, 500 + 100 * i + n, 2, forte=False)
    return ["".join(l) for l in g]

ANIMACOES = {
    # nadando: a onda corre pelo corpo
    "nadando": {"fps": 8, "repete": True, "quadros": [enguia(i) for i in range(4)]},
    # aviso: para quase parada, pintas acesas e faíscas amarelas que trocam de lugar
    "aviso": {"fps": 10, "repete": True, "quadros": [enguia(i % 2, 1.5, "aviso", 10 + i) for i in range(4)]},
    # choque: corpo carregado, contorno de raio
    "choque": {"fps": 12, "repete": True, "quadros": [enguia(0, 1.0, "choque", 20 + i) for i in range(3)]},
    # dano: clarão e depois tonta, mole
    "dano": {"fps": 10, "repete": False, "quadros": [branco(enguia(0)), enguia(1, 4.0, "tonto"), enguia(2, 4.5, "tonto")]},
}
CHOQUE = {"choque": {"fps": 12, "repete": True, "quadros": [choque(i) for i in range(3)]}}

def prancha(enguias, raios):
    """Conferência no tamanho do jogo (x3): um andar de 10,25 unidades (164 px) com a enguia nadando, no aviso
    e no choque, o raio repetido na largura e o peixe passivo de referência."""
    from tela import abrir
    passivo = abrir(f"{ARTE}/peixes/peixe-passivo-folha.png")
    p0 = [l[:32] for l in passivo]
    fundo = hx("#2873b5"); linha = hx("#0f3a66")
    larg, alt = 164, 64 * 3
    img = [[None] * larg for _ in range(alt)]
    for y in range(alt):
        if y % 64 == 63: img[y] = [linha] * larg          # pisos a cada 4 unidades
    def cola(q, x0, y0):
        for y, l in enumerate(q):
            for x, c in enumerate(l):
                if c and 0 <= y0 + y < alt and 0 <= x0 + x < larg: img[y0 + y][x0 + x] = c
    # andar 1: nadando, com o passivo
    cola(enguias[0], 70, 26); cola(p0, 10, 34)
    # andar 2: aviso
    cola(enguias[5], 50, 64 + 26)
    # andar 3: choque, com os raios na largura toda
    for x in range(0, larg, CW): cola(raios[0], x, 128 + 63 - CH)
    cola(enguias[8], 50, 128 + 26)
    png(f"{AQUI}/prancha.png", img, 3, fundo)

def gravar(nome, anims, w, h, pal):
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
    return todos, {"quadro": [w, h], "ancora_px": [w // 2, h // 2], "animacoes": dados}

if __name__ == "__main__":
    pal = {c: hx(v.split()[0]) for c, v in COR.items()}; pal["."] = None
    os.makedirs(f"{AQUI}/quadros", exist_ok=True)
    enguias, de = gravar("enguia", ANIMACOES, W, H, pal)
    raios, dc = gravar("choque", CHOQUE, CW, CH, pal)
    json.dump({"enguia": de, "choque-da-enguia": dc},
              open(f"{AQUI}/animacoes.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    prancha(enguias, raios)
    print(f"{len(enguias)} quadros da enguia, {len(raios)} do choque")
