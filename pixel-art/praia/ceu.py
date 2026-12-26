"""Tudo o que fica acima da água: céu, nuvens, ilha, mar aberto, brilhos do mar e espuma."""
from comum import *

CEU = Mar(2 * HORIZONTE, ["#7cc4e0", "#8ecfe6", "#a0dbeb", "#b4e6f0", "#c8f0f5", "#d6f4f3"],
          [(0, 0), (120, 0), (215, 1), (300, 2), (390, 3), (450, 4), (503, 4.9)])
MAR_ABERTO = Mar(2 * (AGUA - HORIZONTE), ["#2f84c0", "#3590c6", "#3a98cb", "#3f9fd0", "#49a8d5"], [(0, 0), (6, .2), (36, 1.4), (84, 3), (132, 4)])
BRANCO, CLARO, AZUL_CLARO = hx("#e8f4f2"), hx("#a5ecec"), hx("#63bde0")


# ---------------------------------------------------------------- mar aberto
def fileiras():
    """As ondas em fileiras: perto do horizonte são curtas e juntas, e na frente, compridas e espaçadas."""
    r, y, i = [], 5, 0
    while y < 126:
        r.append((round(y), 5 + y * .21, i)); y += 4 + y * .085; i += 1
    return r


def onda(T, x, y, comp, cor, crista=None):
    """Risco de luz deitado: fino nas pontas e com 2 px no meio, quando é comprido."""
    a, b = round(x), round(x + comp)
    for X in range(a, b): T.por(X, y, cor)
    if comp > 11:
        for X in range(a + round(comp * .34), b + round(comp * .12)): T.por(X, y + 1, cor)
    if crista:
        for X in range(a + round(comp * .22), a + round(comp * .22) + max(2, round(comp * .42))): T.por(X, y, crista)


def mancha(x, y, s):
    """Onde o mar brilha: manchas largas e deitadas, com água lisa entre elas."""
    return ruido(x / (46 + y * .5), y / (13 + y * .12), s)


def mar_aberto(T, y0):
    M = Quadro(T.w, MAR_ABERTO.h, MAR_ABERTO); MAR_ABERTO.pinta(M)
    for y, comp, i in fileiras():                            # o lado escuro das ondas fica parado: o que brilha por cima é que anda
        passo = comp * 3.3 + 7
        for q in range(-1, int(T.w / passo) + 2):
            x = q * passo + passo * acaso(i, 3, 1) + comp * (acaso(q, i, 2) - .5)
            if mancha(x + comp / 2, y, 4) > -.1: onda(M, x, y + (2 if comp > 11 else 1), comp * (.8 + .5 * acaso(q, i, 4)), MAR_ABERTO.tons[max(0, int(MAR_ABERTO.nivel(0, y)) - 1)])
    for x in range(T.w): M.por(x, 0, hx("#2873b5")); M.por(x, 1, hx("#2f80c2"))
    for k, (x, y, c) in enumerate(((196, 3, 38), (188, 6, 30), (204, 9, 22), (192, 13, 16))):      # reflexo da ilha
        for X in range(x, x + c): M.por(X, y, hx("#4aa3d2" if k % 2 else "#58b0d8"))
    for j, l in enumerate(M.g): T.g[y0 + j][:] = l


def brilhos():
    """4 quadros: cada brilho desliza 1 px por quadro, vai e volta, e a crista clara acende e apaga em tempos diferentes."""
    r = []
    for f in range(4):
        T = Quadro(2 * L, MAR_ABERTO.h)
        for y, comp, i in fileiras():
            passo = comp * 2.3 + 8
            for q in range(-1, int(T.w / passo) + 2):
                fase = (f + i + 2 * q) % 4; x = q * passo + passo * acaso(i, 1, 9) + (comp * .7 + 7) * (acaso(q, i, 10) - .5)
                if mancha(x, y, 1) < .02: continue
                x += (0, 1, 2, 1)[fase]
                c = comp * (.7 + .5 * acaso(q, i, 12)) + (0, 1, 1, 0)[fase]
                onda(T, x, y, c, AZUL_CLARO, CLARO if mancha(x, y, 1) > .3 and fase != 3 else None)
        r.append(T)
    return r


# ---------------------------------------------------------------- nuvens
def nuvem(w, h, bolas, tons, cortes, chao=0, volta=False, s=0, achata=1.0):
    """Nuvem de base reta feita de bolas (x, y a partir da base, raio). Cada bola é um volume com a luz de cima à esquerda.

    tons: do mais escuro ao mais claro. chao: altura em que a base se desfaz no tom mais escuro. volta: emenda nela mesma."""
    T = Quadro(w, h); n = {}
    for y in range(h):
        for x in range(w):
            melhor = None
            for i, (bx, by, r) in enumerate(bolas):
                dx = x + .5 - bx
                if volta: dx = (dx + w / 2) % w - w / 2
                dy = (y + .5 - (h - by)) * achata; a = math.atan2(dy, dx); R = r * (1 + .06 * math.sin(3 * a + i + s) + .04 * math.sin(5 * a + 2 * i))
                d = math.hypot(dx, dy)
                if d >= R: continue
                z = math.sqrt(R * R - d * d)
                if melhor is None or z + r * .15 > melhor[0]: melhor = (z + r * .15, dx / R, dy / R, z / R)
            if melhor:
                l = -.42 * melhor[1] - .72 * melhor[2] + .5 * melhor[3]; alto = h - y
                if alto < chao: l -= (1 - alto / chao) * 1.1
                n[x, y] = sum(l > c for c in cortes)
    for p, k in junta_manchas(limpa(n, 3), 14).items(): T.por(*p, hx(tons[k]))
    return T


HORIZ = ["#d2eef2", "#dff3f3", "#ebf6f3", "#f8fdf9"]


def banco(x0, x1, alto, s, passo=11):
    """Um banco de nuvens: bolas grandes no miolo e pequenas na beira de cima, mais baixo nas duas pontas."""
    r = []; n = round((x1 - x0) / passo)
    for i in range(n + 1):
        t = i / n; e = math.sin(math.pi * (.06 + .88 * t)) ** .8 * (.8 + .2 * math.sin(t * 9 + s)); h = alto * e
        x = x0 + (x1 - x0) * t + 5 * (acaso(i, 1, s) - .5); g = 6 + 7 * e + 4 * acaso(i, 2, s)
        r.append((x, max(0, h - g), g))
        if e > .45: r.append((x + passo * (.5 + .4 * acaso(i, 3, s)), max(1, h - g * (.9 + .5 * acaso(i, 5, s))), 5 + 4 * acaso(i, 4, s)))
        if e > .6: r.append((x + 3, h * .25, g * 1.05))
    return r


def nuvens_do_horizonte():
    """Faixa de 480 px que emenda nela mesma: três bancos de nuvem com o topo aceso e a base perdida na névoa."""
    return nuvem(480, 44, banco(-34, 112, 40, 3) + banco(196, 330, 42, 7) + banco(318, 420, 34, 12), HORIZ, (-.12, .34, .74), 24, True)


# nome: (largura, altura, bolas, tons). As do alto ficam na área do menu: três tons vizinhos do céu, para não disputar com o texto.
ALTO, BAIXO = ["#8ecfe6", "#9ad7ea", "#a9e0ed"], ["#b4e6f0", "#c2edf3", "#d2f4f6"]
SOLTAS = {"nuvem-1": (56, 14, [(8, 1, 5), (17, 3, 7), (28, 5, 9), (39, 3, 7), (48, 1, 5), (23, 0, 9), (34, 0, 9)], ALTO),
          "nuvem-2": (74, 16, [(7, 1, 5), (17, 3, 8), (30, 6, 10), (43, 5, 8), (55, 3, 7), (66, 1, 5), (24, 0, 10), (40, 0, 11), (54, 0, 8)], ALTO),
          "nuvem-3": (78, 16, [(7, 1, 5), (18, 3, 8), (31, 5, 9), (45, 6, 10), (59, 3, 8), (70, 1, 5), (26, 0, 10), (42, 0, 11), (56, 0, 9)], BAIXO),
          "nuvem-4": (56, 12, [(7, 1, 4), (16, 2, 7), (28, 4, 8), (39, 2, 7), (48, 1, 5), (23, 0, 8), (34, 0, 8)], BAIXO)}


def nuvens_soltas(): return {n: nuvem(w, h, b, t, (.2, .66), 5, s=i, achata=1.1) for i, (n, (w, h, b, t)) in enumerate(SOLTAS.items())}


# ---------------------------------------------------------------- ilha
def ilha():
    """Dois morros na névoa, com a mata no alto, a pedra na beira e uma prainha clara. Sem contorno: está longe."""
    T = Quadro(88, 24); perfil = {}
    for x in range(80):
        a = 17 * math.exp(-((x - 24) / 15) ** 2) + 9.5 * math.exp(-((x - 50) / 13) ** 2) + 5 * math.exp(-((x - 68) / 9) ** 2)
        perfil[x] = round(min(23, a + 1.1 * ruido(x / 3.1, 2, 5) + .5 * ruido(x / 1.6, 7, 5)) * min(1, (x + 1) / 6) * min(1, (80 - x) / 7))
    n = {}
    for x, h in perfil.items():
        for j in range(h):
            inclina = perfil.get(x + 3, 0) - perfil.get(x - 3, 0); l = .16 * inclina + (j / 22 - .35) * .7 + .55 * ruido(x / 5, j / 4, 8)
            n[x, 23 - j] = 0 if l < -.42 else 1 if l < .28 else 2
    for p, k in limpa(n, 2).items(): T.por(*p, hx(("#5fb0cc", "#74c1d3", "#93d3d4")[k]))
    for x in range(80):                                      # beira: pedra escura e prainha na ponta da direita
        if perfil[x] >= 1: T.por(x, 23, hx("#d9ecd9" if 54 <= x < 74 else "#5aa6cd"))
        if perfil[x] >= 3 and 58 <= x < 69: T.por(x, 22, hx("#cfe8da"))
    return T


# ---------------------------------------------------------------- espuma na linha da água
def espuma():
    """4 quadros de 184x10. A crista fica acima da linha da água, e a luz da superfície, embaixo dela."""
    r = []; w = 184; agua = 6                                # a linha da água cai na linha 6 da peça
    for f in range(4):
        T = Quadro(w, 10); vai = (0, 2, 4, 2)[f]; fraca = (0, .35, .6, .85)[f]
        alto = [round(max(0, min(4, 1.1 + 2.3 * ruido((x - vai) / 13, 1, 33) + 1.5 * ruido((x + vai * .5) / 6, 4 + fraca, 33)))) for x in range(w)]
        for _ in range(2):                                   # sem dente de 1 px na crista
            alto = [sorted(alto[max(0, x - 1):x + 2])[len(alto[max(0, x - 1):x + 2]) // 2] for x in range(w)]
        for x, h in enumerate(alto):
            for y in range(agua - 1 - h, agua): T.por(x, y, BRANCO if y < agua - 1 - h + (2 if h > 2 else 1) else CLARO)
            brilho = ruido((x + vai * 1.5) / 9, 5, 23)
            T.por(x, agua, CLARO)
            if brilho > -.35: T.por(x, agua + 1, CLARO if brilho > .1 else hx("#8adbe8"))
            if brilho > .3: T.por(x, agua + 2, hx("#8adbe8"))
        r.append(T)
    return r
