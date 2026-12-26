"""A cidade afundada do panorama 3: palácio de cúpula, torres, aqueduto, colunata e portal. A luz vem de cima, à esquerda."""
from base import *
from pedraria import porta

PEDRA_VELHA = [("#141c5c", .46), ("#34428e", .34), ("#7484c4", .32), ("#b0bce4", .36)]
JANELA = [("#5f8fd8", .34), ("#9fd8ec", .44), ("#e0fbf4", .52)]


def arco(x, base, w, h):
    """Vão em arco: retângulo com meia-volta em cima. x: meio; h: altura total."""
    r = w / 2; return cheio([(x - r, base), (x - r, base - h + r)] + [(x - r * math.cos(a), base - h + r - r * math.sin(a)) for a in (j * math.pi / 12 for j in range(13))] + [(x + r, base - h + r), (x + r, base)])


def parede(T, x0, x1, topo, base, forca=1.0, s=0, quina=.62, mat=PEDRA_VELHA, beiral=True):
    """Corpo de um prédio: face clara à esquerda, face de sombra à direita, beiral em cima e cantos gastos."""
    c = T.tons(mat, (x0 + x1) / 2, (topo + base) / 2, forca); w = x1 - x0; m = set()
    for y in range(int(topo), int(base)):
        for x in range(int(x0), int(x1)):
            if min(x - x0, x1 - 1 - x) < 1 and ruido(x / 3, y / 5, s) > .4: continue
            u = (x - x0) / w; k = 2 if u < quina else 1
            if y - topo > 6 and ruido(x / 10, y / 9, s + 1) > .52: k -= 1
            T.por(x, y, c[k]); m.add((x, y))
    if beiral:
        for x in range(int(x0) - 2, int(x1) + 2):
            k = 3 if x < x0 + w * quina and ruido(x / 7, 1, s) > -.4 else 2 if x < x0 + w * quina else 1
            T.por(x, int(topo), c[k]); T.por(x, int(topo) + 1, c[max(1, k - 1)]); T.por(x, int(topo) + 2, c[0])
    return m


def janelas(T, xs, base, w, h, forca=1.0, acesas=()):
    """Janelas em arco. As de índice em acesas têm a claridade fraca do plâncton; as outras são só escuro."""
    for i, x in enumerate(xs):
        if i in acesas: porta(T, x, base, h - w / 2, w / 2, forca * .8, .66, .3)
        else:
            m = arco(x, base, w, h); c = T.tons([("#10174e", .5), ("#0c1244", .6)], x, base, forca); T.pinta(m, c[0]); T.pinta({p for p in m if (p[0] - 1, p[1]) not in m or (p[0], p[1] - 1) not in m}, c[1])


def cupula(T, cx, base, R, alto, forca=1.0, s=0, gomos=9, mat=PEDRA_VELHA, ponta=True):
    """Cúpula com nervuras e lanterna no alto."""
    c = T.tons(mat, cx, base - alto * .5, forca); n = {}
    for y in range(int(base - alto), int(base)):
        t = (base - y - .5) / alto; r = R * math.sqrt(max(0, 1 - t ** 2.2))
        for x in range(round(cx - r), round(cx + r)):
            u = max(-1, min(1, (x + .5 - cx) / r)); l = -.72 * u + .5 * t; k = 3 if .62 < l < .95 and u > -.86 else 2 if l > .12 else 1 if l > -.42 else 0
            g = (math.asin(u) / math.pi + .5) * gomos % 1
            if g < .2 and t < .93: k = max(0, k - 1)
            n[x, y] = k
    for p, k in limpa(n, 1).items(): T.por(*p, c[k])
    if ponta:
        r = max(2, R * .13); y = base - alto
        for yy, a in ((y - r * 2.2, r), (y - r * .2, r * 1.3)):
            for x in range(round(cx - a), round(cx + a)):
                for j in range(int(r * 2)): T.por(x, round(yy) + j, c[2 if x < cx + a * .2 else 1])
        T.pinta(cheio([(cx - r * 1.2, y - r * 2), (cx, y - r * 5.6), (cx + r * 1.2, y - r * 2)]), c[1]); T.pinta(cheio([(cx - r * 1.2, y - r * 2), (cx, y - r * 5.6), (cx, y - r * 2)]), c[3])


def telhado(T, cx, base, w, h, forca=1.0, mat=PEDRA_VELHA):
    """Telhado em cone, com as pontas levemente viradas."""
    c = T.tons(mat, cx, base - h * .4, forca)
    for j in range(int(h)):
        t = j / h; r = w / 2 * (1 - t) ** 1.18 + (1.5 if j < 2 else 0)
        for x in range(round(cx - r), max(round(cx - r) + 1, round(cx + r))):
            u = (x + .5 - cx) / max(1, r); T.por(x, int(base) - 1 - j, c[0 if j == 0 else 3 if -.8 < u < -.4 and t > .1 else 2 if u < .1 else 1 if u < .7 else 0])


def torre(T, cx, base, w, h, forca=1.0, s=0, tipo="cone", acesa=(), mat=PEDRA_VELHA):
    """Torre redonda: três faixas de luz, cinta no alto, duas ou três janelas e o telhado. tipo: cone, cupula ou quebrada."""
    c = T.tons(mat, cx, base - h * .5, forca); r = w / 2; n = {}
    for y in range(int(base - h), int(base)):
        d = y - (base - h); q = r * (1.16 if d < h * .12 else 1 + .08 * d / h)
        for x in range(round(cx - q), round(cx + q)):
            u = (x + .5 - cx) / q
            if tipo == "quebrada" and d < w * (.5 + .5 * u + .5 * ruido(x / 3, 2, s)): continue
            k = 3 if -.78 < u < -.5 else 2 if u < .05 else 1 if u < .66 else 0
            if d == int(h * .12): k = 0
            elif ruido(x / 8, y / 10, s) > .5: k = max(0, k - 1)
            n[x, y] = k
    for p, k in limpa(n, 1).items(): T.por(*p, c[k])
    j = [base - h * .62, base - h * .22] if h > 40 else [base - h * .35]
    for i, y in enumerate(j): janelas(T, [cx - w * .06], y, max(4, w * .26), max(7, w * .5), forca, (0,) if i in acesa else ())
    if tipo == "cone": telhado(T, cx, base - h, w * 1.36, w * 1.35, forca, mat)
    if tipo == "cupula": cupula(T, cx, base - h, r * 1.12, r * 1.2, forca, s, 5, mat)


def aqueduto(T, piers, topo, base, w, forca=1.0, s=0, fim=0, mat=PEDRA_VELHA):
    """Arcos altos entre pilares (x do meio de cada um). O canal em cima é grosso e gasto; fim: quanto falta no último vão."""
    x0, x1 = piers[0] - w, piers[-1] + w; m = {(x, y) for x in range(int(x0), int(x1)) for y in range(int(topo), int(base))}
    for a, b in zip(piers, piers[1:]): m -= arco((a + b) / 2, base + 1, b - a - w, base - topo - w * .95)
    m = {(x, y) for x, y in m if y > topo + 2.6 * ruido(x / 7, 1, s) + 1.6 * ruido(x / 3, 2, s) and not (fim and x > x1 - fim - (y - topo) * .62 + 7 * ruido(y / 7, 3, s) + 4 * ruido(x / 5, y / 4, s) and y < topo + w * 2.4)}
    memo, n = {}, {}
    for x, y in m:
        pilar = min(piers, key=lambda p: abs(p - x)); u = (x + .5 - pilar) / (w / 2); d = y - topo
        if d < w * .95: k = 2 if (x // 13 + (d > w * .5)) % 4 else 1
        else: k = 2 if u < .15 else 1
        if (x, y - 1) not in m and d < 12: k = 3 if ruido(x / 6, 4, s) > 0 else 2
        elif (x, y + 1) not in m or (x + 1, y) not in m: k = 0 if d > w * .5 else 1
        elif abs(d - w * .95) < 1.2: k = 0
        elif u > .74 and d > w: k = 0
        elif (y + (x // 9) * 4) % 9 == 0 and ruido(x / 8, y / 8, s + 5) > .1: k -= 1
        n[x, y] = max(0, k)
    for (x, y), k in limpa(n, 1).items():
        q = y // 24
        if q not in memo: memo[q] = T.tons(mat, (x0 + x1) / 2, q * 24 + 12, forca)
        T.por(x, y, memo[q][k])
    return m


def portal(T, cx, base, w, h, grosso, forca=1.0, s=0, falta=.0, mat=PEDRA_VELHA):
    """Portal em arco feito de aduelas. falta: ângulo que caiu do lado direito, em parte de meia-volta."""
    r, R = w / 2, w / 2 + grosso; yc = base - h + r; n = {}
    for y in range(int(yc - R) - 2, int(base)):
        for x in range(int(cx - R) - 2, int(cx + R) + 2):
            X, Y = x + .5 - cx, y + .5 - yc
            if Y < 0:
                d = math.hypot(X, Y); a = math.atan2(-Y, X) / math.pi            # 0 à direita, 1 à esquerda
                if not r <= d <= R + .8 * ruido(a * 9, 1, s): continue
                if falta and a < falta + .05 * ruido(d / 4, 2, s): continue
                f = a * 11 % 1; k = 2 if a > .42 else 1
                if d > R - 2.4 and a > .3: k += 1
                if d < r + 2: k = 0 if a < .75 else 1
                if f < .1: k = max(0, k - 1)
            else:
                if not r <= abs(X) <= R: continue
                if X > 0 and falta and Y < 8 + 5 * ruido(x / 4, 3, s): continue
                k = (3 if X < -R + 3 else 2 if X < -r - 3 else 0) if X < 0 else (2 if X < r + grosso * .5 else 1)
                if Y % 15 < 1: k = max(0, k - 1)
            n[x, y] = k
    memo = {}
    for (x, y), k in limpa(n, 1).items():
        q = y // 24
        if q not in memo: memo[q] = T.tons(mat, cx, q * 24 + 12, forca)
        T.por(x, y, memo[q][min(3, k)])
    return set(n)
