"""O que vive no abismo do panorama 4: água-viva gigante, lírios-do-mar, esponjas de vidro, chaminés e a baleia que dorme."""
from base import *
from flora import galho
from bichos import bola

CIANO = [("#1c4a9c", .40), ("#2f86c4", .40), ("#6fc8e0", .40), ("#c8f8f0", .46)]
VIOLETA = [("#2f2f8c", .44), ("#5a56bc", .44), ("#968ae4", .42), ("#d4ccfa", .46)]
FUMO = [("#2a4a8e", .40), ("#4a6cae", .36), ("#7f9ccc", .32)]


def vidro(T, m, cor, q):
    """Pinta por cima deixando ver o que está atrás: é a transparência dos bichos de gelatina."""
    for x, y in m:
        if 0 <= y < T.h and 0 <= x < T.w and T.g[y][x]: T.g[y][x] = mistura(T.g[y][x], cor, q)


def fio(T, pts, cor, q, pontos=0, luz=None, s=0):
    """Tentáculo fino: linha de 1 px que afina no pontilhado, com pontos de luz de espaço em espaço."""
    L = risco(curva(pts, False, 24), False); n = len(L)
    for i, (x, y) in enumerate(L):
        t = i / n
        if t > .62 and (t - .62) / .38 > bayer(i, i // 4) + .1: continue
        vidro(T, {(x, y)}, cor, q * (1 - .5 * t))
        if pontos and i % pontos == s % pontos and t < .9: vidro(T, {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}, luz, .55)


def agua_viva(T, cx, cy, R, forca=1.0, s=0, bracos=(), fios=()):
    """Água-viva grande, vista um pouco de baixo. (cx, cy): meio da borda do sino. bracos e fios: listas de pontos relativos."""
    c, v = T.tons(CIANO, cx, cy, 1), T.tons(VIOLETA, cx, cy, 1); e = lambda *p: [(cx + x * R, cy + y * R) for x, y in p]
    for i, p in enumerate(fios): fio(T, [(cx + x, cy + y) for x, y in p], c[2], .42 * forca, 23, hx("#a8f0f0"), i * 7)
    for i, p in enumerate(bracos):                          # braços de babado: fita que ondula, mais clara na beira
        n = len(p) - 1; m = {}; P = curva([(cx + x, cy + y) for x, y in p], False, 40)
        for k, (x, y) in enumerate(P):
            t = k / len(P); w = R * (.125 - .075 * t) * (1 if t < .84 else max(.06, (1 - t) / .16) ** .7); a, b = (w * (1 + .52 * ruido(k / 7, l + i * 5, s)) for l in (1, 3)); dobra = x + w * .5 * math.sin(k * .16 + i * 2)
            for xx in range(round(x - a), round(x + b) + 1):
                for yy in (int(y), int(y) + 1): m[xx, yy] = xx < dobra or m.get((xx, yy), False)
        beira = {q for q in m if any((q[0] + a, q[1]) not in m for a in (-1, 1))}
        vidro(T, {q for q in m if m[q]} - beira, (v if i % 2 else c)[1], .58 * forca); vidro(T, {q for q in m if not m[q]} - beira, (v if i % 2 else c)[1], .38 * forca); vidro(T, {q for q in beira if ruido(q[1] / 7, i, s) > -.35}, (v if i % 2 else c)[2], .62 * forca)
    boca = {(x, y) for x, y in elipse(cx, cy + R * .02, R * .94, R * .20)}; vidro(T, boca, T.tons([("#0e2560", .6)], cx, cy)[0], .55 * forca)
    def sino(k):
        r = [(-math.cos(a) * (1 + .03 * math.sin(a * 2)) * k, -max(0, math.sin(a)) ** .86 * .82 * k) for a in (i * math.pi / 26 for i in range(27))]
        babado = [(1 - 2 * i / 48, .06 + .15 * math.sin(math.pi * i / 48) + .028 * abs(math.sin(i * math.pi / 4))) for i in range(1, 48)]
        return cheio(e(*r, *((x * k, y) for x, y in babado)))
    m = sino(1); dentro = sino(.93); fundo = sino(.80)
    vidro(T, m, c[1], .52 * forca); vidro(T, m - dentro, c[2], .55 * forca); vidro(T, dentro - fundo, c[2], .16 * forca)
    for i in range(-4, 5):                                   # canais que descem do alto até a borda
        a = i / 4.4; L = risco(curva(e((a * .10, -.80), (a * .62, -.60), (a * .90, -.24), (a * .97, .12 + .09 * (1 - a * a))), False, 14), False); vidro(T, {q for q in L if q in dentro and ruido(q[1] / 9, i, s) > -.45}, c[2], .26 * forca)
    flor = [(0, -.47, .13, .10), (-.23, -.37, .17, .085), (.23, -.37, .17, .085), (0, -.26, .15, .11)]                          # a flor do meio, em violeta: quatro pétalas que se tocam
    for x, y, rx, ry in flor: vidro(T, elipse(cx + x * R, cy + y * R, rx * R, ry * R), v[1], .62 * forca)
    for x, y, rx, ry in flor: vidro(T, {q for q in elipse(cx + x * R, cy + (y - .012) * R, rx * R * .74, ry * R * .62)}, v[2], .42 * forca)
    claro = sino(.89); brilho = {q for q in claro if (q[0] - round(R * .045), q[1] - round(R * .05)) not in claro and min((cx - R * .06 - q[0]) / (R * .22), (cy - R * .10 - q[1]) / (R * .22)) > bayer(*q)}; vidro(T, brilho, hx("#d8fff8"), .30 * forca)
    for i in range(1, 24):                                   # luzinhas na borda
        x = 1 - 2 * i / 24; X, Y = cx + x * R, cy + (.075 + .15 * math.sin(math.pi * i / 24)) * R
        if i % 2: vidro(T, {(int(X), int(Y)), (int(X) + 1, int(Y)), (int(X), int(Y) + 1), (int(X) + 1, int(Y) + 1)}, hx("#c8fff4"), .55 * forca)


def medusa(T, f, mat, forca=1.0, luz=VIOLETA):
    """Água-viva pequena, 44x64, em 4 tempos: o sino fecha e abre, e os tentáculos atrasam."""
    c, v = T.tons(mat, T.w / 2, 20, forca), T.tons(luz, T.w / 2, 20, forca); a = (0, .5, 1, .5)[f]; cx = T.w / 2; w, h, y = 17 - 4 * a, 15 + 3 * a, 24 - 3 * a
    for i in range(6):
        x = cx - w * .8 + i * w * .32; F = f * math.pi / 2; T.pinta(set(risco(curva([(x, y), (x + 1.8 * math.sin(F + i), y + 12), (x - 2 * math.sin(F + i * .8), y + 23), (x + 2 * math.sin(F + i), y + 30 + i * 3 % 7)], False, 8), False)), c[1 if i % 2 else 0])
    for i in (-1, 0, 1): galho(T, [(cx + i * 5, y, 1.9), (cx + i * 5.6 + 1.4 * math.sin(f * math.pi / 2 + i), y + 9, 1.7), (cx + i * 5 - 1.6 * math.sin(f * math.pi / 2 + i), y + 18 - abs(i) * 3, .9)], [v[1], v[1], v[2]], (.3, .8), 8)
    m = forma((cx - w, y + 1), (cx - w * .94, y - h * .5), (cx - w * .5, y - h * .94), (cx, y - h * 1.06), (cx + w * .5, y - h * .94), (cx + w * .94, y - h * .5), (cx + w, y + 1), (cx + w * .5, y + 3), (cx, y + 1.6), (cx - w * .5, y + 3))
    T.pinta(m, c[1]); T.pinta({p for p in m if (p[0] - cx) / w + (p[1] - y) / h * .5 > .32}, c[0]); T.pinta(elipse(cx - 1, y - h * .42, w * .5, h * .26), v[1]); T.pinta(elipse(cx - 2, y - h * .48, w * .34, h * .14), v[2])
    T.pinta({p for p in m if (p[0], p[1] - 1) not in m or ((p[0] - 1, p[1]) not in m and p[1] < y)}, c[2]); T.pinta({p for p in m if (p[0], p[1] - 1) not in m and p[0] < cx - 1}, c[3])


def lirio(T, x, base, h, R, mat=VIOLETA, forca=1.0, fase=0.0, inc=0.0, n=9):
    """Lírio-do-mar: haste de anéis e uma taça de braços plumados que se abrem para cima."""
    c = T.tons(mat, x, base - h, forca); d = 1.8 * math.sin(fase); g = lambda t: (x + inc * t * t + d * t * t, base - h * t)
    for j in range(h):
        a, y = g(j / h); X = round(a - 1); T.por(X, int(y), c[2 if j % 4 else 1]); T.por(X + 1, int(y), c[1 if j % 4 else 0])
        if j % 13 == 6 and j < h * .8:
            for q in (1, 2, 3): T.por(X - q, int(y) + (q > 1), c[1]); T.por(X + 1 + q, int(y) + (q > 1), c[0])
    a, y = g(1)
    for frente in (0, 1):
        for i in range(n):
            if (i % 2 == 1) == bool(frente): continue
            u = (i / (n - 1) - .5) * 2; o = .5 * math.sin(fase + i * .9)
            P = curva([(a, y), (a + u * R * .52, y - R * .30), (a + u * R * .98 + o, y - R * (.86 - .16 * abs(u))), (a + u * R * 1.02 + 2 * o - u * 2, y - R * (1.30 - .30 * abs(u)))], False, 12)
            k = 2 if frente else 1; k = max(0, k - (u > .55)); L = risco(P, False)
            for j, (X, Y) in enumerate(L):
                if j % 2 == 0 and j > 3:
                    for q in (1, 2, 3)[:3 if j < len(L) * .8 else 1]: T.por(X - q, Y - q // 2, c[max(0, k - 1)]); T.por(X + q, Y - q // 2, c[max(0, k - 1)])
            T.pinta(set(L), c[k]); T.pinta(set(L[-3:]), c[3 if u < .5 else 2])
    T.pinta(elipse(a, y + 1, 3.4, 3), c[1]); T.pinta(elipse(a - .8, y + .4, 1.8, 1.6), c[2])


def cesto(T, cx, base, w, h, mat=CIANO, forca=1.0, inc=0.0, aceso=.5):
    """Esponja de vidro: vaso alto e curvo de malha fina, aceso por dentro."""
    c = T.tons(mat, cx, base - h * .5, forca); perfil = lambda t: w / 2 * (.46 + .62 * math.sin(math.pi * min(1, .12 + t * .62)) ** 1.1)
    for y in range(h):
        t = y / h; r = perfil(t); a = cx + inc * t * t
        for x in range(round(a - r), round(a + r)):
            u = (x + .5 - a) / r; g = math.asin(max(-1, min(1, u))) * w / 2; malha = (g + y * .8) % 6 < 1.2 or (g - y * .8) % 6 < 1.2
            k = 1 if abs(u) > .8 else 2 if malha else 1 if abs(u) < aceso + .2 * math.sin(y / 9) else 0
            if malha and u < -.35 and t > .15: k = 3
            if t < .1: k = min(k, 1)
            T.por(x, base - 1 - y, c[k])
    a, r, y = cx + inc, perfil(1), base - h; T.pinta(elipse(a, y, r + .6, r * .34 + .8), c[2]); T.pinta({p for p in elipse(a, y, r + .6, r * .34 + .8) if p[0] < a}, c[3]); T.pinta(elipse(a, y + .4, r - 1.2, r * .34 - .3), c[1])


def fumaca(T, x, base, h, w, mat=FUMO, forca=1.0, fase=0.0, s=0, vao=15):
    """Coluna de fumaça lenta: um rolo só, que alarga, pende para um lado e se desfaz em pontilhado. fase de 0 a 1 fecha a volta."""
    eixo = lambda t: x + 5 * t * math.sin(t * 4.4 + s) + w * .55 * t * t; R = lambda t: w * (.13 + .36 * t ** .8); rolos, m = [], {}
    for k in range(-1, int(h / vao) + 2):                    # cada volta tem um gomo de um lado e outro, mais abaixo, do outro
        for lado, desce, tam in ((-1, 0, .74), (1, .5, .66), (-.1, .25, .8)):
            y = (k + fase - desce) * vao; t = max(0, y / h)
            if -.1 < y / h < 1.12: rolos.append((eixo(t) + lado * R(t) * .52, base - y, R(t) * tam, t))
    for a, y, r, t in rolos:
        for p in elipse(a, y, r, r * .84): m[p] = t
    for y in range(int(h * 1.02)):                           # o miolo, que liga os gomos
        t = y / h
        for a in range(round(eixo(t) - R(t) * .72), round(eixo(t) + R(t) * .72) + 1): m.setdefault((a, int(base) - 1 - y), t)
    esq, dir = {}, {}
    for a, b in m: esq[b] = min(esq.get(b, 9999), a); dir[b] = max(dir.get(b, -9999), a)
    n = {p: 0 if (p[0] - esq[p[1]]) / max(1, dir[p[1]] - esq[p[1]]) > .62 else 1 for p in m}
    for a, y, r, t in sorted(rolos, key=lambda q: -q[3]):    # luz só no alto dos gomos da esquerda; sombra curta embaixo de cada um
        for p in elipse(a, y, r, r * .84):
            u, v = (p[0] + .5 - a) / r, (p[1] + .5 - y) / (r * .84); q = -.55 * u - .8 * v
            if q > .55 and n[p]: n[p] = 2
            elif q < -.72: n[p] = 0
    memo = {}
    for p, k in limpa(n, 2).items():
        if max(0, (m[p] - .34) / .66) >= bayer(*p) + .04: continue
        q = p[1] // 12; memo.setdefault(q, T.tons(mat, x, max(0, q * 12 + 6), forca)); T.por(*p, memo[q][k])


def chamine(T, cx, base, w, h, s=0, material=None, forca=1.0):
    """Chaminé de pedra: torre torta, mais larga no pé, com gomos e a boca clara."""
    mat = material or ROCHA; e = []
    for l in (-1, 1):
        L = [(cx + l * w * (.30 + .42 * (1 - t) ** 1.7 + .07 * math.sin(t * 11 + s + l)) + 2.4 * math.sin(t * 3 + s), base - h * t) for t in (i / 9 for i in range(10))]; e += L if l < 0 else L[::-1]
    m = irregular(e, 1.4, 6, s); paredao(T, m, 11, 16, s, mat, forca, volume=w * .42)
    x, y = cx + 2.4 * math.sin(3 + s), base - h; c = T.tons(CIANO, x, y, forca); T.pinta(elipse(x, y, w * .30, 2.6), T.tons(mat, x, y, forca)[3]); T.pinta(elipse(x, y, w * .20, 1.6), c[1])
    return m


def vermes(T, x, base, lista, forca=1.0, abre=1.0):
    """Vermes-tubo: tubos claros com uma pluma azul-violeta. lista: (deslocamento, altura, inclinação). abre: de 0 a 1."""
    for dx, h, inc in lista:
        c, v = T.tons([("#24408c", .4), ("#6f8fcc", .36), ("#b4d0e8", .36)], x + dx, base - h / 2, forca), T.tons(VIOLETA, x + dx, base - h, forca)
        for j in range(h):
            a = round(x + dx + inc * (j / h) ** 2)
            for q in range(3): T.por(a - 1 + q, base - 1 - j, c[(2, 1, 0)[q] if j % 6 else (1, 0, 0)[q]])
        a, y = x + dx + inc, base - h; r = 2 + 2.4 * abre; T.pinta(forma((a - 1.4, y + 1), (a - r, y - 2 - 2 * abre), (a - r * .6, y - 4 - 4 * abre), (a, y - 5 - 5 * abre), (a + r * .6, y - 4 - 4 * abre), (a + r, y - 2 - 2 * abre), (a + 1.4, y + 1)), v[1])
        T.pinta({(round(a - r * .5), round(y - 3 - q)) for q in range(int(1 + 3 * abre))} | {(round(a), round(y - 4 - q)) for q in range(int(1 + 3 * abre))}, v[2])


def baleia(T, x, y, L, material, forca=1.0):
    """Baleia-jubarte dormindo, de lado, com a cabeça à esquerda. (x, y): ponta da boca. L: comprimento."""
    k = L / 240; e = lambda *p: [(x + a * k, y + b * k) for a, b in p]; c = T.tons(material, x + L / 2, y, forca)
    T.pinta(forma(*e((84, 22), (104, 28), (112, 46), (108, 66), (98, 78), (92, 74), (92, 56), (82, 38), (72, 28))), c[0])               # nadadeira do outro lado
    corpo = forma(*e((0, 3), (4, -6), (16, -13), (36, -18), (60, -23), (92, -28), (124, -28), (146, -30), (154, -36), (161, -27), (184, -17), (208, -7), (224, -3), (226, 3), (206, 6), (180, 12), (150, 23), (116, 32), (82, 36), (48, 34), (22, 26), (6, 14)))
    n, topo = {}, {}
    for a, b in corpo: topo[a] = min(topo.get(a, 999), b)
    for p in corpo:
        X, Y = (p[0] + .5 - x) / k, (p[1] + .5 - y) / k; d = (p[1] - topo[p[0]]) / k; n[p] = 3 if d < 3.6 * min(1, (228 - X) / 120) and X > 3 else 2 if d < 11 * min(1, (236 - X) / 130) else 1 if Y < 8 + .04 * X else 0
    for p, t in limpa(n, 2).items(): T.por(*p, c[t])
    cauda = forma(*e((214, -4), (228, -8), (240, -20), (254, -28), (262, -26), (254, -14), (244, -4), (250, 6), (262, 16), (260, 20), (246, 14), (232, 6), (216, 4))); T.pinta(cauda, c[1]); T.pinta({p for p in cauda if any(q not in cauda and q not in corpo for q in ((p[0], p[1] - 1), (p[0] - 1, p[1])))}, c[2])
    dentro = lambda pts, passo=14: {p for p in risco(curva(e(*pts), False, passo), False) if p in corpo}
    for i in range(6): T.pinta(dentro(((10 + i * 4, 13 + i * 3.4), (40, 17 + i * 3.4), (76, 18 + i * 3.2), (112 - i * 5, 14 + i * 3))), c[1])           # pregas da garganta
    T.pinta(dentro(((1, 5), (18, 2), (38, 2), (50, 7), (56, 13))), c[0]); T.pinta(dentro(((1, 4), (18, 1), (38, 1), (50, 6))), c[2])                     # boca
    olho = risco(curva(e((56, 2), (60.5, 4.6), (65.5, 2.4)), False, 8), False); T.pinta(set(olho), c[0]); T.pinta({(a, b - 1) for a, b in olho}, c[2])   # olho fechado
    m = forma(*e((74, 16), (90, 20), (104, 36), (118, 58), (124, 78), (118, 84), (108, 70), (92, 50), (76, 34), (68, 24))); T.pinta(m, c[1]); T.pinta({p for p in m if (p[0] - 1, p[1]) not in m or (p[0], p[1] - 1) not in m}, c[2]); T.pinta({p for p in m if (p[0] + 1, p[1]) not in m}, c[0])
    return corpo | cauda | m
