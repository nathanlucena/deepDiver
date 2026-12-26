"""Rocha do cenário: pedras encaixadas, com volume, que repetem sem marca. Usada pela parede, pela base e pelo piso.

Cada pedra nasce de uma semente (x, y, peso, tom). O pixel é da semente mais perto; onde duas empatam fica a junta.
"""
import math, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "peixes", "comum"))
from motor_a2 import *

KT = "#1f1d3d"                                               # contorno de tile, do guia: só na borda da água
JUNTA = "#292848"                                            # junta entre as pedras, mais clara que o contorno para não picotar
ROCHA = ["#34345c", "#4b4f7d", "#5d6590", "#6f7aa3"]         # escura, sombra, meio e luz
CORTES_ROCHA = (.14, .52, .86)


def ondula(x, y, W, H, forca):
    """Entorta as juntas sem perder a repetição: só ondas que cabem inteiras em W e H."""
    a, b = 2 * math.pi * x / W, 2 * math.pi * y / H
    return (x + forca * (math.sin(2 * b + .7) * .6 + math.sin(3 * b + a) * .4), y + forca * (math.sin(a * 2 + 1.1) * .5 + math.sin(a + 2 * b) * .5))


def pedras(sementes, area, W, H, achata=1.5, junta=1.15, forca=.9, dentro=None):
    """Separa a área (x0, y0, x1, y1) em pedras. Devolve {semente: pixels}. sementes: já com as cópias da repetição."""
    r = {}; x0, y0, x1, y1 = area
    for y in range(y0, y1):
        for x in range(x0, x1):
            if dentro and not dentro(x, y): continue
            u, v = ondula(x + .5, y + .5, W, H, forca)
            d = sorted((math.hypot(u - s[0], (v - s[1]) * achata) - s[2], i) for i, s in enumerate(sementes))[:2]
            if d[1][0] - d[0][0] >= junta: r.setdefault(sementes[d[0][1]], set()).add((x, y))
    return r


def copias(sementes, W, H, xs=(-1, 0, 1), ys=(-1, 0, 1)):
    return [(x + i * W, y + j * H, *resto) for x, y, *resto in sementes for i in xs for j in ys]


def pinta_pedras(T, grupos, rampa=ROCHA, R=5, cortes=CORTES_ROCHA, extra=None, rampas=None):
    """Sombreia cada pedra como um volume. O quarto valor da semente clareia ou escurece a pedra toda."""
    for s in sorted(grupos):
        m = grupos[s]
        if len(m) < 5: continue
        soma = (lambda x, y, t=s[3]: t + (extra(x, y) if extra else 0))
        T.parte(m, rampas(s) if rampas else rampa, R, soma=soma, contorno=False, cortes=cortes)


class TelaLivre(Tela):
    """Tela sem corte nas bordas, para desenhar as repetições em volta e recortar o miolo."""
    def por(self, x, y, c): self.p[x, y] = c; self.traco.discard((x, y))

    def recorta(self, x0, y0, w, h):
        T = Tela(w, h); T.linhas = set(self.linhas)
        T.p = {(x - x0, y - y0): c for (x, y), c in self.p.items() if x0 <= x < x0 + w and y0 <= y < y0 + h}
        return T


def solta(T, linhas=(KT, JUNTA)):
    """Troca o pixel sozinho pela cor da vizinhança, sem mexer nas juntas."""
    for _ in range(3):
        troca = {}
        for (x, y), c in T.p.items():
            if c in linhas: continue
            viz = [T.p.get((x + a, y + b)) for a, b in V8]
            if c in viz: continue
            op = [v for v in viz if v and v not in linhas]
            if op: troca[x, y] = max(sorted(set(op)), key=op.count)
        T.p.update(troca)
    return T
