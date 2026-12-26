"""O que mãos antigas fizeram: colunas, templo, escadaria e ânforas. Usa os mesmos planos e a mesma luz da rocha."""
from base import *

BARRO = [("#0c2052", .42), ("#2a5a8c", .30), ("#7fb0bc", .30), ("#cfe8d8", .42)]
MARMORE = [("#0c2052", .40), ("#1c4a86", .20), ("#8ccbd6", .17), ("#cdeee6", .30)]
LIMO = [("#0f4a5c", .40), ("#2a8c80", .40), ("#74c79a", .42)]
LUZ_DE_DENTRO = [("#3f9fc0", .35), ("#8fe0dc", .42), ("#d8fbe8", .5)]


def coluna(T, cx, topo, base, w, forca=1.0, s=0, capitel=True, pe=True, quebra=0, gomos=9):
    """Coluna canelada. quebra: altura do pedaço que falta no alto (0 = inteira)."""
    y0 = topo + (w * .42 if capitel else 0); n = {}
    for y in range(int(topo), int(base)):
        t = (y - topo) / max(1, base - topo); r = w / 2 * (.9 + .1 * t)
        for x in range(round(cx - r), round(cx + r)):
            u = (x + .5 - cx) / r
            if quebra and y < topo + quebra * (.45 + .55 * u + .35 * ruido(x / 4, s, s)): continue
            a = math.asin(max(-1, min(1, u))) / math.pi * gomos; f = (a + 60.5) % 1
            l = -.95 * u + .1; k = 2 if l > .18 else 1 if l > -.55 else 0
            if u < -.55 and u > -.86: k = 3
            if f < .3 and w > 9: k -= 1
            junta = (y - int(base)) % max(14, int(w * 1.5))
            if junta == 0 and ruido(x / 5, y, s) > -.35: k -= 1
            if abs(u) > .8 and ruido(x / 3, y / 3.2, s + 4) > .55: continue      # lascas na quina
            n[x, y] = max(0, min(3, k))
    memo = {}
    for (x, y), k in n.items():
        q = y // 24
        if q not in memo: memo[q] = T.tons(MARMORE, cx, min(base - 1, q * 24 + 12), forca)
        T.por(x, y, memo[q][k])
    c = T.tons(MARMORE, cx, topo, forca); r = w / 2
    def laje(y, a, h, k):
        for j in range(int(h)):
            for x in range(round(cx - a), round(cx + a)): T.por(x, int(y) + j, c[min(3, k + 1) if j == 0 and x < cx + a * .3 else k if x < cx + a * .35 else max(0, k - 1)])
    if capitel and not quebra:
        h = max(2, w // 6)
        for j in range(h): laje(topo + h + j, r * (1.28 - .1 * j), 1, 2 if j < h - 1 else 0)
        laje(topo, r * 1.4, h, 2)
    if pe:
        c = T.tons(MARMORE, cx, base, forca); h = max(2, w // 7); laje(base - h, r * 1.34, h, 1); laje(base - 2 * h, r * 1.16, h, 2)


def limo(T, pontos, forca=1.0, s=0):
    """Limo que escorre: (x, y, comprimento, largura)."""
    for i, (x, y, h, w) in enumerate(pontos):
        c = T.tons(LIMO, x, y + h / 2, forca)
        for dx in range(w):
            alto = h * (.45 + .55 * acaso(i, dx // 2, s))
            for j in range(int(alto)): T.por(x + dx, y + j, c[2 if j < 2 and dx < w * .6 else 1 if dx < w * .7 and j < alto - 2 else 0])


def porta(T, cx, b0, h, q, forca=1.0, meio=.72, miolo=.42, moldura=None):
    """Porta em arco, acesa por dentro. meio e miolo: tamanho das duas claridades, que mudam quando a luz respira."""
    c = T.tons(LUZ_DE_DENTRO, cx, b0 - h * .4, forca)
    arco = lambda k: cheio([(cx - q * k, b0), (cx - q * k, b0 - h * k)] + [(cx - q * k * math.cos(a), b0 - h * k - q * k * math.sin(a)) for a in (j * math.pi / 10 for j in range(11))] + [(cx + q * k, b0 - h * k), (cx + q * k, b0)])
    if moldura: T.pinta(arco(1.26), moldura)
    T.pinta(arco(1), c[0]); T.pinta(arco(meio), c[1]); T.pinta(arco(miolo), c[2])


def templo(T, cx, base, vao, n, alto, w, forca=1.0, s=0, acesa=True, falta=0):
    """Fachada: n colunas de largura w com distância vao, sobre três degraus, com friso e frontão. falta: quanto do canto direito caiu."""
    meia = (n - 1) / 2 * vao; b0 = base - 7; topo = b0 - alto; c = T.tons(MARMORE, cx, (topo + b0) / 2, forca)
    fundo = T.tons([("#0a1a4a", .46), ("#0e2258", .34)], cx, (topo + b0) / 2, forca)
    T.pinta(cheio([(cx - meia - w * .4, topo), (cx + meia + w * .4, topo), (cx + meia + w * .4, b0), (cx - meia - w * .4, b0)]), fundo[1])
    for i in range(n - 1):                                   # a nave no escuro, com a sombra das colunas de dentro
        x = cx - meia + (i + .5) * vao; T.pinta(cheio([(x - vao * .2, topo + 10), (x + vao * .28, topo + 10), (x + vao * .28, b0), (x - vao * .2, b0)]), fundo[0])
    if acesa: porta(T, cx, b0, alto * .66, vao * .3, forca, moldura=fundo[1])
    for i in range(n): coluna(T, round(cx - meia + i * vao), topo, b0, w, forca, s + i, gomos=7)
    for j, (a, h) in enumerate(((8, 3), (13, 2), (18, 2))):  # degraus
        y = b0 + (0, 3, 5)[j]
        for yy in range(y, y + h):
            for x in range(round(cx - meia - w / 2 - a), round(cx + meia + w / 2 + a)):
                k = 2 if yy == y else 1
                if ruido(x / 9, y, s + 2) > .5: k -= 1
                T.por(x, yy, c[k])
    e0, e1 = round(cx - meia - w * .95), round(cx + meia + w * .95); h = max(9, int(w * .95)); y0 = topo - h; c = T.tons(MARMORE, cx, y0, forca)
    caiu = lambda x, y: falta and x > e1 - falta - (y - y0) * 1.2 + 6 * ruido(y / 5, 1, s) + 4 * ruido(x / 6, y / 4, s)
    for y in range(y0, topo):                                # friso: tríglifos entre duas faixas
        for x in range(e0, e1):
            if caiu(x, y): continue
            j = y - y0; k = 2 if j < 2 else 0 if j == 2 else 1 if j < h - 3 else 2 if j < h - 1 else 0
            if 2 < j < h - 3:
                f = (x - e0) % (vao / 2)
                if f < vao * .19: k = 2 if int(f) % 3 < 2 else 0
            if x > cx + (e1 - cx) * .7: k = max(0, k - 1)
            T.por(x, y, c[k])
    H = (e1 - e0) * .165                                     # frontão: beiral claro e o miolo na sombra
    for y in range(int(y0 - H) - 4, y0):
        t = (y0 - y) / H; m = (e1 - e0) / 2 + 3 - ((e1 - e0) / 2 + 3) * t
        for x in range(round(cx - m), round(cx + m)):
            if caiu(x, y): continue
            d = m - abs(x + .5 - cx); esq = x < cx; beiral = d < 13 or y > y0 - 3
            k = (3 if esq and d < 4 else 2 if esq or d < 5 else 1) if beiral else 0
            if beiral and 9 < d < 13: k = max(0, k - 1)
            T.por(x, y, c[k])
    concha(T, cx, y0 - 5, H * .42, forca)


def concha(T, cx, cy, r, forca=1.0):
    """Relevo de concha, para o meio do frontão."""
    c = T.tons(MARMORE, cx, cy, forca)
    for i in range(7):
        a = -1.25 + i * 2.5 / 6; T.pinta(set(risco([(cx, cy), (cx + math.sin(a) * r, cy - math.cos(a) * r)], False)), c[2 if i < 4 else 1])
    T.pinta(elipse(cx, cy, 2.4, 1.6), c[2])


def escada(T, x, y, n, larg, alto, forca=1.0, s=0, lado=1, grosso=13):
    """Escadaria vista de lado, que desce na direção de lado. Degraus curtos, com a beira gasta."""
    for i in range(n):
        X, Y = x + lado * i * larg, y + i * alto; c = T.tons(MARMORE, X, Y, forca); gasto = acaso(i, 3, s) > .72
        for dx in range(larg):
            xx = X + lado * dx
            for j in range(grosso + alto):
                if gasto and dx >= larg - 2 and j < 2: continue
                T.por(xx, Y + j, c[3 if j == 0 and acaso(i, 5, s) > .3 else 2 if j < 2 else 1 if j < alto + 1 or dx < 2 else 0 if j > grosso + alto - 3 else 1])


def anfora(T, cx, cy, h, a=0.0, forca=1.0, mat=None, alcas=True):
    """Ânfora inteira, girada em a radianos em volta do centro."""
    c = T.tons(mat or BARRO, cx, cy, forca); co, si = math.cos(a), math.sin(a)
    g = lambda x, y: (cx + x * co - y * si, cy + x * si + y * co)
    perfil = ((-.5, .13), (-.46, .15), (-.40, .09), (-.30, .10), (-.18, .24), (0, .30), (.18, .24), (.36, .12), (.48, .05), (.5, .04))
    P = curva([(-w * h, t * h) for t, w in perfil] + [(w * h, t * h) for t, w in perfil[::-1]]); m = cheio([g(*p) for p in P])
    if alcas:
        for l in (-1, 1):
            alca, v, _, _ = tubo([(*g(l * .07 * h, -.42 * h), h * .028), (*g(l * .24 * h, -.42 * h), h * .03), (*g(l * .30 * h, -.28 * h), h * .03), (*g(l * .22 * h, -.10 * h), h * .028)], 8)
            for p in alca: T.por(*p, c[2 if v[p] > .55 else 1])
    n = {}
    for x, y in m:
        dx, dy = x + .5 - cx, y + .5 - cy; u, v = (dx * co + dy * si) / h, (-dx * si + dy * co) / h
        r = next((w0 + (w1 - w0) * (v - t0) / (t1 - t0) for (t0, w0), (t1, w1) in zip(perfil, perfil[1:]) if t0 <= v <= t1), .05); q = max(-1, min(1, u / max(.04, r)))
        nx, ny = q * co, q * si; l = -.6 * nx - .75 * ny + .1
        k = 3 if .42 < l < .62 else 2 if l > .12 else 1 if l > -.42 else 0
        if -.2 < v < -.15 or .05 < v < .1: k = max(0, k - 1)
        n[x, y] = k
    for p, k in limpa(n, 1).items(): T.por(*p, c[k])
