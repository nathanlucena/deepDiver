"""Corais, esponjas, algas e cristais dos panoramas. Tudo sem contorno: a forma aparece pela luz e pela cor.

Cada função desenha num Quadro. mat é o material (do escuro ao claro) e forca, o plano: menos de 1 fica mais longe.
"""
from base import *

ROSA = [("#4a3a94", .34), ("#9a5cb0", .42), ("#dd8fb8", .48), ("#f8c8cc", .56)]
VERDE = [("#0f5570", .40), ("#239084", .42), ("#6fcfa2", .46), ("#c8f2c0", .54)]
AZUL = [("#2f3fa0", .40), ("#5f70d4", .46), ("#98acf2", .52), ("#d6e0ff", .60)]
LILAS = [("#3a2f86", .36), ("#7a62c0", .42), ("#b79ae0", .48), ("#e8d2f6", .56)]
KELP = [("#0a2f3c", .42), ("#1c5f56", .44), ("#4f9a5e", .46), ("#a8cf74", .50)]
CRISTAL = [("#2a3f9a", .34), ("#4f7fd0", .40), ("#86c4ec", .46), ("#d2f4fa", .56)]


def galho(T, pts, c, cortes=(.05, .45, .86), passo=10):
    """Ramo redondo por pontos (x, y, raio), com a luz do lado de cima e da esquerda. c: do escuro ao claro."""
    m, v, t, _ = tubo(pts, passo); n = limpa({p: sum(v[p] > k for k in cortes) for p in m}, 1)
    for p, k in n.items(): T.por(*p, c[min(k, len(c) - 1)])
    return t


def leque(T, cx, base, R, mat=ROSA, forca=1.0, s=0, abre=1.0, inclina=0.0, grosso=1.0):
    """Gorgônia: um leque de ramos finos que se dividem sem se cruzar, com a renda entre eles quase da cor da água."""
    c = T.tons(mat, cx, base - R * .5, forca); alvos, g = [], 3.6
    for j in range(-int(R / g) - 1, int(R / g) + 2):
        for i in range(-int(R / g) - 1, int(R / g) + 2):
            x, y = (i + .5 + .8 * (acaso(i, j, s) - .5)) * g, (j + .5 + .8 * (acaso(i, j, s + 1) - .5)) * g; r = math.hypot(x, y); a = math.atan2(x, -y)
            if .24 * R < r < R * (.93 + .09 * math.sin(a * 6 + s)) * (1 - .1 * a * a) and abs(a) < 1.2 * abre: alvos.append((x, y))
    co, si = math.cos(inclina), math.sin(inclina); N = colonia(0, 0, alvos); P = {}
    for x, y, p, w in N[1:]:
        a, b, _, _ = N[p]; r = (.45 + .16 * w ** .55) * grosso
        for t in (0, .5):
            X, Y = x + (a - x) * t, y + (b - y) * t; X, Y = cx + X * co - Y * si, base + X * si + Y * co
            for yy in range(math.floor(Y - r + .5), math.floor(Y + r + .5) + 1):
                for xx in range(math.floor(X - r + .5), math.floor(X + r + .5) + 1): P[xx, yy] = max(P.get((xx, yy), 0), w)
    renda = {(x + a, y + b) for x, y in P for a in (-1, 0, 1) for b in (-1, 0, 1)} - set(P)
    T.pinta(renda, T.tons(mat, cx, base - R * .5, forca * .45)[1])
    for (x, y), w in P.items():
        lado = (x - cx) / R + (y - base + R * .8) / R * .6 + .45 * ruido(x / 8, y / 8, s)
        k = 0 if w > 9 and lado > .25 else 1 if w > 5 or lado > .5 else 3 if w <= 2 and lado < -.2 else 2
        T.por(x, y, c[k])


def tubos(T, x, base, lista, mat=AZUL, forca=1.0, s=0):
    """Esponjas em tubo. lista: (deslocamento, largura, altura, inclinação), de trás para a frente."""
    for i, (dx, w, h, inc) in enumerate(lista):
        X = x + dx; c = T.tons(mat, X, base - h * .5, forca); r = w / 2
        for y in range(h):
            t = y / h; q = r * (.86 + .22 * t ** 2 + .05 * math.sin(y / 4 + i)); a = X + inc * t * t
            for xx in range(round(a - q), round(a + q)):
                u = (xx + .5 - a) / q; k = 3 if -.72 < u < -.42 and t > .12 + .1 * (i % 3) else 2 if u < .02 else 1 if u < .62 else 0
                if t < .16: k = min(k, 1)
                T.por(xx, base - 1 - y, c[k])
        a, q, y = X + inc, r * 1.12, base - h; alt = max(1.6, r * .42)
        T.pinta(elipse(a, y, q, alt + .6), c[2]); T.pinta({p for p in elipse(a, y, q, alt + .6) if p[0] < a - q * .1 or p[1] < y - alt * .3}, c[3])
        T.pinta(elipse(a + .2, y + .2, q - 1.6, max(.8, alt - .7)), c[0])


def cerebro(T, cx, base, rx, ry, mat=VERDE, forca=1.0, s=0):
    """Coral-cérebro: cúpula redonda com sulcos em curva."""
    c = T.tons(mat, cx, base - ry * .5, forca); n = {}
    for x, y in elipse(cx, base, rx, ry):
        if y >= base: continue
        u, v = (x + .5 - cx) / rx, (y + .5 - base) / ry; z = math.sqrt(max(0, 1 - u * u - v * v)); l = -.42 * u - .8 * v + .3 * z
        k = 0 if l < .02 else 1 if l < .42 else 2 if l < .86 else 3
        X, Y = u * rx / (.5 + .5 * z), v * ry / (.5 + .5 * z)
        if (1.9 * ruido(X / 8, Y / 7, s + 11) + X / 11) % 1 < .3: k = max(0, k - 1)
        n[x, y] = k
    for p, k in limpa(n, 1).items(): T.por(*p, c[k])


def chifre(T, cx, base, R, mat=ROSA, forca=1.0, s=0, ramos=5):
    """Coral chifre-de-veado: ramos grossos que sobem e se abrem, com a ponta clara e redonda."""
    c = T.tons(mat, cx, base - R * .5, forca); r = max(1.3, R / 13); L = []
    for i in range(ramos):
        a = (i - (ramos - 1) / 2) / max(1, (ramos - 1) / 2) * .95 + .16 * (acaso(i, 1, s) - .5); h = R * (1 - .28 * abs(a) + .12 * acaso(i, 2, s) - .06)
        p = [(cx + math.sin(a) * h * t * (.55 + .45 * t), base - h * t * (1.02 - .1 * abs(a)), r * (1.25 - .35 * t)) for t in (0, .3, .62, 1)]
        L.append((abs(a) > .5, p)); lado = 1 if i % 2 else -1; b = p[2]
        L.append((True, [(b[0], b[1], r), (b[0] + lado * R * .13, b[1] - R * .1, r * .9), (b[0] + lado * R * .17, b[1] - R * .27, r * .85)]))
    for atras, p in sorted(L, key=lambda q: not q[0]):
        t = galho(T, p, c[:2] + c[1:2] if atras else c[:3], (.02, .42))
        T.pinta({q for q, k in t.items() if k > .8}, c[2] if atras else c[3])


def mesa(T, cx, base, R, mat=AZUL, forca=1.0, s=0, andares=2):
    """Coral-mesa: pratos sobrepostos em cima de um pé, claros em cima e escuros por baixo."""
    c = T.tons(mat, cx, base - R * .4, forca)
    T.pinta(forma((cx - R * .2, base), (cx - R * .1, base - R * .3), (cx - R * .22, base - R * .55), (cx + R * .22, base - R * .55), (cx + R * .12, base - R * .3), (cx + R * .24, base)), c[0])
    for i in range(andares):
        r = R * (1 - .34 * i); x, y = cx + R * .16 * (-1) ** i * (i > 0), base - R * (.5 + .3 * i); h = max(2, r * .2)
        beira = lambda a: 1 + .06 * math.sin(a * 5 + s) + .04 * math.sin(a * 9 + s * 2)
        disco = lambda k, dy: cheio([(x + r * k * beira(a) * math.cos(a), y + dy + h * k * beira(a) * math.sin(a)) for a in (j * math.pi / 20 for j in range(40))])
        T.pinta(disco(.92, h * .75), c[0]); T.pinta(disco(1, h * .28), c[1]); T.pinta(disco(1, 0), c[2])
        T.pinta({q for q in disco(1, 0) - disco(.93, h * .3) if q[0] < x + r * .3 and q[1] < y + h * .4}, c[3])


def barril(T, cx, base, w, h, mat=LILAS, forca=1.0, s=0):
    """Esponja-barril: vaso bojudo com gomos em pé e a boca escura."""
    c = T.tons(mat, cx, base - h * .5, forca); perfil = lambda t: w / 2 * (.62 + .62 * math.sin(math.pi * (.16 + .6 * t)) - .18 * t)
    n = {}
    for y in range(h):
        t = y / h; q = perfil(t) - (3 - y if y < 3 else 0)
        for x in range(round(cx - q - 1), round(cx + q + 1)):
            u = (x + .5 - cx) / (q + .7 * math.sin(x * 1.1))
            if abs(u) > 1: continue
            gomo = math.sin(math.asin(max(-1, min(1, u))) * w / 3.4 + .5 * math.sin(y / 9)); l = -.75 * u + .25 + .42 * gomo
            n[x, base - 1 - y] = 0 if l < -.45 else 1 if l < .18 else 2 if l < .95 else 3
    for p, k in limpa(n, 1).items(): T.por(*p, c[k])
    q = perfil(1); y = base - h
    T.pinta(elipse(cx, y, q + 1, q * .3 + 1), c[2]); T.pinta({p for p in elipse(cx, y, q + 1, q * .3 + 1) if p[0] < cx - q * .15}, c[3]); T.pinta(elipse(cx, y + .5, q - 1.6, q * .3 - .8), c[0])


def capim(T, x, base, lista, mat=VERDE, forca=1.0, fase=0.0):
    """Folhas compridas que sobem do chão. lista: (deslocamento, altura, largura, inclinação)."""
    for i, (dx, h, w, inc) in enumerate(lista):
        c = T.tons(mat, x + dx, base - h * .5, forca)
        for y in range(h):
            t = y / h; a = x + dx * min(1, .5 + 2.2 * t) + inc * t ** 1.6 + 1.6 * t * math.sin(fase + i * 1.3 - t * 3); q = w / 2 * (1 - t ** 3) * min(1, .55 + 4 * t) + .3
            X0, X1 = round(a - q), max(round(a - q) + 1, round(a + q))
            for xx in range(X0, X1): T.por(xx, base - 1 - y - i % 3, c[(2 if t > .55 else 1) + (xx == X0 and t > .3 and X1 - X0 > 1) - (xx == X1 - 1 and X1 - X0 > 1)])


def cristais(T, x, base, lista, mat=CRISTAL, forca=1.0, brilho=0):
    """Prismas que saem da pedra. lista: (deslocamento, largura, altura, inclinação), de trás para a frente. brilho sobe um tom."""
    for i, (dx, w, h, inc) in enumerate(lista):
        c = T.tons(mat, x + dx, base - h * .5, forca); a = x + dx; r = w / 2; tx, ty = a + inc, base - h; ponta = w * .8
        e = lambda k, t: (a + k * r + inc * t, base - h * t)
        ombro = 1 - ponta / h
        T.pinta(cheio([e(-1, 0), e(-1, ombro), (tx - r * .2, ty), e(-.25, ombro - .04), e(-.25, 0)]), c[min(3, 2 + brilho)])
        T.pinta(cheio([e(-.3, 0), e(-.3, ombro - .04), (tx - r * .2, ty), e(.45, ombro - .02), e(.45, 0)]), c[1 + (brilho > 1)])
        T.pinta(cheio([e(.4, 0), e(.4, ombro - .02), (tx - r * .2, ty), e(1, ombro + .03), e(1, 0)]), c[0])
        T.pinta({q for q in risco([e(-.3, .12), e(-.3, ombro - .04), (tx - r * .2, ty)], False)}, c[3])


def anemona(T, cx, base, R, mat=ROSA, forca=1.0, fase=0.0, n=9):
    """Anêmona: pé baixo e uma coroa de tentáculos moles. fase move as pontas."""
    c = T.tons(mat, cx, base - R * .5, forca)
    for volta in (1, 0):
        for i in range(n - volta):
            a = ((i + .5 * volta) / (n - 1) - .5) * 2.3; h = R * (1 - .22 * abs(a)) * (1 if volta else .82)
            d = .9 * math.sin(fase + i * .8); x0 = cx + a * R * .24
            p = [(x0, base - R * .2, 1.5), (x0 + math.sin(a) * h * .45, base - h * .5, 1.4), (x0 + math.sin(a) * h * .75 + d, base - h * .82, 1.2), (x0 + math.sin(a) * h * .85 + d * 1.8, base - h, 1.5)]
            t = galho(T, p, [c[0], c[1]] if volta else [c[1], c[2]], (.3,)); T.pinta({q for q, k in t.items() if k > .86}, c[2] if volta else c[3])
    pe = forma((cx - R * .24, base), (cx - R * .34, base - R * .2), (cx - R * .2, base - R * .3), (cx + R * .2, base - R * .3), (cx + R * .34, base - R * .2), (cx + R * .24, base))
    T.pinta(pe, c[1]); T.pinta({p for p in pe if p[0] > cx + R * .08 or p[1] >= base - 1}, c[0])


def folha(T, x, y, a, comp, larg, c, curva_=.0, onda=.0, bolha=0, nervo=True):
    """Folha de alga a partir do talo: lança ondulada, metade clara e metade escura. a: direção em radianos (0 = direita)."""
    n = max(6, int(comp)); eixo, ang, X, Y = [], a, x, y
    for i in range(n + 1):
        t = i / n; eixo.append((X, Y, ang)); ang = a + curva_ * t + onda * math.sin(t * 5.5); X += math.cos(ang) * comp / n; Y += math.sin(ang) * comp / n
    w = lambda t: larg / 2 * (math.sin(math.pi * min(1, .1 + t * .9) ** .72) ** .75) * (1 + .12 * math.sin(t * 15 + x))
    alto = [(X + math.sin(g) * w(i / n), Y - math.cos(g) * w(i / n)) for i, (X, Y, g) in enumerate(eixo)]
    baixo = [(X - math.sin(g) * w(i / n), Y + math.cos(g) * w(i / n)) for i, (X, Y, g) in enumerate(eixo)]
    meio = [(X, Y) for X, Y, _ in eixo]
    if math.cos(a + curva_ * .4) < 0: alto, baixo = baixo, alto     # a metade clara é sempre a de cima
    T.pinta(cheio(meio + baixo[::-1]), c[0]); T.pinta(cheio(alto + meio[::-1]), c[1])
    if nervo:
        k = int(n * .86); T.pinta(set(risco([(X, Y) for X, Y in meio[1:k]], False)), c[2])
    if bolha:
        T.pinta(elipse(x + math.cos(a) * bolha, y + math.sin(a) * bolha, bolha + .3, bolha), c[1]); T.por(int(x + math.cos(a) * bolha - bolha * .4), int(y + math.sin(a) * bolha - bolha * .5), c[-1])


def talo(T, pts, r, c):
    """Talo comprido por pontos (x, y), com a luz à esquerda. Devolve [(x, y, direção)], de baixo para cima."""
    P = curva(pts, False, 24); r_ = []
    for i, (x, y) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; r_.append((x, y, math.atan2(b[1] - a[1], b[0] - a[0])))
    faixa = {}
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = max(1, int(abs(y1 - y0) + abs(x1 - x0)) * 2)
        for k in range(n):
            x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            for xx in range(math.floor(x - r + .5), max(math.floor(x - r + .5) + 1, math.floor(x + r + .5))): faixa.setdefault(math.floor(y), set()).add(xx)
    for y, xs in faixa.items():
        a, b = min(xs), max(xs)
        for x in range(a, b + 1): T.por(x, y, c(y)[2 if x == a and b - a > 1 else 1 if x < b or a == b else 0])
    return r_


def alga_gigante(T, pts, r=1.6, comp=36, larg=9, passo=15, s=0, forca=1.0, mat=KELP, tons=4, inicio=.06, cheia=.4, abre=1.0, brilho=.35):
    """Alga gigante: talo que sobe por pontos (x, y) e folhas dos dois lados, puxadas para a direita pela corrente.

    cheia: quanto a folhagem cresce e se aperta do pé até a ponta. abre: ângulo das folhas com o talo. brilho: parte
    das folhas da frente que não recebe luz. mat pode ser uma função da altura (y), para a cor mudar ao longo do talo."""
    memo = {}
    def c(y):
        k = int(y) // 20
        if k not in memo: memo[k] = T.tons(mat(k * 20 + 10) if callable(mat) else mat, pts[len(pts) // 2][0], k * 20 + 10, forca)
        return memo[k]
    P = curva(pts, False, 24); D, L = 0, []; prox = passo * .4
    for i in range(1, len(P)):
        D += math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])
        if D >= prox:
            prox += passo * (.55 + .9 * acaso(i, 1, s)) * (1 + cheia * (.5 - i / len(P)))
            L.append((i / len(P), P[i], math.atan2(P[i][1] - P[i - 1][1], P[i][0] - P[i - 1][0])))
    def uma(k, t, q, a, lado):
        f = comp * (.55 + .8 * acaso(k, 2, s)) * (1 + cheia * (t - .5)) * (1 - .3 * max(0, t - .85) / .15); tom = c(q[1]); u, v = acaso(k, 3, s), acaso(k, 4, s)
        if lado > 0: folha(T, q[0], q[1], a + abre * (.5 + .75 * v), f, larg * (.7 + .45 * u), [tom[1], tom[2], tom[3] if u > brilho else tom[1]], abre * (.75 - .8 * v), .3, r * 1.35, tons > 2)
        else: folha(T, q[0], q[1], a - abre * (.75 + .85 * v), f * .88, larg * (.65 + .4 * u), [tom[0], tom[1], tom[2] if u > .5 else tom[0]], abre * (.9 * v - 1.0), .26, r * 1.25, tons > 2)
    for k, (t, q, a) in enumerate(L):
        if t > inicio and k % 2: uma(k, t, q, a, -1)
    talo(T, pts, r, c)
    for k, (t, q, a) in enumerate(L):
        if t > inicio and not k % 2: uma(k, t, q, a, 1)
    ponta = P[-1]; a = math.atan2(P[-1][1] - P[-4][1], P[-1][0] - P[-4][0]); tom = c(ponta[1])
    for d in (-.45, .4, 0): folha(T, ponta[0], ponta[1], a + d, comp * (.7 + .3 * (d == 0)), larg * .8, [tom[1], tom[2], tom[3]], .3, .2, r)


def moita(T, x, y, R, c, s=0, de=-2.5, ate=.9, n=9, larg=15):
    """Tufo de folhas largas do mesmo talo, juntas numa massa só. c: três tons próximos, sombra, corpo e o alto das folhas."""
    L = [(de + (ate - de) * (i + .5 * acaso(i, 1, s)) / n, R * (.72 + .36 * acaso(i, 2, s)), larg * (.8 + .4 * acaso(i, 3, s)), i) for i in range(n)]
    for a, comp, w, i in L: folha(T, x + 2, y + 4, a, comp, w, [c[0]] * 3, .5 - .3 * acaso(i, 4, s), .2, nervo=False)
    for a, comp, w, i in sorted(L, key=lambda q: math.sin(q[0])): folha(T, x, y, a, comp, w, [c[1], c[2 if i % 3 == 0 else 1], c[2]], .5 - .3 * acaso(i, 4, s), .2, nervo=i % 3 == 1)


def raiz(T, x, y, R, mat=KELP, forca=1.0, s=0, n=7):
    """Pé da alga: raízes grossas que se abrem, descem abraçando a pedra e se dividem na ponta."""
    c = T.tons(mat, x, y + R * .5, forca); fundo = T.tons([("#081634", .45)], x, y + R * .5, forca)[0]; L = []
    for i in range(n):
        a = (i / (n - 1) - .5) * 2.5 + .2 * (acaso(i, 1, s) - .5); h = R * (.8 + .35 * acaso(i, 2, s)); torto = R * .12 * (acaso(i, 3, s) - .5)
        g = lambda t, k=0: (x + math.sin(a) * h * (1.15 * t - .3 * t * t) + torto * math.sin(t * 6) + k * h * .16, y + h * (.22 * t + .72 * t * t) * (1.1 - .25 * abs(a)) + 1)
        L.append((abs(a), [(*g(0), 3.2), (*g(.3), 3), (*g(.65), 2.4), (*g(1, -1), 1.5)])); L.append((abs(a) + .01, [(*g(.55), 2.1), (*g(.8), 1.9), (*g(1.08, 1.4), 1.3)]))
    for _, p in sorted(L, key=lambda q: -q[0]):
        T.pinta({(q[0] + 1, q[1] + 2) for q in tubo(p, 8)[0]}, fundo)
        galho(T, p, c[:3], (.3, .82), 8)


def franja(T, pontos, mat=KELP, forca=1.0, fase=0.0):
    """Fitas que pendem da pedra: (x, y, comprimento, largura)."""
    for i, (x, y, h, w) in enumerate(pontos):
        c = T.tons(mat, x, y + h / 2, forca)
        for j in range(h):
            t = j / h; a = x + 2.4 * t * math.sin(fase + i * 1.7 + t * 3); q = max(.5, w / 2 * (1 - t ** 2.5)); X0 = round(a - q); X1 = max(X0 + 1, round(a + q))
            for xx in range(X0, X1): T.por(xx, y + j + i * 5 % 4, c[0 if t < .14 else 2 if xx == X0 and X1 - X0 > 1 and t > .15 else 0 if xx == X1 - 1 and X1 - X0 > 2 else 1])
