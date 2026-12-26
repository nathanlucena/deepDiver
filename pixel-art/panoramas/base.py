"""Base dos panoramas do fundo (DIVE-110): água, luz, planos de profundidade, pedra e corte em fatias.

Um panorama é um desenho só, de 480 px de largura, cortado em 4 fatias, uma por andar. A área da fase vai de x=64 a
x=415 e as paredes cobrem até x=75 e a partir de x=404. Nenhuma cor é fixa: cada material é uma tinta e a força dela
sobre a água daquele ponto, e por isso o desenho fica sempre perto da água do andar. Sem sorteio: tudo sai de seno e
de ruído com semente, para o script dar sempre o mesmo resultado.
"""
import math, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI)
sys.path[:0] = [os.path.join(ARTE, "peixes", "comum"), os.path.join(ARTE, "ferramentas")]
from motor import curva, cheio, forma, reto, elipse, borda, risco, tubo, V4, V8
from pixels import png

LARG = 480
DIVISA = "#142f66"                                           # a água das divisas entre panoramas
CALMA = 26                                                   # de cada lado da divisa, onde o desenho se desfaz
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
bayer = lambda x, y: (BAYER[y % 4][x % 4] + .5) / 16
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
mistura = lambda a, b, q: tuple(round(i + (j - i) * q) for i, j in zip(a, b))
suave = lambda t: 0 if t <= 0 else 1 if t >= 1 else t * t * (3 - 2 * t)


# ---------------------------------------------------------------- ruído
def acaso(i, j=0, s=0):
    """Número de 0 a 1 que depende só dos inteiros dados."""
    n = (i * 374761393 + j * 668265263 + s * 2147483647 + 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 16)) * 2246822519) & 0xffffffff
    return ((n ^ (n >> 15)) & 0xffffff) / 0xffffff


def ruido(x, y, s=0):
    """Ruído liso de -1 a 1."""
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a, b, c, d = acaso(i, j, s), acaso(i + 1, j, s), acaso(i, j + 1, s), acaso(i + 1, j + 1, s)
    return 2 * (a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v) - 1


# ---------------------------------------------------------------- água e luz
class Mar:
    """A água do panorama. tons: do mais claro ao mais escuro. perfil: pontos (y, tom). luzes: funções (x, y) que clareiam."""

    def __init__(self, altura, tons, perfil, luzes=()):
        self.h, self.tons, self.perfil, self.luzes = altura, [hx(t) for t in tons], perfil, luzes
        self.linha = [self._perfil(y) for y in range(altura)]

    def _perfil(self, y):
        for (y0, a), (y1, b) in zip(self.perfil, self.perfil[1:]):
            if y0 <= y <= y1: return a + (b - a) * (y - y0) / (y1 - y0)
        return self.perfil[-1][1]

    def nivel(self, x, y):
        y = max(0, min(self.h - 1, int(y)))
        return max(0, min(len(self.tons) - 1, self.linha[y] - sum(f(x, y) for f in self.luzes)))

    def cor(self, x, y):
        """A água em volta do ponto, em meios tons: é a base das cores do que está ali."""
        n = round(self.nivel(x, y) * 2) / 2; i = int(n)
        return self.tons[i] if n == i else mistura(self.tons[i], self.tons[i + 1], .5)

    def pinta(self, T):
        """Faixas lisas, com pontilhado só na passagem de um tom para o outro."""
        for y in range(self.h):
            l = T.g[y]
            for x in range(T.w):
                n = self.nivel(x, y); i = int(n); f = (n - i - .5) * 2.2 + .5
                l[x] = self.tons[i + (f > bayer(x, y))] if i + 1 < len(self.tons) else self.tons[i]


def clarao(cx, cy, rx, ry, forca, miolo=.25):
    """Claridade oval: forte no meio e zero na borda."""
    def f(x, y):
        d = math.hypot((x - cx) / rx, (y - cy) / ry)
        return forca * suave((1 - d) / (1 - miolo)) if d < 1 else 0
    return f


def feixe(x0, y0, larg, y1, forca, abre=.06, inclina=.25, some=.5):
    """Facho de luz que desce para a direita a partir de (x0, y0), abre aos poucos e some antes de y1."""
    def f(x, y):
        if not y0 <= y < y1: return 0
        meia = larg / 2 + (y - y0) * abre; d = abs(x - x0 - (y - y0) * inclina) / meia
        if d >= 1: return 0
        t = (y - y0) / (y1 - y0)
        return forca * min(1, (1 - d) * 4) * min(1, (1 - t) / some) * min(1, (y - y0) / 10 + .3)
    return f


# ---------------------------------------------------------------- tela
class Quadro:
    """Tela de cores RGB. fundo None deixa o quadro transparente (peças animadas)."""

    def __init__(self, w, h, mar=None, dx=0, dy=0):
        self.w, self.h, self.mar, self.dx, self.dy = w, h, mar, dx, dy
        self.g = [[None] * w for _ in range(h)]

    def por(self, x, y, c):
        if 0 <= y < self.h and 0 <= x < self.w: self.g[y][x] = c

    def pinta(self, m, c):
        w, h, g = self.w, self.h, self.g
        for x, y in m:
            if 0 <= y < h and 0 <= x < w: g[y][x] = c

    def tons(self, material, x, y, forca=1.0):
        """As cores do material naquele ponto do mar, do escuro ao claro. forca menor = mais longe."""
        a = self.mar.cor(x + self.dx, y + self.dy)
        return [mistura(a, hx(t), min(1, q * forca)) for t, q in material]

    def imagem(self): return [[c and c + (255,) for c in l] for l in self.g]


def entre(a, b, t):
    """Material a meio caminho entre dois, com o mesmo número de tons."""
    return [("#%02x%02x%02x" % mistura(hx(p), hx(q), t), i + (j - i) * t) for (p, i), (q, j) in zip(a, b)]


def camada(T, q, desenha):
    """Plano de longe: desenha(Q) numa tela à parte e cola com a água por cima. q: quanto do desenho aparece."""
    Q = Quadro(T.w, T.h, T.mar); desenha(Q)
    for l, m in zip(T.g, Q.g):
        for x, c in enumerate(m):
            if c: l[x] = mistura(l[x], c, q)


def limpa(n, voltas=2):
    """Junta em manchas o mapa de tons {pixel: tom}: some com pixel solto e com dente de 1 px."""
    for _ in range(voltas):
        troca = {}
        for (x, y), c in n.items():
            viz = [n[q] for q in ((x + a, y + b) for a, b in V8) if q in n]
            if len(viz) > 4 and viz.count(c) <= 2: troca[x, y] = max(set(viz), key=lambda q: (viz.count(q), -abs(q - c), q))
        if not troca: break
        n.update(troca)
    return n


# ---------------------------------------------------------------- pedra
def bloco(cx, cy, rx, ry, s, quina=2.8, torto=.12):
    """Contorno de uma pedra irregular."""
    p = []
    for i in range(16):
        a = i * math.pi / 8; c, d = math.cos(a), math.sin(a); k = (abs(c) ** quina + abs(d) ** quina) ** (-1 / quina)
        r = k * (1 + torto * (math.sin(2 * a + 6.3 * acaso(s, 1)) + .7 * math.sin(3 * a + 6.3 * acaso(s, 2)) + .5 * math.sin(5 * a + 6.3 * acaso(s, 3))))
        p.append((cx + rx * r * c, cy + ry * r * d))
    return forma(*p)


def talha(m, cx, cy, rx, ry, s, faces=7):
    """Tom de cada pixel da pedra, de 0 a 3, por faces lapidadas: cada face tem uma direção e um tom só."""
    F = []
    for i in range(faces):
        a = 6.283 * (i + acaso(s, i, 5) * .8) / (faces - 1); r = 0 if i == 0 else .55 + .3 * acaso(s, i, 6)
        u, v = r * math.cos(a), r * math.sin(a)
        l = -.62 * u - .95 * v + .34 * (acaso(s, i, 7) - .5)
        F.append((cx + u * rx, cy + v * ry, 0 if l < -.45 else 1 if l < .2 else 2 if l < .8 else 3))
    k = ry and rx / ry; n = {}
    for x, y in m:
        X, Y = x + 2.6 * ruido(x / 6, y / 5, s), y + 2.6 * ruido(x / 5 + 9, y / 6, s)
        n[x, y] = min(F, key=lambda f: (X - f[0]) ** 2 + ((Y - f[1]) * k) ** 2)[2]
    return limpa(n)


ROCHA = [("#0a1440", .42), ("#101e56", .30), ("#17306e", .16), ("#a8dce8", .07)]


def pedra(T, cx, cy, rx, ry, s, material=ROCHA, forca=1.0, luz=None, dentro=None, faces=7, quina=2.8):
    m = bloco(cx, cy, rx, ry, s, quina)
    if dentro: m = {q for q in m if dentro(*q)}
    c = T.tons(material, cx, cy, forca)
    for q, n in talha(m, cx, cy, rx, ry, s, faces).items(): T.por(*q, c[n])
    if luz:                                                  # fio de luz falhado na quina de cima, à esquerda
        l = T.tons([luz], cx, cy, forca)[0]
        for x, y in m:
            if (x, y - 1) not in m and y < cy and x < cx + rx * .55 and ruido(x / 7, y / 7, s + 3) > -.25: T.por(x, y, l)
    return m


def monte(T, pedras, material=ROCHA, forca=1.0, luz=("#c8eef0", .16)):
    """Pilha de pedras, de trás para a frente. pedras: (cx, cy, rx, ry, semente)."""
    m = set()
    for p in pedras: m |= pedra(T, *p, material=material, forca=forca, luz=luz)
    return m


def irregular(pts, forca=3, passo=9, s=0):
    """Contorno de rocha: retas quebradas entre os pontos, com desvio pequeno. Ponto com terceiro valor 0 fica no lugar."""
    r = []
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]; d = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, round(d / passo)); r.append((p[0], p[1]))
        if len(p) > 2: continue
        for k in range(1, n):
            t = (k + .5 * (acaso(i, k, s) - .5)) / n
            r.append((p[0] + (q[0] - p[0]) * t + 2 * forca * (acaso(i, k, s + 1) - .5), p[1] + (q[1] - p[1]) * t + 2 * forca * (acaso(i, k, s + 2) - .5)))
    return cheio(r)


def distancia(m, w, h):
    """Distância aproximada até a borda da máscara, em linhas de w valores. A borda da tela não conta como borda."""
    G = [[99.0] * w for _ in range(h)]
    for y in range(h):
        l = G[y]
        for x in range(w):
            if (x, y) not in m: l[x] = 0.0
    for y in range(h):
        l, c = G[y], G[y - 1] if y else None
        for x in range(w):
            v = l[x]
            if not v: continue
            if x: v = min(v, l[x - 1] + 1)
            if c: v = min(v, c[x] + 1, c[x - 1] + 1.4 if x else 99, c[x + 1] + 1.4 if x + 1 < w else 99)
            l[x] = v
    for y in range(h - 1, -1, -1):
        l, c = G[y], G[y + 1] if y + 1 < h else None
        for x in range(w - 1, -1, -1):
            v = l[x]
            if not v: continue
            if x + 1 < w: v = min(v, l[x + 1] + 1)
            if c: v = min(v, c[x] + 1, c[x - 1] + 1.4 if x else 99, c[x + 1] + 1.4 if x + 1 < w else 99)
            l[x] = v
    return G


def borra(G, r):
    """Média numa janela de 2r+1, primeiro nas linhas e depois nas colunas."""
    def linha(l):
        n = len(l); e = [l[0]] * r + l + [l[-1]] * r; s = sum(e[:2 * r + 1]); o = [s]
        for i in range(1, n): s += e[i + 2 * r] - e[i - 1]; o.append(s)
        return [v / (2 * r + 1) for v in o]
    G = [linha(l) for l in G]; return [list(l) for l in zip(*[linha(list(c)) for c in zip(*G)])]


def campo(w, h, ex, ey, s):
    """O ruído liso numa tela inteira, em linhas. Bem mais rápido que chamar ruido() ponto a ponto."""
    X = [(math.floor(x / ex), suave(x / ex - math.floor(x / ex))) for x in range(w)]; linhas = []
    for j in range(int(h // ey) + 2):
        c = [2 * acaso(i, j, s) - 1 for i in range(int(w // ex) + 2)]; linhas.append([c[i] + (c[i + 1] - c[i]) * u for i, u in X])
    r = []
    for y in range(h):
        j = math.floor(y / ey); v = suave(y / ey - j); r.append([a + (b - a) * v for a, b in zip(linhas[j], linhas[j + 1])])
    return r


def placas(m, px, py, s, w, h):
    """Divide a máscara em placas irregulares, mais altas que largas. Devolve {pixel: placa}."""
    A, B = campo(w + 160, h + 160, px * .55, py * .55, s), campo(w + 160, h + 160, 7, 9, s + 1); viz, r = {}, {}
    for x, y in m:
        if not (0 <= x < w and 0 <= y < h): continue
        X = x + .27 * px * A[y][x] + 2.6 * B[y][x]; Y = y + .24 * py * A[y + 90][x + 90] + 3 * B[y + 90][x + 90]; c = (int(X // px), int(Y // py))
        L = viz.get(c)
        if L is None:
            L = viz[c] = [((i + .5 + .6 * (acaso(i, j, s) - .5) + j % 2 * .5) * px, (j + .5 + .6 * (acaso(i, j, s + 1) - .5)) * py, (i, j))
                          for i in range(c[0] - 2, c[0] + 2) for j in range(c[1] - 1, c[1] + 2)]
        k, melhor = None, 9e9
        for a, b, q in L:
            d = ((X - a) / px) ** 2 + ((Y - b) / py) ** 2
            if d < melhor: melhor, k = d, q
        r[x, y] = k
    return r


def paredao(T, m, px=30, py=46, s=1, material=ROCHA, forca=1.0, volume=26, clara=0.0, fenda=True):
    """Rocha grande: placas quase do mesmo tom, acesas onde a massa vira para a luz e escuras onde vira para o fundo."""
    w, h = T.w, T.h; m = {q for q in m if 0 <= q[0] < w and 0 <= q[1] < h}; P = placas(m, px, py, s, w, h); D = distancia(m, w, h)
    V = borra(borra([[volume * math.sqrt(1 - (1 - min(1, d / volume)) ** 2) for d in l] for l in D], 3), 3)
    R = campo(w, h, 17, 21, s + 5); n = {}
    for (x, y), k in P.items():
        gx = V[y][min(w - 1, x + 1)] - V[y][max(0, x - 1)]; gy = V[min(h - 1, y + 1)][x] - V[max(0, y - 1)][x]
        l = .55 * gx + .8 * gy + .4 * (acaso(k[0], k[1], s + 9) - .5) + clara
        t = 0 if l < -.62 else 1 if l < .24 else 2 if l < .95 else 3
        if fenda:
            o = lambda a, b: P.get((x + a, y + b), k)
            if o(0, -1) != k or o(-1, 0) != k:
                if R[y][x] > .25: t = min(3, t + 1)
            elif (o(0, 2) != k or o(2, 0) != k) and R[y][x] < -.05: t = max(0, t - 1)
        n[x, y] = t
    limpa(n, 3); memo = {}
    for (x, y), t in n.items():
        k = P[x, y]; q = (k, y // 40)
        if k not in memo: memo[k] = T.tons(material, max(0, min(w - 1, (k[0] + .5 + k[1] % 2 * .5) * px)), (k[1] + .5) * py, forca)
        T.g[y][x] = memo[k][t]
    return m


def fio_de_luz(T, m, cor=("#c8eef0", .2), s=0, forca=1.0, falha=-.1, lado=True):
    """Luz falhada na quina de cima, à esquerda, de uma máscara já pintada."""
    for x, y in m:
        if (x, y - 1) not in m or (lado and (x - 1, y) not in m and (x, y + 1) in m):
            if ruido(x / 8, y / 8, s) > falha: T.por(x, y, T.tons([cor], x, y, forca)[0])


def saliencia(T, cx, cy, rx, ry, s, material=ROCHA, forca=1.0, luz=("#c8eef0", .16), dentro=None):
    """Pedra que sai da parede, com a sombra que ela joga embaixo, à direita."""
    sombra = bloco(cx + rx * .22, cy + ry * .55, rx * .92, ry * .9, s)
    for x, y in sombra:
        if dentro is None or (x, y) in dentro: T.por(x, y, T.tons(material[:1], cx, cy, forca)[0])
    return pedra(T, cx, cy, rx, ry, s, material, forca, luz)


def musgo(T, m, mat, forca=1.0, s=0, grosso=5, falha=-.2):
    """Tapete de musgo que cobre o alto de uma pedra e escorre em pontas."""
    m = set(m); topo = {}
    for x, y in m: topo[x] = min(topo.get(x, 9999), y)
    xs = sorted(topo); c = T.tons(mat, sum(xs) / len(xs), min(topo.values()) + 4, forca)
    for x in xs:
        if ruido(x / 13, 3, s) < falha: continue
        h = grosso * (.6 + .5 * ruido(x / 5, 1, s) + .5 * ruido(x / 2.3, 2, s)); borda_ = min(x - xs[0], xs[-1] - x) / 5
        for j in range(round(h * min(1, borda_))):
            if (x, topo[x] + j) in m: T.por(x, topo[x] + j, c[2 if j == 0 and x < xs[0] + (xs[-1] - xs[0]) * .6 else 1 if j < h - 1.5 else 0])


# ---------------------------------------------------------------- ramos que crescem
def colonia(x, y, alvos, passo=2.0, mata=3.2, alcance=16):
    """Ramos que crescem de (x, y) na direção dos alvos, sem se cruzar. Devolve [(x, y, pai, peso)]; o peso conta as pontas."""
    N, vivos = [(x, y, -1)], [[a, b, 0, math.hypot(a - x, b - y)] for a, b in alvos]; ocupado = {(round(x), round(y))}
    while vivos and len(N) < 4000:
        puxa = {}
        for v in vivos:
            if v[3] < alcance or len(N) < 12: puxa.setdefault(v[2], []).append(v)
        k, presos = len(N), set()
        for i, L in puxa.items():
            X, Y, _ = N[i]; dx = sum((v[0] - X) / v[3] for v in L); dy = sum((v[1] - Y) / v[3] for v in L); d = math.hypot(dx, dy) or 1
            q = (X + passo * dx / d, Y + passo * dy / d); p = (round(q[0]), round(q[1]))
            if p in ocupado: presos |= {id(v) for v in L}; continue
            ocupado.add(p); N.append((*q, i))
        if k == len(N): break
        r = []
        for v in vivos:
            if id(v) in presos: continue
            for i in range(k, len(N)):
                d = math.hypot(v[0] - N[i][0], v[1] - N[i][1])
                if d < v[3]: v[2], v[3] = i, d
            if v[3] > mata: r.append(v)
        vivos = r
    peso, filhos = [0] * len(N), [0] * len(N)
    for _, _, p in N[1:]: filhos[p] += 1
    for i in range(len(N) - 1, 0, -1):
        if not filhos[i]: peso[i] += 1
        peso[N[i][2]] += peso[i]
    return [(a, b, p, w) for (a, b, p), w in zip(N, peso)]


# ---------------------------------------------------------------- fim: divisas e fatias
def desfaz(T, topo, base):
    """Perto da divisa, o desenho vira água em pontilhado."""
    agua = hx(DIVISA)
    for y in range(T.h):
        d = min(T.h - 1 - y if base else 999, y if topo else 999)
        if d >= CALMA: continue
        q = (d - 6) / (CALMA - 6)
        for x in range(T.w):
            if q <= bayer(x, y): T.g[y][x] = agua


def enxuga(T, perto=4):
    """Junta as cores quase iguais do panorama inteiro, para as fatias continuarem emendando. As da água não mudam."""
    q = {}
    for l in T.g:
        for c in l: q[c] = q.get(c, 0) + 1
    P = list(dict.fromkeys(T.mar.tons)) + [hx(DIVISA)]; troca = {c: c for c in P}
    for c in sorted(q, key=lambda c: (-q[c], c)):
        if c in troca: continue
        d, a = min((2 * (c[0] - p[0]) ** 2 + 4 * (c[1] - p[1]) ** 2 + 3 * (c[2] - p[2]) ** 2, p) for p in P)
        if d < 3 * perto * perto: troca[c] = a
        else: P.append(c); troca[c] = c
    T.g = [[troca[c] for c in l] for l in T.g]; return len(P)


def fatias(T, alturas):
    r, y = [], 0
    for h in alturas: r.append(T.g[y:y + h]); y += h
    assert y == T.h; return r
