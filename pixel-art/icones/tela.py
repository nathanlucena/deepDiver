"""Apoio dos geradores da Sprint 5: tela de cores, leitura dos PNG da Sprint 4, SVG e conferência.

Só lê a arte da Sprint 4 (ferramentas/, sprites/ e saida/). Nada aqui grava em Assets/.
"""
import os, sys
sys.dont_write_bytecode = True
ARTE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ARTE, "ferramentas"))
import struct, zlib
from pixels import ler, cores, png, folha, hx

AMOSTRA = os.path.join(ARTE, "amostra", "sprint-5")
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

def sprite(nome): return cores(*ler(f"{ARTE}/sprites/{nome}.txt"))

def abrir(caminho):
    """Lê um PNG gravado por pixels.png (RGBA, filtro 0)."""
    d = open(caminho, "rb").read(); p, z = 8, b""
    while p < len(d):
        n, t = struct.unpack(">I", d[p:p + 4])[0], d[p + 4:p + 8]; c = d[p + 8:p + 8 + n]; p += 12 + n
        if t == b"IHDR": w, h = struct.unpack(">II", c[:8])
        if t == b"IDAT": z += c
    r = zlib.decompress(z); passo = w * 4 + 1
    assert all(r[y * passo] == 0 for y in range(h)), caminho
    px = lambda o: tuple(r[o:o + 4]) if r[o + 3] else None
    return [[px(y * passo + 1 + x * 4) for x in range(w)] for y in range(h)]

def saida(nome): return abrir(f"{ARTE}/saida/{nome}.png")
def recorte(img, x, y, w, h): return [l[x:x + w] for l in img[y:y + h]]
def tela(w, h, cor=None): return [[cor] * w for _ in range(h)]

def por(T, img, x0, y0):
    """Cola img em T, misturando quando há transparência parcial."""
    for j, l in enumerate(img):
        for i, c in enumerate(l):
            x, y = x0 + i, y0 + j
            if c and 0 <= y < len(T) and 0 <= x < len(T[0]):
                f = T[y][x]
                if c[3] == 255 or not f: T[y][x] = c
                else:
                    a = c[3] / 255
                    T[y][x] = tuple(round(f[k] + (c[k] - f[k]) * a) for k in range(3)) + (255,)

def misturar(img, cor, quanto):
    """Puxa as cores para o azul do andar, como a amostra da Sprint 4."""
    return [[c and tuple(round(c[k] + (cor[k] - c[k]) * quanto) for k in range(3)) + (c[3],) for c in l] for l in img]

def gravar_grade(caminho, titulo, paleta, linhas):
    """paleta: lista (simbolo, '#hex papel')."""
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {titulo}\npaleta:\n. = transparente\n")
        for s, v in paleta: f.write(f"{s} = {v}\n")
        f.write("grade:\n" + "\n".join(linhas) + "\n")

def lista_cores(img): return sorted({"#%02x%02x%02x" % c[:3] for l in img for c in l if c})

def svg(caminho, img, escala=16):
    """SVG com um retângulo por faixa horizontal de cor, para o Figma."""
    w, h = len(img[0]), len(img); r = []
    for y, l in enumerate(img):
        x = 0
        while x < w:
            f = x + 1
            while f < w and l[f] == l[x]: f += 1
            if l[x]: r.append('<rect x="%d" y="%d" width="%d" height="1" fill="#%02x%02x%02x"/>' % (x, y, f - x, *l[x][:3]))
            x = f
    with open(caminho, "w", encoding="utf-8", newline="\n") as a:
        a.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * escala}" height="{h * escala}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">' + "".join(r) + "</svg>\n")
