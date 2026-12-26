"""A estátua do panorama 3: uma figura serena, de pé, com diadema de conchas, manto e cetro. Atravessa os quatro andares.

O corpo é um volume só, e as dobras do pano são traços de sombra com um traço de luz ao lado. Os tons são cinco, da
sombra ao brilho, e cada um acompanha a água da altura em que está.
"""
from base import *

PALIDA = [("#131a58", .46), ("#34418e", .40), ("#7480c2", .34), ("#a9b6e2", .265), ("#dfe8fa", .265)]


def cano(pts):
    """tubo() com um ponto a cada pixel, para traço fino e comprido não virar conta de colar."""
    return tubo(pts, max(4, math.ceil(max(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])))))


class Vulto:
    """Um volume de pedra: a máscara, a luz de cada ponto e os traços que a mudam. pinta() leva tudo para o quadro."""

    def __init__(self, m, raio=22, base=1.9, forca=1.35, lado=.75):
        xs, ys = [p[0] for p in m], [p[1] for p in m]; self.m, x0, y0 = m, min(xs) - 4, min(ys) - 4; w, h = max(xs) - x0 + 5, max(ys) - y0 + 5
        D = distancia({(x - x0, y - y0) for x, y in m}, w, h); V = borra(borra([[raio * math.sqrt(1 - (1 - min(1, d / raio)) ** 2) for d in l] for l in D], 2), 2)
        self.l = {}
        for x, y in m:
            i, j = x - x0, y - y0; gx, gy = V[j][i + 1] - V[j][i - 1], V[j + 1][i] - V[j - 1][i]
            self.l[x, y] = base + forca * max(-1.3, min(1.1, lado * gx + .5 * gy))

    def soma(self, m, v):
        for p in m:
            if p in self.l: self.l[p] += v

    def dobra(self, pts, larg=3.0, forca=1.0, luz=.75):
        """Dobra do pano por pontos (x, y), de cima para baixo: nasce fina, engorda e afina. A luz fica à esquerda dela."""
        n = len(pts) - 1; r = lambda i: larg * (.28 + .72 * math.sin(math.pi * (.12 + .74 * i / n)))
        sombra = cano([(x, y, r(i)) for i, (x, y) in enumerate(pts)])[0]; miolo = cano([(x + .4, y, max(.5, r(i) * .5)) for i, (x, y) in enumerate(pts)])[0]
        brilho = cano([(x - r(i) * 1.7, y - .4, r(i) * .9) for i, (x, y) in enumerate(pts)])[0]
        self.soma(brilho - sombra, luz * forca); self.soma(sombra, -.75 * forca); self.soma(miolo, -.6 * forca)

    def pinta(self, T, material=PALIDA, forca=1.0, gasto=0, s=0):
        n = {p: max(0, min(4, math.floor(v + .5 + (gasto and gasto * ruido(p[0] / 9, p[1] / 11, s))))) for p, v in self.l.items()}
        limpa(n, 2); memo = {}
        for (x, y), k in n.items():
            q = y // 16
            if q not in memo: memo[q] = T.tons(material, 312, q * 16 + 8, forca)
            T.por(x, y, memo[q][k])
        return self.m


def tubo_de_pedra(T, pts, material=PALIDA, forca=1.0, base=1.7):
    m, v, _, _ = cano(pts); V = Vulto(m, 9, base, 0)
    for p in m: V.l[p] = base + 2.6 * (v[p] - .45)
    return V.pinta(T, material, forca)


def rosto(T, cx, y0, forca=1.0):
    """Rosto de frente, 42x54, de olhos fechados e sorriso leve. (cx, y0): meio da testa, na linha do cabelo."""
    P = lambda *p: [(cx + x, y0 + y) for x, y in p]
    m = forma(*P((0, -4), (13, -2), (19, 6), (21, 19), (19, 32), (13, 43), (6, 51), (0, 53), (-6, 51), (-13, 43), (-19, 32), (-21, 19), (-19, 6), (-13, -2)))
    V = Vulto(m, 9, 2, 0)
    for x, y in m:
        u, v = (x + .5 - cx) / 23, (y + .5 - y0 - 23) / 33; z = math.sqrt(max(0, 1 - u * u - v * v)); V.l[x, y] = 1.15 + 2.2 * (-.52 * u - .30 * v + .72 * z)
    traco = set()
    for l in (-1, 1):
        e = lambda *p: P(*((l * x, y) for x, y in p))
        V.soma(forma(*e((3.5, 16), (9, 14), (17, 16.5), (17.5, 21), (11, 21.5), (4, 21))), -1.0 if l > 0 else -.85)       # órbita, debaixo da sobrancelha
        palpebra = forma(*e((5, 21), (10.5, 18.4), (16.5, 21), (15.5, 24.5), (10.5, 26), (6, 24.5)))                     # pálpebra redonda
        V.soma({p for p in palpebra if p[1] < y0 + 22}, .75); V.soma({p for p in palpebra if p[1] >= y0 + 22}, -.35)
        V.soma(set(risco(e((3.5, 14.5), (9, 11.6), (14, 12), (18, 15)))), .9)                                              # fio da sobrancelha
        cilio = set(risco(e((4.6, 23.6), (7.5, 25.6), (11, 26.4), (14.5, 25.2), (17.6, 22.4)))); traco |= {(p, 0) for p in cilio} | {((x, y + 1), 1) for x, y in cilio if abs(x - cx) > 7}
        traco |= {(p, 1) for p in risco(e((4, 15.6), (9, 12.8), (14, 13.2), (18, 16.4)))}
    V.soma(forma(*P((1, 15), (3, 20), (4.2, 28), (6.4, 33), (5, 36), (1, 36.4))), -1.1)                                    # nariz: o lado da sombra
    V.soma(forma(*P((-1.8, 14), (.6, 14), (1, 30), (1.4, 34), (-2.6, 34.4), (-3.2, 31))), .6)
    traco |= {(p, 0 if p[0] > cx - 2 else 1) for p in risco(P((-4.6, 34.6), (-3, 36), (0, 36.6), (3.4, 36), (5, 34.4)))}
    V.soma(forma(*P((-1.6, 37.4), (1.8, 37.4), (1.4, 40), (-1.2, 40))), -.5)
    boca = set(risco(P((-9, 39.4), (-6.4, 41.4), (-2.6, 41.4), (0, 42), (2.6, 41.4), (6.4, 41.4), (9, 39.4)))); traco |= {(p, 0) for p in boca}
    V.soma(forma(*P((-5.5, 42.4), (0, 43), (5.5, 42.4), (3.5, 45.4), (-3.5, 45.4))), .75); traco |= {(p, 1) for p in risco(P((-3.6, 46.4), (0, 47), (3.6, 46.4)))}
    V.soma({p for p in m if p[0] > cx + 13 - max(0, p[1] - y0 - 34) * .55}, -.7)
    V.pinta(T, forca=forca)
    for (x, y), k in sorted(traco, key=lambda t: -t[1]): T.por(x, y, T.tons(PALIDA, cx, y, forca)[k])
    return m


def concha_do_diadema(T, cx, base, R, gomos, forca=1.0):
    """Concha em leque, com gomos que saem da base."""
    m = {(x, y) for x, y in elipse(cx, base, R, R * 1.05) if y < base}; V = Vulto(m, 6, 2, 0)
    for x, y in m:
        a = math.atan2(x + .5 - cx, base - y); r = math.hypot(x + .5 - cx, base - y) / R; g = (a / math.pi + .5) * gomos % 1
        if r > .9 + .1 * math.sin(math.pi * g): V.l[x, y] = -9; continue
        V.l[x, y] = 2.2 - .9 * math.sin(a) + (.7 if g < .42 else -.2 if g < .74 else -1.4) + .5 * (r - .6)
    for p in [p for p, v in V.l.items() if v < -5]: del V.l[p]
    V.pinta(T, forca=forca); tubo_de_pedra(T, [(cx - R * .5, base, 2), (cx, base + 1.6, 2.4), (cx + R * .5, base, 2)], forca=forca)


lado = lambda cx, y0, l, *p: [(cx + l * x, y0 + y) + tuple(r) for x, y, *r in p]


def veu_da_cabeca(T, cx, y0, forca=1.0):
    e = lambda l, *p: lado(cx, y0, l, *p)
    veu = Vulto(forma(*e(1, (0, -20), (18, -17), (29, -4), (33, 16), (34, 40), (42, 66), (52, 104), (0, 112), (-52, 104), (-42, 66), (-33, 40), (-33, 16), (-29, -4), (-18, -17))), 16, 1.25, .9)
    for l in (-1, 1):
        for a in (0, 6): veu.dobra(e(l, (29 - a, 8), (30 - a, 34), (35 - a, 58), (47 - a * 1.6, 82)), 2.6)
    veu.pinta(T, forca=forca)


def cabeca(T, cx, y0, forca=1.0):
    """Pescoço, rosto, cabelo em ondas e diadema."""
    e = lambda l, *p: lado(cx, y0, l, *p); colo = Vulto(forma(*e(1, (-11, 44), (11, 44), (11.5, 66), (24, 80), (13, 92), (0, 97), (-13, 92), (-24, 80), (-11.5, 66))), 10, 1.75, 1.0)
    colo.soma({p for p in colo.m if p[1] < y0 + 60 + (p[0] - cx) * .3}, -1.3); colo.soma({p for p in colo.m if p[0] > cx + 5}, -.6); colo.pinta(T, forca=forca)
    rosto(T, cx, y0, forca)
    for l in (1, -1):                                        # ondas do cabelo, de fora para dentro
        for k, (dx, r) in enumerate(((7, 4.2), (3.4, 4), (0, 3.6))):
            tubo_de_pedra(T, e(l, (2 + dx * .4, -9 - dx * .5, 3), (12 + dx * .6, -6 - dx * .4, r), (20 + dx * .7, 5, r), (21.5 + dx, 20, r), (19.4 + dx, 34, r), (22.5 + dx * 1.3, 50, r * .95), (20.5 + dx * 1.7, 66, r * .9), (24 + dx * 1.9, 82, r * .8), (21 + dx * 2, 98, r * .35)), forca=forca, base=1.9 if l < 0 else 1.45)
    faixa = cano([(cx - 25, y0 - 1, 2.6), (cx - 14, y0 - 9, 3), (cx, y0 - 12, 3.2), (cx + 14, y0 - 9, 3), (cx + 25, y0 - 1, 2.6)])[0]; Vulto(faixa, 4, 2.4, 1).pinta(T, forca=forca)
    for x, y, R, g in ((-19, -6, 9, 6), (19, -6, 9, 6), (0, -11, 15, 9)): concha_do_diadema(T, cx + x, y0 + y, R, g, forca)


def cetro(T, x, topo, base, forca=1.0):
    """Haste comprida, com três pontas curvas e macias no alto, como uma flor."""
    tubo_de_pedra(T, [(x, topo + 24, 2.6), (x, (topo + base) / 2, 2.8), (x, base, 3)], forca=forca, base=1.8)
    for l in (-1, 1): tubo_de_pedra(T, [(x, topo + 30, 2.6), (x + l * 8, topo + 26, 2.8), (x + l * 13, topo + 15, 2.6), (x + l * 11, topo + 4, 1.4)], forca=forca, base=1.9 if l < 0 else 1.5)
    tubo_de_pedra(T, [(x, topo + 28, 2.8), (x, topo + 12, 3.2), (x, topo - 5, 1.2)], forca=forca, base=2)
    for y, r in ((topo + 32, 4.6), (topo + 38, 3.6), (topo + 118, 4), (base - 40, 4)): tubo_de_pedra(T, [(x - r * .5, y, 2.2), (x + r * .5, y, 2.2)], forca=forca, base=2.1)


def estatua(T, cx=312, topo=52, forca=1.0):
    """cx: eixo do corpo. topo: linha do cabelo. Do diadema à barra do vestido são 430 px."""
    q = lambda *p: [(cx + x, topo + y) for x, y in p]
    veu_da_cabeca(T, cx, topo, forca)
    corpo = forma(*q((-14, 76), (-36, 82), (-56, 92), (-61, 112), (-54, 150), (-52, 190), (-58, 250), (-62, 320), (-64, 380), (-62, 414), (76, 414), (78, 380), (76, 300), (74, 220), (70, 150), (67, 112), (58, 93), (36, 82), (14, 76)))
    tunica = Vulto(corpo, 34, 1.95, 1.05)                     # vestido: dobras finas que se juntam no cinto
    for a, b, c, w in ((-40, -36, -50, 2.4), (-27, -25, -34, 2.2), (-13, -13, -18, 2.6), (1, -2, -2, 2.2), (14, 9, 12, 2.4)):
        tunica.dobra(q((a, 98), (a * 1.02, 124), (b, 150)), w, .9); tunica.dobra(q((b, 160), ((b + c) / 2 - 2, 240), (c + 1, 330), (c, 412)), w * 1.25)
    for k in range(3): tunica.dobra(q((-22 + 3 * k, 80 + 5 * k), (-4, 92 + 9 * k), (18 - 3 * k, 80 + 6 * k)), 1.6, .8)      # gola em curvas
    cinto = cano([(*p, 3.2) for p in q((-54, 150), (-26, 157), (4, 156), (30, 150))])[0]; tunica.soma(cinto, .9); tunica.soma({(x, y + 4) for x, y in cinto} - cinto, -1.2)
    tunica.pinta(T, forca=forca, gasto=.35, s=3)
    manto = forma(*q((22, 80), (30, 110), (18, 150), (-8, 188), (-40, 214), (-62, 232), (-68, 262), (-66, 330), (-60, 372), (-38, 386), (0, 392), (40, 402), (82, 410), (84, 340), (82, 250), (78, 170), (70, 116), (56, 92), (38, 82)))
    M = Vulto(manto, 30, 2.1, 1.15); sombra = {(x + 3, y + 5) for x, y in manto} | {(x - 2, y + 7) for x, y in manto}
    T_ = [p for p in sombra - manto if p in corpo]; tons = {}
    for x, y in T_: T.por(x, y, tons.setdefault(y // 16, T.tons(PALIDA, cx, y // 16 * 16 + 8, forca))[0])
    # Dobras do manto: as de cima caem do ombro, as de baixo se abrem a partir da mão, no quadril.
    for p, w in (((34, 88), (42, 120), (34, 160), (6, 200), (-34, 226)), 3), (((46, 92), (54, 130), (48, 172), (16, 216), (-34, 246)), 3.6), (((60, 104), (66, 150), (58, 196), (22, 238), (-40, 274)), 3.2): M.dobra(q(*p), w)
    for p, w in (((44, 212), (4, 250), (-40, 296), (-58, 344)), 3.4), (((52, 214), (20, 262), (-22, 312), (-48, 366)), 4.2), (((56, 222), (30, 280), (-4, 340), (-24, 384)), 3.8), (((60, 226), (42, 290), (20, 350), (6, 390)), 4.4), (((64, 226), (56, 300), (44, 350), (34, 398)), 3.8), (((70, 224), (70, 300), (64, 360), (62, 404)), 3.2): M.dobra(q(*p), w)
    beira = {p for p in manto if (p[0], p[1] - 1) not in manto or (p[0] - 1, p[1]) not in manto}; M.soma(beira, 1.1)
    M.soma({p for p in manto if p[1] > topo + 366 and (p[0], p[1] + 3) not in manto}, -.6)
    M.pinta(T, forca=forca, gasto=.15, s=8)
    tubo_de_pedra(T, [(*p, r) for p, r in zip(q((66, 168), (68, 200), (56, 218), (44, 219)), (9, 9, 7.4, 6))], forca=forca, base=1.5)   # a mão que segura o manto
    for k in range(4): tubo_de_pedra(T, [(*p, 2.1) for p in q((50 - k * .8, 212 + 4 * k), (42 - k * .6, 214 + 4 * k), (38, 217 + 4 * k))], forca=forca, base=2.2)
    # Pés, à frente da barra.
    for x in (-26, 14): tubo_de_pedra(T, [(*q((x, 408))[0], 7), (*q((x - 5, 416))[0], 7), (*q((x - 10, 419))[0], 5)], forca=forca, base=1.9)
    cetro(T, cx - 90, topo + 6, topo + 420, forca)
    # Braço do cetro: a manga cai do antebraço.
    manga = Vulto(forma(*q((-46, 90), (-60, 100), (-68, 124), (-80, 142), (-84, 152), (-80, 190), (-84, 240), (-78, 268), (-66, 276), (-56, 262), (-52, 220), (-48, 170), (-42, 130))), 14, 1.95, 1.1)
    for p, w in (((-58, 108), (-60, 140), (-58, 190), (-60, 256)), 2.8), (((-68, 134), (-70, 170), (-68, 214), (-71, 266)), 2.8), (((-78, 150), (-78, 190), (-78, 236)), 1.8): manga.dobra(q(*p), w)
    manga.pinta(T, forca=forca, gasto=.3, s=5)
    tubo_de_pedra(T, [(*p, r) for p, r in zip(q((-76, 152), (-84, 138), (-90, 122)), (8, 7, 5.6))], forca=forca, base=2)
    for k in range(4): tubo_de_pedra(T, [(*p, 2.3) for p in q((-83, 110 + 4.4 * k), (-90, 108.6 + 4.4 * k), (-96, 111 + 4.4 * k))], forca=forca, base=2.1)
    cabeca(T, cx, topo, forca)
    return corpo | manto
