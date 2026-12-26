"""Coqueiro da praia, 3 quadros de 120x152: só a copa e o capim do pé se mexem com o vento."""
from comum import *
from motor_a2 import Tela
from plantas import fio

KT, Z = "#1f1d3d", "#14353d"
TRONCO = ["#6e2130", "#8a4a30", "#b87f4c", "#d9a868"]
FOLHA = ["#17504f", "#1f6e5a", "#2f8b62", "#3da86a", "#a6dc6a"]                 # do escuro ao claro
CAPIM = ["#1f6e5a", "#3da86a", "#a6dc6a"]
W, H, CHAO = 120, 152, 2 * (313 - 241)                       # CHAO: a linha de cima da areia, dentro da peça
X0, Y0 = 55, 40                                              # onde as folhas nascem


def tronco(T):
    eixo = curva([(X0, Y0), (50, 62), (47, 88), (49, 116), (54, 138), (57, 152)], False, 40); m = {}
    for y in range(Y0 - 2, CHAO + 4):
        cx = min(eixo, key=lambda p: abs(p[1] - y - .5))[0]; t = (y - Y0) / (CHAO - Y0); r = 4.1 + 1.1 * t + 2.4 * max(0, t - .86) / .14
        anel = (y + 1.5) % 8                                 # cada anel é a cicatriz de uma folha: beira clara em cima e sombra embaixo
        r += .5 if anel < 2 else 0
        for x in range(round(cx - r), round(cx + r)):
            u = (x + .5 - cx) / r; a = (y + 1.5 + 1.6 * u * u) % 8
            k = 2 if u < .1 else 1 if u < .62 else 0
            if a >= 6.6: k = max(0, k - 1)
            elif a < 1.5 and u < .35: k = min(3, k + 1)
            elif u < -.62 and 1.5 <= a < 5: k = 3
            m[x, y] = k
    T.contorno(set(m), KT)
    for p, k in m.items(): T.por(*p, TRONCO[k])


def palma(T, pts, larg, tons, vento, s=0, pende=.9, cima=.42):
    """Folha de coqueiro: um nervo curvo e folíolos pontudos dos dois lados, os de baixo compridos e caídos.

    pts: pontos do nervo, a partir do pé da folha. tons: (sombra, corpo, luz, nervo). vento: -1, 0 ou 1; a ponta anda mais que o pé."""
    n = len(pts) - 1; lado = 1 if pts[-1][0] > 0 else -1
    P = [(X0 + x + 2.6 * vento * (i / n) ** 2, Y0 + y - lado * 3.0 * vento * (i / n) ** 2 * -1) for i, (x, y) in enumerate(pts)]
    c = curva(P, False, 30); comp = [0]
    for a, b in zip(c, c[1:]): comp.append(comp[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tudo, cor = set(), {}; prox, k = 3.0, 0
    while prox < comp[-1]:
        i = next(j for j, d in enumerate(comp) if d >= prox); t = prox / comp[-1]
        a, b = c[max(0, i - 2)], c[min(len(c) - 1, i + 2)]; d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; tx, ty = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        f = math.sin(math.pi * (.16 + .80 * t)) ** .7
        for baixo in (0, 1):
            vx, vy = (tx * .75, ty * .75 + pende) if baixo else (tx * 1.0, ty * 1.0 - .75); q = math.hypot(vx, vy); h = larg * f * (1 if baixo else cima) * (.9 + .2 * acaso(k, baixo, s))
            x, y = c[i]; ponta = (x + vx / q * h, y + vy / q * h); g = 2.5
            m = cheio([(x - tx * g, y - ty * g), (x + tx * g, y + ty * g), ponta]) | cheio([(x - tx * g, y - ty * g), (x + tx * g, y + ty * g), ((x + ponta[0]) / 2 + tx * 1.5, (y + ponta[1]) / 2 + ty * 1.5), ponta, ((x + ponta[0]) / 2 - tx * 1.0, (y + ponta[1]) / 2 - ty * 1.0)])
            for p in m:
                e = math.hypot(p[0] + .5 - x, p[1] + .5 - y) / max(1, h)
                v = 2 if not baixo else (2 if e < .34 else 1) if k % 2 else (1 if e < .62 else 0)
                cor[p] = v
            tudo |= m
        prox += 4.4; k += 1
    T.contorno(tudo, Z)
    for p, v in cor.items(): T.por(*p, tons[v])
    for x, y in risco(c[:int(len(c) * .93)], False): T.por(x, y, tons[3])


F = FOLHA
TRAS, MEIO, FRENTE = (F[0], F[0], F[1], F[1]), (F[1], F[2], F[2], F[3]), (F[1], F[3], F[3], F[4])
# as folhas, de trás para a frente: pontos do nervo, largura dos folíolos e tons. As da esquerda são mais curtas para a
# copa caber inteira na tela, também em 9:20
COPA = [([(0, 0), (-11, -4), (-21, 3), (-27, 15)], 12, TRAS), ([(0, 0), (14, -4), (27, 2), (35, 15)], 12, TRAS),
        ([(0, 0), (-5, -14), (-13, -24), (-25, -27)], 11, TRAS), ([(0, 0), (6, -14), (17, -24), (31, -25)], 11, TRAS),
        ([(0, 0), (-12, -9), (-26, -8), (-39, 9)], 14, MEIO), ([(0, 0), (14, -9), (32, -8), (48, 9)], 14, MEIO),
        ([(0, 0), (-10, -14), (-24, -18), (-39, -9)], 13, FRENTE), ([(0, 0), (12, -15), (28, -20), (46, -11)], 13, MEIO),
        ([(0, 0), (-3, -12), (3, -24), (15, -32)], 9, FRENTE)]
# capim do pé: x, altura, inclinação e raio de cada folha
TUFO = [(23, 7, -6, .9), (38, 7, 6, .9), (25, 12, -5, 1), (36, 11, 5, 1), (28, 17, -3, 1.1), (33, 15, 3.5, 1.1), (30, 20, .8, 1.2)]


def quadro(f):
    vento = f - 1; T = Tela(W, H)
    for pts, larg, tons in COPA[:4]: palma(T, pts, larg, tons, vento * .7, len(pts) + larg)
    tronco(T)
    for x, y in ((X0 - 6, Y0 + 6), (X0 + 5, Y0 + 7), (X0 - 1, Y0 + 9)):          # cocos
        m = elipse(x, y, 3.6, 3.8); T.contorno(m, KT)
        for a, b in m: T.por(a, b, TRONCO[2 if a + b < x + y - 2 else 1 if a + b < x + y + 2.5 else 0])
    for i, (pts, larg, tons) in enumerate(COPA[4:]): palma(T, pts, larg, tons, vento, i + 3)
    T.linhas |= {Z, KT}
    for x, alt, inc, r in TUFO:
        p = [(x, CHAO + 3, r), (x + inc * .2, CHAO - alt * .45, r), (x + inc * .7 + vento * .6, CHAO - alt * .8, r * .85), (x + inc * 1.3 + vento * 1.3, CHAO - alt, .5)]
        fio(T, p, CAPIM, Z, (.3, .645))
    # A areia encosta no tronco e no capim: um montinho baixo, sem contorno embaixo.
    for x in range(18, 74):
        a = CHAO + 1 - round(2.4 * math.exp(-((x - 58) / 7) ** 2) + 1.2 * math.exp(-((x - 30) / 8) ** 2) + .4 * ruido(x / 3, 2, 9)); cobre = [y for y in range(a, H) if (x, y) in T.p]
        for y in range(a, H):
            if (x, y) in T.p or (y < CHAO + 1 and (any((x + d, yy) in T.p for d in (-2, -1, 1, 2) for yy in range(a, H)))): T.por(x, y, AREIA[4 if y < a + 2 else 3 if y < a + 4 else 2])
    return T


def coqueiro(): return [quadro(f) for f in range(3)]
