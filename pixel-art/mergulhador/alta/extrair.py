"""Extrai a arte do usuário (referencia.png e referencia-folha.png) na grade verdadeira de pixels.

referencia.png: blocos de 2x2 alinhados em 0,0. referencia-folha.png: blocos de 3 a 4 px irregulares, então as linhas da
grade são achadas quadro a quadro por programação dinâmica sobre as bordas de cor. Cada célula fica com a cor dominante,
nunca a média, já na paleta única. Grava as grades em extraido/*.txt. Só lê as referências.
"""
import os, struct, sys, zlib
from collections import Counter
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(AQUI)
from paleta import COR, JUNTAR, rgb

def ler_png(caminho):
    d = open(caminho, "rb").read(); p, z = 8, b""
    while p < len(d):
        n, t = struct.unpack(">I", d[p:p + 4])[0], d[p + 4:p + 8]; c = d[p + 8:p + 8 + n]; p += 12 + n
        if t == b"IHDR": w, h, bits, tipo = struct.unpack(">IIBB", c[:10]); assert (bits, tipo) == (8, 6)
        if t == b"IDAT": z += c
    r = zlib.decompress(z); passo = w * 4; antes = bytearray(passo); img = []
    for y in range(h):
        f = r[y * (passo + 1)]; l = bytearray(r[y * (passo + 1) + 1:(y + 1) * (passo + 1)])
        for i in range(passo):
            a = l[i - 4] if i > 3 else 0; b = antes[i]; c = antes[i - 4] if i > 3 else 0
            if f == 4:
                q = a + b - c; pa, pb, pc = abs(q - a), abs(q - b), abs(q - c); v = a if pa <= pb and pa <= pc else b if pb <= pc else c
            else: v = (0, a, b, (a + b) // 2)[f]
            l[i] = (l[i] + v) & 255
        antes = l; img.append([tuple(l[x * 4:x * 4 + 4]) for x in range(w)])
    return img

def grade(e, menor=3, maior=4, medio=3.4):
    """Posições das linhas da grade que somam mais borda, com passo entre menor e maior."""
    n = len(e); m = sum(e) / n; melhor = [(-1e9, -1)] * n
    for i in range(n):
        if i < maior: melhor[i] = (e[i], -1)
        for s in range(menor, maior + 1):
            if i - s >= 0 and melhor[i - s][0] + e[i] - m * s / medio > melhor[i][0]: melhor[i] = (melhor[i - s][0] + e[i] - m * s / medio, i - s)
    i = max(range(n - maior, n), key=lambda k: melhor[k][0]); r = []
    while i >= 0: r.append(i); i = melhor[i][1]
    return r[::-1]
dif = lambda a, b: min(120, sum(abs(a[k] - b[k]) for k in range(3)))
CORPO = "ksmSRLhHdDngGBciwvofyq"; AGUA = "WtTuU"
def perto(p, usa):
    # diferença ponderada, mais fiel ao olho que a distância simples
    def d(c):
        q = rgb(c); m = (p[0] + q[0]) / 2
        return (2 + m / 256) * (p[0] - q[0]) ** 2 + 4 * (p[1] - q[1]) ** 2 + (2 + (255 - m) / 256) * (p[2] - q[2]) ** 2
    return min(usa, key=d)
def quadro(f, x0, y0, x1, y1, usa, fundo=226):
    ex = [sum(dif(f[y][x], f[y][x - 1]) for y in range(y0, y1)) for x in range(x0, x1)]
    ey = [sum(dif(f[y][x], f[y - 1][x]) for x in range(x0, x1)) for y in range(y0, y1)]
    gx, gy = [x0 + v for v in grade(ex)], [y0 + v for v in grade(ey)]
    linhas = []
    for a, b in zip(gy, gy[1:]):
        l = ""
        for c, d in zip(gx, gx[1:]):
            # miolo da célula, para a borda borrada pesar menos
            v = Counter()
            for y in range(a, b):
                for x in range(c, d):
                    p = f[y][x]; s = "." if min(p[:3]) > fundo and max(p[:3]) - min(p[:3]) < 14 else perto(p, usa)
                    v[s] += 3 if a < y < b - 1 or (b - a == 3 and y == a + 1) else 1
            l += v.most_common(1)[0][0]
        linhas.append(l)
    while linhas and set(linhas[0]) <= {"."}: linhas.pop(0)
    while linhas and set(linhas[-1]) <= {"."}: linhas.pop()
    e = min(len(l) - len(l.lstrip(".")) for l in linhas if set(l) != {"."}); d = min(len(l) - len(l.rstrip(".")) for l in linhas if set(l) != {"."})
    return [l[e:len(l) - d] for l in linhas]
def gravar(nome, g):
    os.makedirs(f"{AQUI}/extraido", exist_ok=True)
    usa = {c for l in g for c in l}
    with open(f"{AQUI}/extraido/{nome}.txt", "w", encoding="utf-8", newline="\n") as a:
        a.write(f"# {nome}, extraído da arte do usuário, {len(g[0])}x{len(g)}\npaleta:\n. = transparente\n" + "".join(f"{c} = {v}\n" for c, v in COR.items() if c in usa) + "grade:\n" + "\n".join(g) + "\n")
    print(nome, f"{len(g[0])}x{len(g)}")

if __name__ == "__main__":
    r = ler_png(f"{BASE}/referencia.png"); mapa = {h: c for c, l in JUNTAR.items() for h in l.split()}
    dom = lambda x, y: Counter(r[y + j][x + i] for i in (0, 1) for j in (0, 1)).most_common(1)[0][0]
    gravar("parado", ["".join(mapa["%02x%02x%02x" % p[:3]] if p[3] > 127 else "." for p in (dom(x * 2, y * 2) for x in range(41, 88))) for y in range(19, 110)])
    f = ler_png(f"{BASE}/referencia-folha.png")
    for nome, caixa in {"corre-1": (1375, 1055, 1595, 1315), "corre-2": (1695, 1055, 1905, 1315), "mergulha-1": (45, 1400, 275, 1635),
                        "mergulha-2": (370, 1400, 645, 1615), "mergulha-3": (705, 1395, 965, 1635)}.items(): gravar(nome, quadro(f, *caixa, CORPO))
    for nome, caixa in {"anel": (1055, 1605, 1220, 1637), "respingo-1": (55, 1780, 315, 1945), "respingo-2": (565, 1770, 845, 1945),
                        "respingo-3": (1115, 1755, 1385, 1955), "respingo-4": (1625, 1685, 1945, 1955)}.items(): gravar(nome, quadro(f, *caixa, AGUA, 236))
