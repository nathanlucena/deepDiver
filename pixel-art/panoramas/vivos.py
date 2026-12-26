"""As peças que se mexem: quadros do mesmo tamanho, sem transparência parcial, na cor da água do lugar onde ficam."""
from base import *
from flora import *
from bichos import *

GIRO = [0, 1, 2, 3]
VAIVEM = [0, 1, 2, 1]
BRILHO = [("#3f8fc0", .3), ("#8fd8e8", .45), ("#dcfaf0", .6)]


def quadros(mar, x, y, w, h, desenha, n=4):
    """n quadros de w x h com o canto em (x, y) do panorama. desenha(T, i) faz o quadro i."""
    r = []
    for i in range(n):
        T = Quadro(w, h, mar, x, y); desenha(T, i); r.append(T)
    return r


volta = lambda i, n=4: i * 2 * math.pi / n                    # fase do quadro numa volta inteira


def balanca(mar, x, y, w, h, lista, mat, forca=1.0):
    """Capim que balança: a onda sobe pela folha e o pé fica parado."""
    def f(T, i):
        for k, (dx, alto, larg, inc) in enumerate(lista): capim(T, w / 2 + dx, h, [(0, alto, larg, inc + 2.4 * math.sin(volta(i) + k * .7))], mat, forca, volta(i) + k)
    return quadros(mar, x, y, w, h, f)


def coroa(mar, x, y, w, h, R, mat, forca=1.0, n=9):
    return quadros(mar, x, y, w, h, lambda T, i: anemona(T, w / 2, h, R, mat, forca, volta(i), n))


def pendentes(mar, x, y, w, h, lista, mat, forca=1.0):
    return quadros(mar, x, y, w, h, lambda T, i: franja(T, [(a, 0, b, c) for a, b, c in lista], mat, forca, volta(i)))


def ramo(mar, x, y, w, h, folhas, mat=KELP, forca=1.0):
    """Ramo de alga gigante preso em cima, à esquerda. folhas: (x, y, ângulo, comprimento, largura)."""
    def f(T, i):
        for k, (a, b, g, comp, larg) in enumerate(folhas):
            c = T.tons(mat, a, b, forca); d = .10 * math.sin(volta(i) - k * .6)
            folha(T, a, b, g + d, comp, larg, c[1:4] if k % 2 else [c[0], c[1], c[2]], .4 + 1.6 * d, .28, 2.2)
    return quadros(mar, x, y, w, h, f)


def acende(mar, x, y, w, h, lista, mat=CRISTAL, forca=1.0):
    """Cristais: o desenho fica parado e o brilho sobe um tom."""
    return quadros(mar, x, y, w, h, lambda T, i: cristais(T, w / 2, h, lista, mat, forca * (.86 + .14 * i), i), 3)


def ciscos(mar, x, y, w, h, n, s=0, mat=BRILHO, desce=8):
    """Poeira de luz que desce devagar: cada cisco anda desce px por volta e apaga nas pontas do caminho."""
    def f(T, i):
        for k in range(n):
            a, b = 3 + acaso(k, 1, s) * (w - 6), 3 + acaso(k, 2, s) * (h - 8 - desce); t = (i / 4 + acaso(k, 3, s)) % 1; g = acaso(k, 4, s)
            X, Y = round(a + 1.4 * math.sin(t * 6.28)), round(b + desce * t); forte = math.sin(math.pi * t)
            c = T.tons(mat, X, Y)
            if forte < .25: continue
            if g > .6 and forte > .7: T.pinta({(X - 1, Y), (X + 1, Y), (X, Y - 1), (X, Y + 1)}, c[0]); T.por(X, Y, c[2])
            else: T.por(X, Y, c[1]); T.por(X + 1, Y, c[1 if forte > .7 else 0])
    return quadros(mar, x, y, w, h, f)


def bolhinhas(mar, x, y, w, h, n=5, s=0, mat=BRILHO):
    """Fio de bolhas que sobe: em 4 quadros cada bolha chega ao lugar da seguinte, e a volta fecha."""
    passo = h / n
    def f(T, i):
        for k in range(n):
            Y = h - (k + i / 4) * passo - 3; t = 1 - Y / h; r = .9 + 2 * t; X = w / 2 + 2.2 * math.sin(Y / 7 + s)
            if Y < 3 + r: r *= .6
            c = T.tons(mat, X, Y); m = elipse(X, Y, r, r)
            T.pinta(m, c[0]); T.pinta(elipse(X, Y, r - 1, r - 1) if r > 1.8 else set(), T.tons([("#8fd8e8", .14)], X, Y)[0]); T.por(int(X - r * .4), int(Y - r * .5), c[2])
    return quadros(mar, x, y, w, h, f)


def nada(mar, x, y, w, h, desenho, mat, forca=1.0): return quadros(mar, x, y, w, h, lambda T, i: desenho(T, i, mat, forca))
def bando(mar, x, y, w, h, lugares, mat, forca=1.0, corpo=(13, 5), rabudo=False): return quadros(mar, x, y, w, h, lambda T, i: cardume(T, i, lugares, mat, forca, *corpo, rabudo))


def penas(mar, x, y, w, h, lista, mat, forca=1.0):
    """Penas-do-mar: talo curvo com barbas dos dois lados e a ponta acesa."""
    def f(T, i):
        for k, (dx, alto, inc) in enumerate(lista):
            c = T.tons(mat, w / 2 + dx, h - alto / 2, forca)
            for j in range(alto):
                t = j / alto; a = w / 2 + dx + inc * t * t + 1.7 * t * math.sin(volta(i) + k - t * 2); Y = h - 1 - j; X = round(a)
                T.por(X, Y, c[1]); b = round(5.5 * math.sin(math.pi * min(1, max(0, (t - .28) / .72))) ** .7) if t > .28 else 0
                if j % 3 == 0 and b:
                    for q in range(1, b + 1): T.por(X - q, Y - q // 2, c[3 if q == b and t > .5 else 2]); T.por(X + q, Y - q // 2, c[2 if q == b else 1])
            T.por(X, Y - 1, c[3])
    return quadros(mar, x, y, w, h, f)
