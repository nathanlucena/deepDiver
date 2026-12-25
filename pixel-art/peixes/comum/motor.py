"""Motor de desenho dos peixes a 32 px por unidade: formas por curva, luz por volume em rampas curtas e contorno de 1 px.

Só biblioteca padrão. A tela guarda cores hex ou None: não existe pixel semitransparente nem interpolação.
"""
import math, os, sys
sys.dont_write_bytecode = True

K = "#1b1a33"                       # contorno do guia
LUZ = (-0.38, -0.74, 0.555)         # de cima, à esquerda


# ---------- geometria
def curva(pts, fechada=True, passo=10):
    """Catmull-Rom pelos pontos. Ponto com 3 valores (x, y, 1) é quina viva."""
    n = len(pts); P = [(p[0], p[1]) for p in pts]; Q = [len(p) > 2 and p[2] for p in pts]; r = []
    for i in range(n if fechada else n - 1):
        a, b, c, d = (P[(i + k) % n] if fechada else P[max(0, min(n - 1, i + k))] for k in (-1, 0, 1, 2))
        if Q[i]: a = b
        if Q[(i + 1) % n]: d = c
        for s in range(passo):
            t = s / passo
            r.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                  + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    if not fechada: r.append(P[-1])
    return r


def cheio(poly):
    """Pixels cujo centro cai dentro do polígono."""
    m = set(); n = len(poly)
    for y in range(math.floor(min(p[1] for p in poly)), math.ceil(max(p[1] for p in poly)) + 1):
        yc = y + 0.5; xs = []
        for i in range(n):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
            if (y1 <= yc) != (y2 <= yc): xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(math.ceil(a - 0.5), math.ceil(b - 0.5)): m.add((x, y))
    return m


def forma(*pts): return cheio(curva(pts))
def reto(*pts): return cheio(list(pts))
def elipse(cx, cy, rx, ry): return {(x, y) for y in range(int(cy - ry) - 1, int(cy + ry) + 2) for x in range(int(cx - rx) - 1, int(cx + rx) + 2)
                                    if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}
V4 = ((1, 0), (-1, 0), (0, 1), (0, -1)); V8 = V4 + ((1, 1), (-1, -1), (1, -1), (-1, 1))
def borda(m): return {(x + a, y + b) for x, y in m for a, b in V4} - m
def alarga(m): return m | borda(m)


def risco(pts, liso=True):
    """Linha de 1 px sem cantos em L."""
    c = curva(pts, False, 24) if liso else pts; s = []
    for (x1, y1), (x2, y2) in zip(c, c[1:]):
        n = max(1, int(max(abs(x2 - x1), abs(y2 - y1)) * 2))
        for i in range(n + 1):
            p = (math.floor(x1 + (x2 - x1) * i / n), math.floor(y1 + (y2 - y1) * i / n))
            if not s or s[-1] != p: s.append(p)
    i = 1
    while i < len(s) - 1:
        a, b, c3 = s[i - 1], s[i], s[i + 1]
        if abs(a[0] - c3[0]) == 1 and abs(a[1] - c3[1]) == 1: del s[i]
        else: i += 1
    return s


# ---------- luz
def domo(m, R):
    """Valor de luz (-1 a 1) de cada pixel, tratando a forma como um volume inflado de raio R."""
    fora = list(borda(m)); d = {}
    for x, y in m: d[x, y] = math.sqrt(min((x - a) ** 2 + (y - b) ** 2 for a, b in fora)) - 0.5
    h = {p: R * math.sqrt(1 - (1 - min(1, v / R)) ** 2) for p, v in d.items()}
    for _ in range(3):
        h = {(x, y): sum(h.get((x + a, y + b), 0) for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9 for x, y in h}
    v = {}
    for x, y in m:
        g = lambda a, b: h.get((x + a, y + b), 0)
        nx, ny = (g(-1, 0) - g(1, 0)) / 2, (g(0, -1) - g(0, 1)) / 2
        v[x, y] = (nx * LUZ[0] + ny * LUZ[1] + LUZ[2]) / math.sqrt(nx * nx + ny * ny + 1)
    return v


def esfera(m, cx, cy, rx, ry):
    v = {}
    for x, y in m:
        a, b = (x + .5 - cx) / rx, (y + .5 - cy) / ry; q = min(1, a * a + b * b)
        v[x, y] = a * LUZ[0] + b * LUZ[1] + math.sqrt(1 - q) * LUZ[2]
    return v


def tubo(pts, passo=14):
    """Tubo por pontos (x, y, raio). Devolve máscara, luz, t de 0 a 1 ao longo e lado de -1 a 1 (positivo embaixo)."""
    c = curva([(p[0], p[1]) for p in pts], False, passo); n = len(c); R = []
    for i in range(n):
        k = min(len(pts) - 2, i // passo); f = i / passo - k
        R.append(pts[k][2] * (1 - f) + pts[k + 1][2] * f)
    v, T, lado = {}, {}, {}; melhor = {}
    for i, ((cx, cy), r) in enumerate(zip(c, R)):
        a, b = c[max(0, i - 1)], c[min(n - 1, i + 1)]; q = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / q, (b[0] - a[0]) / q
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                sx, sy = (x + .5 - cx) / r, (y + .5 - cy) / r; e = sx * sx + sy * sy
                if e <= 1 and e < melhor.get((x, y), 9):
                    melhor[x, y] = e; v[x, y] = sx * LUZ[0] + sy * LUZ[1] + math.sqrt(1 - e) * LUZ[2]
                    T[x, y] = i / (n - 1); lado[x, y] = sx * nx + sy * ny
    return set(v), v, T, lado


CORTES = {3: (0.18, 0.72), 4: (0.02, 0.36, 0.84), 5: (-0.12, 0.24, 0.64, 0.90)}


class Tela:
    def __init__(self, w, h): self.w, self.h, self.p, self.linhas, self.traco = w, h, {}, {K}, set()

    def por(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h: self.p[x, y] = c; self.traco.discard((x, y))

    def pinta(self, m, c):
        for x, y in m: self.por(x, y, c)

    def contorno(self, m, cor=K, luz=None, onde=None):
        """1 px em volta da máscara. luz: cor do contorno do lado iluminado (contorno seletivo)."""
        self.linhas |= {cor} | ({luz} if luz else set())
        for x, y in borda(m):
            if onde and not onde(x, y): continue
            aceso = luz and ((x, y + 1) in m or ((x + 1, y) in m and (x, y - 1) not in m))
            self.por(x, y, luz if aceso else cor); self.traco.add((x, y))

    def parte(self, m, rampa, R=8, v=None, zonas=(), soma=None, linha=K, luz=None, rim=None, contorno=True, cortes=None):
        """Pinta um volume. zonas: (máscara, rampa) troca a rampa; (máscara, número) sobe ou desce tons; um terceiro valor soma luz."""
        v = v or domo(m, R); nivel, ramp = {}, {}
        for p in m:
            r, d, ganho = rampa, 0, 0
            for zm, z, *mais in zonas:
                if p in zm:
                    if mais: ganho += mais[0]
                    if isinstance(z, (int, float)): d += z
                    else: r = z
            val = v[p] + ganho + (soma(*p) if soma else 0)
            k = sum(val > c for c in (cortes or CORTES[len(r)]))
            nivel[p] = max(0, min(len(r) - 1, k + d)); ramp[p] = r
        cor = {p: ramp[p][nivel[p]] for p in m}
        for _ in range(3):                               # some com pixel solto e com dente de 1 px nas faixas
            troca = {}
            for (x, y), c in cor.items():
                viz = [cor[x + a, y + b] for a, b in V8 if (x + a, y + b) in cor]
                if len(viz) > 3 and viz.count(c) <= 2: troca[x, y] = max(set(viz), key=lambda q: (viz.count(q), q))
            cor.update(troca)
        if rim:
            for x, y in m:
                if (x, y + 1) not in m and v[x, y] < 0.25: cor[x, y] = rim
        if contorno: self.contorno(m, linha, luz)
        for (x, y), c in cor.items(): self.por(x, y, c)
        return v

    def fina(self, m, rampa, raios=(), linha=K, luz=None, base=None, longe=1, contorno=True, cor_raio=0):
        """Nadadeira: três tons do pé à ponta, com raios de 1 px. raios: listas de pontos."""
        if contorno: self.contorno(m, linha, luz)
        bx, by = base; mx = max(math.hypot(x - bx, y - by) for x, y in m) or 1; n = len(rampa)
        for x, y in m:
            d = math.hypot(x - bx, y - by) / mx * longe
            self.por(x, y, rampa[max(1 if n > 2 else 0, min(n - 1, int(1 + d * (n - 1))))])
        for r in raios:
            for p in risco(r):
                if p in m: self.por(*p, rampa[cor_raio])

    def linha(self, pts, c, so=None, liso=True):
        for p in risco(pts, liso):
            if so is None or p in so: self.por(*p, c)

    def dente(self, a, b, ponta, claro, sombra, linha=K, contorno=True):
        m = cheio([a, ponta, b]) or {(int(ponta[0]), int(ponta[1]))}
        if contorno: self.contorno(m, linha)
        self.pinta(m, claro)
        if len(m) > 5:
            for x, y in m:
                if (x + 1, y) not in m: self.por(x, y, sombra)
        return m

    def carimbo(self, x, y, linhas, cores):
        for j, l in enumerate(linhas):
            for i, c in enumerate(l):
                if c != ".": self.por(x + i, y + j, cores[c])

    def reduz(self, n=16):
        """Junta as cores mais parecidas até caber em n. A mais usada do par fica; o contorno nunca muda."""
        lab = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
        while True:
            q = {}
            for c in self.p.values(): q[c] = q.get(c, 0) + 1
            if len(q) <= n: return self
            def custo(a, b):
                (r, g, z), (r2, g2, z2) = lab(a), lab(b); m = (r + r2) / 2
                d = (2 + m / 256) * (r - r2) ** 2 + 4 * (g - g2) ** 2 + (2 + (255 - m) / 256) * (z - z2) ** 2
                return d * min(q[a], q[b]) ** 0.35
            a, b = min(((a, b) for a in q for b in q if a < b and K not in (a, b)), key=lambda t: custo(*t))
            if q[a] < q[b]: a, b = b, a
            self.p = {p: a if c == b else c for p, c in self.p.items()}
            if b in self.linhas: self.linhas = (self.linhas - {b}) | {a}

    def limpa(self):
        """Tira contorno sobrando nos cantos e dá a cada pixel solto a cor da vizinhança. Brilho branco fica."""
        t = self.traco & set(self.p); fora = lambda q: q not in self.p and 0 <= q[1] < self.h
        for x, y in [q for q in sorted(t) if any(fora((q[0] + a, q[1] + b)) for a, b in V4)]:
            if all((x + a, y + b) not in self.p or (x + a, y + b) in t for a, b in V4): del self.p[x, y]
        for _ in range(2):
            troca = {}
            for (x, y), c in self.p.items():
                if c == "#ffffff": continue
                viz = [self.p.get((x + a, y + b)) for a, b in V8]
                if c in viz: continue
                fora = None in [self.p.get((x + a, y + b)) for a, b in V4]
                op = [v for v in viz if v and (v in self.linhas) == (fora or c in self.linhas)] or [v for v in viz if v]
                if op: troca[x, y] = max(sorted(set(op)), key=op.count)
            self.p.update(troca)
        return self

    def grade(self):
        return [[self.p.get((x, y)) for x in range(self.w)] for y in range(self.h)]

    def caixa(self):
        a, b = zip(*self.p); return min(a), min(b), max(a) + 1, max(b) + 1

    def texto(self, titulo):
        S = "kabcdefghijlmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        ordem = sorted(set(self.p.values()), key=lambda c: (c != K, c not in self.linhas, sum(int(c[i:i + 2], 16) for i in (1, 3, 5))))
        s = dict(zip(ordem, S)); s[None] = "."
        pal = ["paleta:", ". = transparente"] + [f"{s[c]} = {c} {'contorno' if c in self.linhas else 'cor'}" for c in ordem]
        return "\n".join([f"# {titulo} {self.w}x{self.h}, luz de cima à esquerda, 32 px por unidade"] + pal + ["grade:"]
                         + ["".join(s[c] for c in l) for l in self.grade()]) + "\n", len(ordem)
