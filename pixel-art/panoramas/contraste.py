"""Mede se os personagens saltam à frente do fundo novo, com o fundo de hoje como referência. Usado pelo conferir.py.

É o método do fundo/contraste.py, a 32 px por unidade e com os personagens de Assets/Sprites/Personagens. Cada desenho
passa pelo andar inteiro, de 8 em 8 px, e ficam a pior posição e a do meio:
- miolo: diferença de cor média (Delta E 76) entre o desenho, sem o contorno, e o fundo atrás dele;
- borda: parte da silhueta que se separa do fundo vizinho (Delta E de 20 ou mais no contorno ou na cor logo dentro dele).
"""
import json
from previa import *
LIN = [(v / 255 / 12.92) if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4 for v in range(256)]
CONTORNO, X0, X1 = hx("#1b1a33"), 76, 404
MEMO, PAR = {}, {}


def lab(c):
    c = c[:3]
    if c not in MEMO:
        r, g, b = (LIN[v] for v in c); f = lambda t: t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116
        x, y, z = f((.4124 * r + .3576 * g + .1805 * b) / .9505), f(.2126 * r + .7152 * g + .0722 * b), f((.0193 * r + .1192 * g + .9505 * b) / 1.089)
        MEMO[c] = (116 * y - 16, 500 * (x - y), 200 * (y - z))
    return MEMO[c]


def de(a, b):
    k = (a, b); v = PAR.get(k)
    if v is None: v = PAR[k] = sum((p - q) ** 2 for p, q in zip(lab(a), lab(b))) ** .5
    return v


def novo(k):
    h = len(FATIA[k]); T = tela(LARG, h); guarda = DADOS["montagem"]["cardumes"]; DADOS["montagem"]["cardumes"] = []
    andar(T, k, 0, h); DADOS["montagem"]["cardumes"] = guarda; return T


def atual():
    """Os 4 andares de hoje, com enfeites e raios, ampliados em 2 vezes."""
    F = f"{ARTE}/fundo/pecas"; info = json.load(open(f"{F}/fundo.json", encoding="utf-8")); topo, r = (0, 88, 152, 216), []
    T = tela(240, 280)
    for k, n in enumerate(("recife", "ruinas", "caverna", "abismo")): por(T, abrir(f"{F}/fundo-{n}.png"), 0, topo[k])
    for n, k, x, y, atraso, vira in info["montagem"]["enfeites"]:
        w, h = info[n]["quadro"]; q = recorte(abrir(f"{F}/{n}.png"), info[n]["quadros"][atraso % 4] * w, 0, w, h); por(T, espelho(q) if vira else q, x, topo[k - 1] + (y if n == "planta-caverna" else y - h))
    for n, x in info["montagem"]["raios"]: por(T, [[c and c[:3] + (round(c[3] * .6),) for c in l] for l in abrir(f"{F}/{n}.png")], x, -120)
    return [amplia(T[a:b], 2) for a, b in ((0, 88), (88, 152), (152, 216), (216, 280))]


QUEM = {"mergulhador": ("nadando", 0), "peixe-passivo": ("nadando", 0), "peixe-agressivo": ("nadando", 0), "peixe-espada": ("nadando", 0),
        "alga-que-puxa": ("repouso", 0), "baiacu": ("pequeno", 0), "enguia": ("nadando", 0), "tubarao": ("nadando", 0)}


def preparo(q):
    d = {(x, y): c for y, l in enumerate(q) for x, c in enumerate(l) if c}; miolo = [(x, y, c) for (x, y), c in d.items() if c != CONTORNO and (x + y) % 4 == 0]; borda = []
    for (x, y), c in d.items():
        if (x + 2 * y) % 3: continue
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in d: borda.append((x + a, y + b, c, d.get((x - a, y - b), c)))
    xs, ys = [p[0] for p in d], [p[1] for p in d]; return miolo, borda, min(xs), max(xs), min(ys), max(ys)


def medir(T, p):
    miolo, borda, a, b, c, d = p; r, h = [], len(T); livre = h - 16
    for X in range(X0 - a, X1 - b, 8):
        for Y in range(-c, livre - d, 8):
            m = sum(de(q, T[Y + y][X + x]) for x, y, q in miolo) / len(miolo); n = 0
            for x, y, q, i in borda:
                f = T[max(0, min(h - 1, Y + y))][X + x]; n += de(q, f) >= 20 or de(i, f) >= 20
            r.append((m, n / len(borda)))
    meio = lambda i: sorted(v[i] for v in r)[len(r) // 2]
    return min(v[0] for v in r), meio(0), min(v[1] for v in r), meio(1)


def comparar():
    """Imprime a tabela e devolve os casos em que o fundo novo ficou pior que o de hoje de modo que se note."""
    P = {n: preparo(bicho(n, *a)[0]) for n, a in QUEM.items()}; HOJE = atual(); base = {(k, n): medir(HOJE[k], p) for k in range(4) for n, p in P.items()}; piores = []
    luz = lambda T: (lambda s: f"{s[len(s) // 50]:.0f} a {s[-len(s) // 50]:.0f}")(sorted(lab(T[y][x])[0] for y in range(0, len(T) - 16, 2) for x in range(X0, X1, 2)))
    for k in sorted(FATIA):
        T, j = novo(k), min(k, 4) - 1; print(f"andar {k}: luz L* do fundo, de 2% a 98%: hoje {luz(HOJE[j])}, novo {luz(T)}")
        for n, p in P.items():
            a, b = base[j, n], medir(T, p); mau = b[2] < min(.80, a[2] - .05) or b[0] < min(22, a[0] - 4)
            if mau: piores.append((k, n))
            print(f"  {n:16} miolo {a[0]:3.0f} -> {b[0]:3.0f} (meio {a[1]:.0f} -> {b[1]:.0f})   borda {a[2]:4.0%} -> {b[2]:4.0%} (meio {a[3]:.0%} -> {b[3]:.0%})" + ("   PIOR" if mau else ""))
    return piores


if __name__ == "__main__": print(comparar())
