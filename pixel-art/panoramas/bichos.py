"""O esqueleto de baleia e os bichos de fundo. Todos os que nadam olham para a direita."""
from base import *
from flora import galho

OSSO = [("#0d1f52", .34), ("#4a7cb0", .26), ("#8fc0d4", .30), ("#d2efe6", .36)]


def costela(T, p, r, c, passo=12):
    """Osso curvo por pontos: fio de luz à esquerda, corpo e sombra à direita."""
    m, v, t, _ = tubo([(x, y, r * k) for (x, y), k in zip(p, (.8, 1.1, 1, .8, .5))][:len(p)], passo)
    for q in m: T.por(*q, c[2] if v[q] > .72 else c[1] if v[q] > .18 else c[0])


def esqueleto(T, x0, chao, L, forca=1.0):
    """Esqueleto de baleia pousado na areia, de lado, com a cabeça à esquerda. L: comprimento."""
    k = L / 250; e = lambda x, y: (x0 + x * k, chao + y * k)
    def espinha(u): return e(84 + u * 166, -40 - 15 * math.sin(min(1, u * 1.35) * math.pi * .78) + 34 * max(0, u - .42) ** 1.45)
    c = T.tons(OSSO, x0 + L * .45, chao - 24, forca); longe = T.tons(OSSO, x0 + L * .45, chao - 24, forca * .55)
    alto = lambda u: 47 * math.sin(math.pi * (.24 + .66 * u)) ** .85
    for lado in (1, 0):                                      # costelas de trás e depois as da frente
        for i in range(11):
            u = .035 + i * .056; x, y = espinha(u); h = alto(i / 10) * k * (.88 if lado else 1); a = 9 * k * math.sin(math.pi * (.35 + i * .05)); x += lado * 6 * k
            p = [(x, y + 2), (x + a * .9, y + h * .22), (x + a * 1.35, y + h * .5), (x + a * .9, y + h * .78), (x - a * .15, y + h)]
            costela(T, p, (1.3 if lado else 1.75) * k, [longe[0], longe[1], longe[1]] if lado else [c[0], c[1], c[2] if i < 8 else c[1]])
    for i in range(24):                                      # vértebras: corpo redondo e a espinha para cima, menores para a cauda
        u = i / 23; x, y = espinha(u); r = (4.6 - 3 * u ** 1.2) * k
        T.pinta(cheio([(x - r * .3, y - r * .4), (x + r * .2, y - r * 2.6), (x + r * .9, y - r * 2.5), (x + r * .8, y - r * .4)]), c[1])
        T.pinta(elipse(x, y, r * .86, r), c[1]); T.pinta({q for q in elipse(x, y, r * .86, r) if q[1] < y - r * .25 and q[0] < x + r * .3}, c[2]); T.pinta({q for q in elipse(x, y, r * .86, r) if q[1] > y + r * .45}, c[0])
    # Cabeça: mandíbula em arco, focinho comprido e o crânio arredondado atrás.
    mand = [e(4, -3), e(26, -1), e(50, -5), e(70, -15), e(84, -27)]
    m, v, _, _ = tubo([(*p, r * k) for p, r in zip(mand, (1.4, 2.2, 2.8, 3.2, 2.6))]); T.pinta(m, c[1])
    T.pinta({q for q in m if v[q] > .62}, c[2]); T.pinta({q for q in m if v[q] < .1}, c[0])
    m = forma(e(0, -9), e(14, -17), e(34, -28), e(54, -37), e(70, -43), e(84, -45), e(93, -39), e(93, -30), e(86, -25), e(74, -27), e(62, -29), e(46, -24), e(26, -14), e(10, -7))
    n = {}
    for x, y in m:
        X, Y = (x + .5 - x0) / k, (y + .5 - chao) / k; meio = -8 - 28 * min(1, X / 66) ** .85
        v = ruido(X / 5, Y / 4, 2); n[x, y] = 3 if Y < meio - 5 + .02 * X + v and X + .5 * (Y + 40) < 74 + 5 * v else 2 if Y < meio + 1 + v or (X > 74 and Y < -36) else 1 if Y < meio + 6 or X > 80 else 0
    for q, j in limpa(n, 2).items(): T.por(*q, c[j])
    T.pinta(set(risco([e(14, -11), e(34, -21), e(52, -29), e(64, -33)])), c[1])
    T.pinta(forma(e(71, -33), e(76, -36), e(81, -33), e(78, -29), e(73, -29)), c[0])      # órbita rasa


# ---------------------------------------------------------------- os que nadam, em quadros
def bola(T, m, cx, cy, rx, ry, c, cortes=(-.35, .25, .72), so=None):
    """Volume oval simples, com a luz de cima, à esquerda."""
    n = {}
    for x, y in m:
        u, v = (x + .5 - cx) / rx, (y + .5 - cy) / ry; l = -.42 * u - .85 * v + .35 * math.sqrt(max(0, 1 - u * u - v * v))
        n[x, y] = sum(l > k for k in cortes)
    for p, k in limpa(n, 1).items():
        if so is None or p in so: T.por(*p, c[min(k, len(c) - 1)])


def tartaruga(T, f, mat, forca=1.0):
    """Tartaruga vista de lado, 72x50, em 4 tempos: as nadadeiras descem e sobem."""
    c = T.tons(mat, 36, 22, forca); b = (-.6, .15, 1, .5)[f]; y = 22 + (0, 0, -1, -1)[f]
    longe = lambda *p: T.pinta(forma(*p), c[0])
    longe((48, y - 1), (54, y - 6 - 5 * -b), (56, y - 12 * -b - 4), (50, y - 9 * -b - 2), (43, y - 1))                 # nadadeira do outro lado
    T.pinta(forma((18, y + 4), (8, y + 5 + 3 * b), (3, y + 9 + 3 * b), (9, y + 10 + 2 * b), (19, y + 8)), c[1])        # nadadeira de trás
    pescoco = forma((48, y - 2), (56, y - 5), (63, y - 6), (68, y - 3), (68, y + 1), (62, y + 3), (54, y + 5), (47, y + 6)); bola(T, pescoco, 60, y - 1, 9, 6, c[:3], (-.2, .5))
    T.por(65, y - 2, c[0]); T.por(65, y - 3, c[0])
    casco = forma((13, y + 5), (17, y - 3), (26, y - 10), (37, y - 11), (46, y - 6), (51, y + 2), (50, y + 6), (38, y + 9), (22, y + 9)); bola(T, casco, 32, y, 20, 11, c)
    for p in ([(20, y - 5), (24, y + 1), (22, y + 7)], [(30, y - 10), (33, y - 1), (31, y + 8)], [(41, y - 9), (42, y), (40, y + 8)], [(24, y + 1), (33, y - 1), (42, y), (50, y + 2)]):
        T.pinta({q for q in risco(p) if q in casco}, c[0])
    T.pinta({(x, yy) for x, yy in casco if (x, yy + 1) not in casco or (x, yy + 2) not in casco}, c[1])
    m = forma((40, y + 4), (47, y + 4), (47, y + 9 + 4 * b), (41, y + 14 + 8 * b), (32, y + 16 + 10 * b), (29, y + 14 + 9 * b), (35, y + 9 + 5 * b)); T.pinta(m, c[1])
    T.pinta({q for q in m if (q[0] - 1, q[1]) not in m or (q[0], q[1] - 1) not in m}, c[2])


def arraia(T, f, mat, forca=1.0):
    """Arraia-manta, 84x44, em 4 tempos: as asas sobem e descem devagar."""
    c = T.tons(mat, 42, 22, forca); a = (-.9, .2, 1, .3)[f]; y = 22 + (1, 0, -1, 0)[f]
    T.pinta(forma((52, y - 1), (44, y - 5 + 7 * a), (34, y - 9 + 13 * a), (28, y - 9 + 14 * a), (36, y - 3 + 4 * a), (38, y)), c[0])      # asa de trás
    T.pinta(set(risco([(30, y), (18, y + 1), (4, y + 3 - a)])) | set(risco([(30, y + 1), (18, y + 2), (10, y + 3)])), c[1])
    corpo = forma((26, y), (36, y - 4), (50, y - 5), (62, y - 3), (68, y), (62, y + 4), (48, y + 5), (34, y + 3)); bola(T, corpo, 48, y, 21, 6, c, (-.3, .3, .8))
    asa = forma((57, y - 1), (50, y + 3 + 6 * a), (38, y + 6 + 14 * a), (24, y + 6 + 17 * a), (20, y + 7 + 16 * a), (30, y + 3 + 8 * a), (35, y - 1)); T.pinta(asa, c[1])
    T.pinta({q for q in asa if (q[0], q[1] - 1) not in asa or (q[0] + 1, q[1]) not in asa}, c[2])
    for d in (0, 3): T.pinta(set(risco([(66, y - 1 + d), (71, y - 2 + d * 1.6), (75, y + d * 1.2)])) | set(risco([(66, y + d), (71, y - 1 + d * 1.6)])), c[2 if d == 0 else 1])


def cavalo_marinho(T, f, mat, forca=1.0):
    """Cavalo-marinho, 32x50, em 4 tempos: a barbatana das costas treme e ele sobe e desce um pouco."""
    c = T.tons(mat, 16, 24, forca); y = (0, 0, 1, 1)[f]; q = f % 2
    T.pinta(forma((9, 19 + y), (4 - q, 19 + y), (2, 24 + y), (4 - q, 29 + y), (9, 29 + y)), c[0])
    for k in range(3): T.pinta(set(risco([(9, 21 + y + 3 * k), (3 + q, 20.5 + y + 3.4 * k)], False)), c[1])
    corpo = [(18, 10 + y, 3.6), (14.5, 14 + y, 3.4), (12.5, 19 + y, 4.6), (13.5, 25.5 + y, 5.2), (16.5, 32 + y, 3.7), (16, 38 + y, 2.4), (12, 42.5 + y, 1.8), (8.4, 40 + y, 1.5), (9.6, 37 + y, 1.2)]
    m, v, t, _ = tubo(corpo, 10)
    for p, k in limpa({p: 0 if v[p] < .02 else 1 if v[p] < .5 else 2 if v[p] < .9 else 3 for p in m}, 1).items(): T.por(*p, c[k])
    for i in range(6): T.pinta({p for p in m if abs(p[1] - (18 + y + 3.6 * i) - (p[0] - 13) * .15) < .6 and t[p] > .2}, c[1 if i < 4 else 0])
    m = forma((13, 9 + y), (14, 5 + y), (17, 3.4 + y), (21, 4.4 + y), (23, 7.4 + y), (29, 9.4 + y), (30, 11 + y), (28.6, 12.4 + y), (22, 12.2 + y), (18, 13.4 + y), (14, 12.6 + y))
    for x, yy in m: T.por(x, yy, c[2 if yy < 9.5 + y and x < 23 or yy < 10.4 + y else 1])
    for a, b in ((14, 2.6), (17, 1.2), (20, 2.4)): T.pinta(cheio([(a - 1.4, 5.5 + y), (a, b + y), (a + 1.6, 5.5 + y)]), c[3])
    T.pinta({(19, 7 + y), (20, 7 + y), (19, 8 + y), (20, 8 + y)}, c[0])


def peixe_lua(T, f, mat, forca=1.0):
    """Peixe-lua, 58x64, em 4 tempos: as duas barbatanas compridas batem juntas para um lado e para o outro."""
    c = T.tons(mat, 29, 32, forca); b = (-1, 0, 1, 0)[f]; y = 32 + (0, 0, 1, 1)[f]
    for l in (-1, 1):                                        # barbatana de cima e a de baixo
        m = forma((16, y + l * 9), (15 - 2 * b, y + l * 19), (10 - 5 * b, y + l * 29), (14 - 5 * b, y + l * 30), (22 - 2 * b, y + l * 21), (27, y + l * 12)); T.pinta(m, c[1 if l < 0 else 0])
        T.pinta({p for p in m if (p[0] - 1, p[1]) not in m}, c[2 if l < 0 else 1])
    m = forma((15, y - 12), (9 + b, y - 8), (7 + b, y), (9 + b, y + 8), (15, y + 12)); T.pinta(m, c[0]); T.pinta({p for p in m if (p[1] - y) % 5 < 1}, c[1])
    corpo = forma((12, y - 10), (22, y - 15), (34, y - 14), (44, y - 9), (51, y - 2), (51, y + 2), (45, y + 9), (34, y + 14), (22, y + 15), (12, y + 10), (10, y)); bola(T, corpo, 30, y, 22, 16, c, (-.3, .28, .8))
    T.pinta(forma((35, y + 1), (30, y - 1), (25, y + 1), (24, y + 5), (30, y + 5)), c[1]); T.pinta(set(risco(curva([(35, y + 1), (30, y - 1), (25, y + 1), (24, y + 4)], False, 8), False)), c[2])
    T.pinta({(44, y - 4), (45, y - 4), (44, y - 3), (45, y - 3)}, c[0]); T.pinta({(44, y - 5), (45, y - 5)}, c[3]); T.pinta({(50, y + 1), (49, y + 2)}, c[0])


def peixinho(T, x, y, cauda, c, w=13, h=5, rabudo=False):
    """Peixe pequeno de cardume, com o meio do corpo em (x, y). cauda: -1, 0 ou 1. rabudo: cauda clara e aberta, para água escura."""
    if rabudo:
        X, Y, a = round(x - w * .30), round(y), max(2, round(h * .5)); T.pinta(cheio([(X + 4, Y - a + .4), (X + w * .5, Y - h * .5), (X + w * .72, Y - .4), (X + w * .72, Y + .8), (X + w * .5, Y + h * .5), (X + 4, Y + a), (X, Y + .9), (X, Y)]), c[1])
        for q in range(1, a + 2): T.pinta({(X - q, Y - q + 1 + (cauda > 0)), (X - q, Y + q - (cauda < 0))}, c[1])
        T.pinta({(X, Y), (X - 1, Y), (X + 1, Y)}, c[1]); T.pinta({(q, Y - a + 1) for q in range(X + 4, round(X + w * .6))} | {(q, Y - a + 2) for q in range(X + 3, round(X + w * .56)) if a > 2}, c[2]); T.pinta({(round(X + w * .56), Y)}, c[0]); return
    m = forma((x - w * .34, y), (x - w * .1, y - h * .5), (x + w * .24, y - h * .46), (x + w * .5, y + .3), (x + w * .22, y + h * .46), (x - w * .1, y + h * .5))
    rabo = cheio([(x - w * .28, y - .6), (x - w * .55 + abs(cauda) * 1.2, y - h * .5 + cauda), (x - w * .42, y + cauda * .6), (x - w * .55 + abs(cauda) * 1.2, y + h * .55 + cauda), (x - w * .28, y + 1)])
    T.pinta(rabo, c[0]); T.pinta(m, c[1]); T.pinta({p for p in m if p[1] < y - h * .12}, c[2]); T.pinta({p for p in m if p[1] >= y + h * .3}, c[0])


def cardume(T, f, lugares, mat, forca=1.0, w=13, h=5, rabudo=False):
    """lugares: (x, y, atraso da cauda, tamanho). Os de tamanho menor são de um plano mais longe."""
    for x, y, atraso, tam in sorted(lugares, key=lambda q: q[3]):
        c = T.tons(mat, T.w / 2, T.h / 2, forca * (1 if tam >= 1 else .6)); k = (f + atraso) % 4
        peixinho(T, x, y - (k in (1, 2)), (-1, 0, 1, 0)[k], c, w * tam, h * tam, rabudo)
