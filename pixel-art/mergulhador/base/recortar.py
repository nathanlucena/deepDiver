"""Lê as imagens que o usuário gerou, tira o magenta e separa os quadros. Só lê os arquivos origem-*.png."""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "alta"))
from extrair import ler_png

def magenta(p):
    """Quanto a cor é do fundo: vermelho e azul altos e verde baixo. De 0 a 1."""
    r, g, b = p[:3]; return max(0, min(1, (min(r, b) - g) / 150))
def separar(img, corte=.6, menor=400):
    """Manchas que não são fundo, da esquerda para a direita: lista de (x0, y0, x1, y1, conjunto de pontos)."""
    h, w = len(img), len(img[0]); m = [[magenta(p) < corte for p in l] for l in img]; r = []
    for y in range(h):
        for x in range(w):
            if m[y][x]:
                pilha, pts = [(x, y)], []; m[y][x] = False
                while pilha:
                    a, b = pilha.pop(); pts.append((a, b))
                    for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if 0 <= c < w and 0 <= d < h and m[d][c]: m[d][c] = False; pilha.append((c, d))
                if len(pts) >= menor:
                    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; r.append((min(xs), min(ys), max(xs) + 1, max(ys) + 1, set(pts)))
    return sorted(r, key=lambda c: c[0])

# ---------------------------------------------------------------- escala, paleta e alinhamento
from collections import Counter
CABECA = 94          # largura do cabelo em todas as poses: 2x os 47 px da arte original
QW, QH, CX, CY, CW, CH = 360, 264, 126, 72, 108, 120   # quadro e colisor a 96 px por unidade; chão em CY + CH
def dist(p, q):
    m = (p[0] + q[0]) / 2
    return (2 + m / 256) * (p[0] - q[0]) ** 2 + 4 * (p[1] - q[1]) ** 2 + (2 + (255 - m) / 256) * (p[2] - q[2]) ** 2
def largura_do_cabelo(c, parte):
    y1 = c[1] + (c[3] - c[1]) * parte; xs = [x for x, y in c[4] if y < y1]; return max(xs) - min(xs) + 1
def reduzir(img, c, e, paleta, memo):
    """Cada pixel novo usa a cor que mais aparece na área dele, já na paleta: nunca a média, que borraria."""
    x0, y0, x1, y1, pts = c; w, h = round((x1 - x0) / e), round((y1 - y0) / e); g = []
    for j in range(h):
        l = []
        for i in range(w):
            a, b = int(x0 + i * e), max(int(x0 + i * e) + 1, int(x0 + (i + 1) * e)); d, f = int(y0 + j * e), max(int(y0 + j * e) + 1, int(y0 + (j + 1) * e))
            v, fora, n = Counter(), 0, 0
            for y in range(d, min(f, y1)):
                for x in range(a, min(b, x1)):
                    n += 1; p = img[y][x][:3]
                    if (x, y) not in pts: fora += 1; continue
                    k = (p[0] >> 2, p[1] >> 2, p[2] >> 2)
                    if k not in memo: memo[k] = (0, 0, 5) if magenta(p) > .22 else min(paleta, key=lambda q: dist(p, q))
                    v[memo[k]] += 1
            l.append(v.most_common(1)[0][0] if v and fora * 2 <= n else None)
        g.append(l)
    return g
def base():
    """A imagem parada, na grade de pixels verdadeira: 47 colunas de 15,6 px."""
    img = ler_png(f"{AQUI}/origem-parado.png"); c = separar(img)[0]; x0, y0, x1, y1, pts = c; e = (x1 - x0) / 47; h = round((y1 - y0) / e); eh = (y1 - y0) / h; g = []
    for j in range(h):
        l = []
        for i in range(47):
            v = []; fora = 0
            for y in range(int(y0 + (j + .3) * eh), int(y0 + (j + .7) * eh) + 1):
                for x in range(int(x0 + (i + .3) * e), int(x0 + (i + .7) * e) + 1):
                    if (x, y) in pts: v.append(img[y][x][:3])
                    else: fora += 1
            l.append(tuple(sorted(p[k] for p in v)[len(v) // 2] for k in range(3)) if len(v) > fora else None)
        g.append(l)
    return g
def montar_paleta(g, n=44, perto=260):
    """Junta as cores quase iguais da base, da mais usada para a menos usada."""
    r = []
    for p, _ in Counter(c for l in g for c in l if c).most_common():
        p = (0, 0, 5) if magenta(p) > .22 or max(p) < 34 else p
        if all(dist(p, q) > perto for q in r): r.append(p)
    return r[:n]
def quadro(g, x, y):
    q = [[None] * QW for _ in range(QH)]
    for j, l in enumerate(g):
        for i, c in enumerate(l):
            if c: q[y + j][x + i] = c + (255,)
    return q
def alinhar(gs, linhas, alcance=5):
    """Deslocamento de cada quadro que melhor encaixa a cabeça dele na do primeiro."""
    a = gs[0]; r = [(0, 0)]
    for g in gs[1:]:
        def custo(dx, dy):
            s = 0
            for y in range(alcance, linhas, 2):
                for x in range(alcance, min(len(a[0]), len(g[0])) - alcance, 2):
                    p, q = a[y][x], g[y - dy][x - dx] if 0 <= y - dy < len(g) and 0 <= x - dx < len(g[0]) else None
                    s += 0 if p == q else 60000 if not p or not q else min(60000, dist(p, q))
            return s
        r.append(min(((dx, dy) for dx in range(-alcance, alcance + 1) for dy in range(-alcance, alcance + 1)), key=lambda t: (custo(*t), abs(t[0]) + abs(t[1]))))
    return r
