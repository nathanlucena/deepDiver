"""Mede o contraste entre os personagens e o fundo, só com a água e com o cenário. Uso: python -X utf8 -B contraste.py

Passa cada desenho por todo o andar, de 4 em 4 px, e guarda a pior posição:
- miolo: diferença de cor média (Delta E 76) entre cada pixel colorido do desenho e o pixel do fundo atrás dele;
- borda: parte da silhueta que se separa do fundo vizinho (Delta E de 20 ou mais no contorno ou na cor logo dentro dele);
- luz: contraste WCAG entre a luminância média do miolo e a do fundo atrás dele.
"""
from fundo import *
from cenas import agua
LIN = [(v / 255 / 12.92) if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4 for v in range(256)]
memo = {}
def lab(c):
    c = c[:3]
    if c not in memo:
        r, g, b = (LIN[v] for v in c); f = lambda t: t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116
        x, y, z = f((.4124 * r + .3576 * g + .1805 * b) / .9505), f(.2126 * r + .7152 * g + .0722 * b), f((.0193 * r + .1192 * g + .9505 * b) / 1.089)
        memo[c] = (116 * y - 16, 500 * (x - y), 200 * (y - z))
    return memo[c]
lum = lambda c: .2126 * LIN[c[0]] + .7152 * LIN[c[1]] + .0722 * LIN[c[2]]
de = lambda a, b: sum((p - q) ** 2 for p, q in zip(lab(a), lab(b))) ** .5
CONTORNO = hx("#1b1a33")
BOLHA = recorte(abrir(f"{ARTE}/drops/antes/bolhas.png"), 16, 0, 8, 8)      # a de 16 px por unidade, como o fundo desta pasta
SPR = {"Topete parada": topete("parado", 0), "Topete nadando": topete("nadando", 1), "passivo": peixe(P, 0), "agressivo": peixe(A, 0), "perola": PEROLA, "bolha": BOLHA}
def medir(T, k, q):
    ox, oy = (len(T[0]) - 176) // 2, (len(T) - 320) // 2
    px = [(x, y, c) for y, l in enumerate(q) for x, c in enumerate(l) if c]; d = {(x, y): c for x, y, c in px}
    miolo = [p for p in px if p[2] != CONTORNO]; x0, x1 = min(p[0] for p in px), max(p[0] for p in px); y0, y1 = min(p[1] for p in px), max(p[1] for p in px)
    borda = []
    for x, y, c in px:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in d: borda.append((x + a, y + b, c, d.get((x - a, y - b), c)))
    ls = sum(lum(c) for *_, c in miolo) / len(miolo); r = []
    for X in range(ox + 6 - x0, ox + 170 - x1, 4):
        for Y in range(oy + TOPO[k] - y0, oy + TOPO[k] + LIVRE[k] - y1, 4):
            m = sum(de(c, T[Y + y][X + x]) for x, y, c in miolo) / len(miolo)
            f = lambda x, y: T[min(len(T) - 1, max(0, Y + y))][min(len(T[0]) - 1, max(0, X + x))]
            b = sum(max(de(c, f(x, y)), de(i, f(x, y))) >= 20 for x, y, c, i in borda) / len(borda)
            lf = sum(lum(T[Y + y][X + x]) for x, y, _ in miolo) / len(miolo); r.append((m, b, (max(ls, lf) + .05) / (min(ls, lf) + .05)))
    return tuple(f([v[i] for v in r]) for f in (min, lambda v: sorted(v)[len(v) // 2]) for i in range(3))
def so_agua(W, H):
    """O degradê de cada andar, sem cenário nem raios: era o fundo do jogo até o DIVE-56."""
    T = tela(W, H, hx(CORES[0]["a"].split()[0])); dx, dy = (W - L) // 2, (H - 320) // 2
    for k in range(4): por(T, [[hx(CORES[k][s].split()[0]) for s in l] for l in agua(k)], dx, dy + TOPO[k])
    return T
if __name__ == "__main__":
    F = [so_agua(176, 391), fundo_novo(176, 391)]
    print("pior posição, só água -> com cenário; entre parênteses, a posição do meio")
    for k in range(4):
        faixa = []
        for T in F:
            ls = sorted(lab(T[35 + TOPO[k] + y][x])[0] for y in range(LIVRE[k]) for x in range(6, 170)); faixa.append((ls[len(ls) // 50], ls[-len(ls) // 50]))
        print(f"\nandar {k + 1}: luz L* do fundo, de 2% a 98%: " + " -> ".join("%.0f a %.0f" % f for f in faixa))
        for n, q in SPR.items():
            a, b = (medir(T, k, q) for T in F)
            print(f"  {n:15} miolo {a[0]:.0f} -> {b[0]:.0f}   borda {a[1]:.0%} -> {b[1]:.0%} ({a[4]:.0%} -> {b[4]:.0%})   luz {a[2]:.1f}:1 -> {b[2]:.1f}:1 ({a[5]:.1f} -> {b[5]:.1f})")
        for nome, kk, x, y, vel, _ in CARDUMES:
            if kk == k + 1:
                q = ANIMA[nome][0]; S = fundo_novo(176, 391, False); v = [de(c, S[35 + TOPO[k] + y + j][x - 32 + i]) for j, l in enumerate(q) for i, c in enumerate(l) if c and 0 <= x - 32 + i < 176]
                print(f"  {nome:15} miolo {sum(v) / len(v):.0f}")
