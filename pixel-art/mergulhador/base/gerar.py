"""Monta uma pose a partir da imagem do usuário. Uso: python -X utf8 -B gerar.py parado|nadando|bracada"""
from recortar import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "ferramentas"))
from pixels import png, folha
from paleta import COR
from extrair import grade, dif
hexa = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
# cores da referência do usuário, mais os tons que só aparecem nas imagens novas (braço e perna de trás, tira, cabelo)
PAL = [hexa(v) for c, v in COR.items() if c not in "WtTuU"] + [hexa(h) for h in ("#cc7562", "#f8d0a0", "#2a2b45", "#b8602c", "#3b84b4", "#7a3030", "#e0631f")]
PRETO = PAL[0]; memo = {}
BRACO = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (148, 114)
def apagar_membro(g, x, y, fechar=((155, 110), (156, 110), (157, 110), (158, 110))):
    """Tira a área de cor fechada pelo contorno que contém (x, y), e o contorno que sobra solto dela."""
    for a, b in fechar: g[b][a] = PRETO + (255,)      # o contorno tem uma falha de uma linha aqui
    area, pilha = set(), [(x, y)]
    while pilha:
        a, b = pilha.pop()
        if (a, b) in area or not g[b][a] or max(g[b][a][:3]) < 60: continue
        area.add((a, b)); pilha += [(a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)]
    assert 20 < len(area) < 900, len(area)
    for a, b in area: g[b][a] = None
    for _ in range(3):
        soltos = [(a, b) for b in range(1, len(g) - 1) for a in range(1, len(g[0]) - 1) if g[b][a] and max(g[b][a][:3]) < 60
                  and any(abs(a - p) < 5 and abs(b - q) < 5 for p, q in area)
                  and not any(g[b + d][a + c] and max(g[b + d][a + c][:3]) >= 60 for c in (-1, 0, 1) for d in (-1, 0, 1))]
        for a, b in soltos: g[b][a] = None
    # migalhas de contorno que ficaram soltas do corpo
    visto = set()
    for b in range(len(g)):
        for a in range(len(g[0])):
            if g[b][a] and (a, b) not in visto:
                parte, pilha = set(), [(a, b)]
                while pilha:
                    c, d = pilha.pop()
                    if (c, d) not in parte and 0 <= d < len(g) and 0 <= c < len(g[0]) and g[d][c]: parte.add((c, d)); pilha += [(c + 1, d), (c - 1, d), (c, d + 1), (c, d - 1)]
                visto |= parte
                if len(parte) < 60:
                    for c, d in parte: g[d][c] = None
    # refaz o contorno de 2 px na borda nova do corpo
    for _ in range(2):
        borda = [(a, b) for b in range(1, len(g) - 1) for a in range(1, len(g[0]) - 1) if not g[b][a] and any(abs(a - p) < 7 and abs(b - q) < 7 for p, q in area)
                 and any(g[b + d][a + c] and max(g[b + d][a + c][:3]) >= 60 for c, d in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (0, 2)))]
        for a, b in borda: g[b][a] = PRETO + (255,)
    return len(area)
def na_grade(img, c):
    """A imagem parada tem os pixels verdadeiros em blocos de 15 ou 16 px: acha as linhas da grade e lê o miolo de cada bloco."""
    x0, y0, x1, y1, pts = c; X0, Y0, X1, Y1 = x0 - 8, y0 - 8, x1 + 8, y1 + 8
    ex = [sum(dif(img[y][x], img[y][x - 1]) for y in range(Y0, Y1, 3)) for x in range(X0, X1)]
    ey = [sum(dif(img[y][x], img[y - 1][x]) for x in range(X0, X1, 3)) for y in range(Y0, Y1)]
    gx, gy = ([o + v for v in grade(e, 15, 16, 15.62)] for o, e in ((X0, ex), (Y0, ey))); r = []
    for a, b in zip(gy, gy[1:]):
        l = []
        for d, f in zip(gx, gx[1:]):
            v = [img[y][x][:3] for y in range(a + 5, b - 4) for x in range(d + 5, f - 4)]
            fora = sum(magenta(p) > .6 for p in v) * 2 > len(v)
            p = tuple(sorted(q[k] for q in v)[len(v) // 2] for k in range(3)); l.append(None if fora else PRETO if magenta(p) > .22 else min(PAL, key=lambda q: dist(p, q)))
        r.append(l)
    r = [l for l in r if any(l)]; xs = [i for l in r for i, p in enumerate(l) if p]
    return [l[min(xs):max(xs) + 1] for l in r]
def pose(nome):
    img = ler_png(f"{AQUI}/origem-{nome}.png"); cs = separar(img, menor=2000); chao = CY + CH
    if nome == "parado":
        g = na_grade(img, cs[0])
        g = [[p for p in li for _ in (0, 1)] for li in g for _ in (0, 1)]; print(len(g[0]), len(g))
        return [quadro(g, 180 - 47, chao - len(g))]
    larg = sorted(largura_do_cabelo(c, {"nadando": .40, "bracada": .34}[nome]) for c in cs); e = larg[len(larg) // 2] / CABECA
    gs = [reduzir(img, c, e, PAL, memo) for c in cs]; off = alinhar(gs, 62); base_y = max(len(g) + dy for g, (dx, dy) in zip(gs, off))
    xs = [i for l in gs[0][:60] for i, c in enumerate(l) if c]
    qs = [quadro(g, 180 - (min(xs) + max(xs)) // 2 + dx, chao - base_y + dy) for g, (dx, dy) in zip(gs, off)]
    if nome == "bracada" and "-ver" in sys.argv: print("\n".join("%3d " % y + "".join("." if not c else "#" if max(c[:3]) < 60 else "o" for c in qs[1][y][125:185]) for y in range(88, 140)))
    elif nome == "bracada": print("braço a mais:", apagar_membro(qs[1], *BRACO), "pixels")
    print(nome, "escala", round(e, 3), "ajuste", off); return qs
if __name__ == "__main__":
    n = sys.argv[1]; qs = pose(n); png(f"{AQUI}/{n}.png", folha(qs)); print(n, len(qs), "quadros", len({c for q in qs for l in q for c in l if c}), "cores")
