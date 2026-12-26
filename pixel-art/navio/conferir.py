"""Confere o navio e o baú por código: medidas das folhas, alfa, cores, folgas, JSON e contraste nos andares 7, 11 e 15.

Uso: python -X utf8 -B conferir.py. O contraste compara a arte nova com a de antes/, na mesma cena e com o véu do andar.
Miolo: diferença média de cor (Delta E 76) entre o desenho, sem o contorno, e o que está atrás. Luz: contraste entre as
médias, pela conta da WCAG. Borda: parte da silhueta que se separa do vizinho (Delta E de 20 ou mais).
"""
import hashlib, math, os, struct, sys, zlib
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from cena import *
import montar

FOLHAS = {"navio": (192, 92), "navio-surgindo-folha": (8 * 192, 92), "bau": (40, 34), "bau-brilho-folha": (8 * 52, 46)}
CORES = {"navio": 24, "bau": 12, "bau-brilho-folha": 12}
PISO_DE_CIMA, CAMINHO = 8, 18                                         # folgas mínimas, em px do jogo
K = hx("#1b1a33"); falhas = 0


def ok(nome, certo, extra=""):
    global falhas
    falhas += not certo; print("ok   " if certo else "FALHA", nome, extra)


def alfas(caminho):
    d = open(caminho, "rb").read(); w, h = struct.unpack(">II", d[16:24]); p, z = 8, b""
    while p < len(d):
        n = struct.unpack(">I", d[p:p + 4])[0]
        if d[p + 4:p + 8] == b"IDAT": z += d[p + 8:p + 8 + n]
        p += 12 + n
    r = zlib.decompress(z); return {r[y * (w * 4 + 1) + 4 + x * 4] for y in range(h) for x in range(w)}


# ---- contraste
LIN = [(v / 255 / 12.92) if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4 for v in range(256)]
lum = lambda c: .2126 * LIN[c[0]] + .7152 * LIN[c[1]] + .0722 * LIN[c[2]]
_lab, _de = {}, {}


def lab(c):
    if c not in _lab:
        r, g, b = (LIN[v] for v in c[:3]); f = lambda t: t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116
        x, y, z = f((.4124 * r + .3576 * g + .1805 * b) / .9505), f(.2126 * r + .7152 * g + .0722 * b), f((.0193 * r + .1192 * g + .9505 * b) / 1.089)
        _lab[c] = 116 * y - 16, 500 * (x - y), 200 * (y - z)
    return _lab[c]


def de(a, b):
    if (a, b) not in _de: _de[a, b] = math.dist(lab(a), lab(b))
    return _de[a, b]


def medir(T, q, x0, y0, passo=1):
    """T: a cena sem o desenho. q: o desenho. passo: usa um pixel do miolo a cada tantos."""
    px = {(x, y): c for y, l in enumerate(q) for x, c in enumerate(l) if c}; f = lambda x, y: T[y0 + y][x0 + x]
    miolo = [(x, y, c) for (x, y), c in px.items() if c != K and not (x + y) % passo]
    a, b = sum(lum(c) for *_, c in miolo) / len(miolo), sum(lum(f(x, y)) for x, y, _ in miolo) / len(miolo)
    borda = [(x + i, y + j, c, px.get((x - i, y - j), c)) for (x, y), c in px.items() for i, j in ((1, 0), (-1, 0), (0, -1)) if (x + i, y + j) not in px]
    return sum(de(c, f(x, y)) for x, y, c in miolo) / len(miolo), (max(a, b) + .05) / (min(a, b) + .05), sum(max(de(c, f(x, y)), de(d, f(x, y))) >= 20 for x, y, c, d in borda) / len(borda)


mostra = lambda m: f"miolo {m[0]:3.0f}, luz {m[1]:.1f}:1, borda {m[2]:4.0%}"
veu_na_peca = lambda q, v: [[c and veu([[c]], v)[0][0] for c in l] for l in q]


def contraste():
    A, D = pecas(f"{AQUI}/antes", 2), pecas(f"{AQUI}/pecas", 1); heroi, (ax, ay) = P.bicho("mergulhador", "nadando", 1)
    for k, v in VEU.items():
        r = {}
        for nome, p in (("antes", A), ("depois", D)):
            vazia, cheia = andar(k, alga=False), andar(k, p["surgindo"][7], alga=False)
            bau = medir(cheia, veu_na_peca(p["bau"], v), BX, CHAO - 34); navio = medir(vazia, veu_na_peca(p["surgindo"][7], v), NX, CHAO - 92)
            ms = [medir(cheia, heroi, 2 * x - ax, CHAO - 2 * alt - ay, 3) for x in range(30, 100, 7) for alt in range(12, 38, 5)]
            q = veu_na_peca(p["surgindo"][3], v); alto = [(x, y) for y, l in enumerate(q) for x, c in enumerate(l) if c and 0 < y < 91 and not q[y - 1][x]]
            fora = lambda x, y: vazia[CHAO - 93 + y][NX + x]; vulto = sum(max(de(q[y][x], fora(x, y)), de(q[y + 1][x] or q[y][x], fora(x, y))) for x, y in alto) / len(alto)
            r[nome] = bau, navio, tuple(min(m[i] for m in ms) for i in range(3)), vulto
        (b0, n0, h0, s0), (b1, n1, h1, s1) = r["antes"], r["depois"]
        # o miolo de 22 e a borda de 80% são os limites do panoramas/contraste.py
        ok(f"andar {k}: baú se destaca do fundo", b1[0] >= max(22, b0[0]) and b1[1] >= b0[1] and b1[2] >= max(.8, b0[2]), f"{mostra(b1)}  (antes: {mostra(b0)})")
        ok(f"andar {k}: baú se destaca mais que o navio", b1[0] > 1.5 * n1[0] and b1[1] > 1.5 * n1[1], f"navio: {mostra(n1)}  (antes: {mostra(n0)})")
        ok(f"andar {k}: mergulhador na frente do navio, pior posição", h1[0] >= max(22, h0[0] - 3) and h1[1] >= .95 * h0[1] and h1[2] >= max(.8, h0[2] - .05), f"{mostra(h1)}  (antes: {mostra(h0)})")
        ok(f"andar {k}: o vulto se separa da água", s1 >= .9 * s0, f"Delta E médio de {s1:.0f} na borda de cima  (antes: {s0:.0f})")


def conferir():
    I = {n: abrir(f"{AQUI}/pecas/{n}.png") for n in FOLHAS}; D = pecas(f"{AQUI}/pecas", 1); N, B = I["navio"], I["bau"]
    for n, (w, h) in FOLHAS.items():
        ok(f"{n}: tamanho", (len(I[n][0]), len(I[n])) == (w, h), f"{w}x{h}"); ok(f"{n}: alfa só 0 ou 255", alfas(f"{AQUI}/pecas/{n}.png") == {0, 255} or n == "bau" and alfas(f"{AQUI}/pecas/{n}.png") <= {0, 255})
        c = len({p for l in I[n] for p in l if p}); ok(f"{n}: cores", c <= CORES.get(n, 99), f"{c}" + (f" de {CORES[n]}" if n in CORES else ", com o vulto e o fio de luz"))
    nomes = lambda p: {f for f in os.listdir(f"{AQUI}/{p}") if f.endswith((".png", ".json"))}
    ok("mesmos arquivos de antes/", nomes("pecas") == nomes("antes")); ler = lambda p: open(f"{AQUI}/{p}/navio.json", "rb").read().replace(b"\r\n", b"\n"); ok("navio.json igual ao de antes", ler("pecas") == ler("antes"))
    S, R = D["surgindo"], D["brilho"]; cheios = [sum(c is not None for l in q for c in l) for q in S]
    ok("surgir: o último quadro é o navio escurecido", S[7] == montar.escurecido(N)); ok("surgir: 8 quadros diferentes, e o desenho só cresce", len({str(q) for q in S}) == 8 and cheios == sorted(cheios), str(cheios))
    ok("surgir: nada fora da silhueta do navio", all(N[y][x] for q in S for y, l in enumerate(q) for x, c in enumerate(l) if c))
    vazio = tela(52, 46); por(vazio, B, 6, 12); ok("brilho: o quadro 0 é o baú no canto (6, 12)", R[0] == vazio); ok("brilho: 8 quadros diferentes", len({str(q) for q in R}) == 8)
    areia = {hx(c) for c in montar.navio.AREIA}; piso = {c for l in P.PISO[0] for c in l if c}; ok("areia do monte: só cores do piso", areia <= piso)
    ys, xs = [y for y, l in enumerate(N) if any(l)], [x for l in N for x, c in enumerate(l) if c]; topo, fim = 56 - 46 + min(ys) / 2, 8 + (max(xs) + 1) / 2
    ok("folga até o piso de cima", topo >= PISO_DE_CIMA, f"{topo:g} px do jogo"); ok("caminho entre o navio e o baú", 130 - fim >= CAMINHO, f"{130 - fim:g} px do jogo"); ok("caminho depois do baú", 170 - 150 >= CAMINHO, "20 px do jogo até a parede")
    ok("o navio encosta no chão", any(N[-1])); ok("o baú encosta no chão", all(B[-1]))
    contraste()
    soma = lambda: {n: hashlib.sha256(open(f"{AQUI}/pecas/{n}", "rb").read()).hexdigest() for n in sorted(nomes("pecas"))}
    antes = soma(); montar.montar(); ok("rodar de novo dá os mesmos bytes", soma() == antes)
    print("tudo certo" if not falhas else f"{falhas} falhas"); return falhas


if __name__ == "__main__": sys.exit(conferir())
