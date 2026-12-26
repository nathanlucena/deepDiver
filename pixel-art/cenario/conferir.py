"""Confere as 5 peças por código: tamanho, alfa, transparência, base, cores, emenda e repetição dos bytes.

Uso: python -X utf8 -B conferir.py
"""
import hashlib, os, struct, sys, zlib
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "icones")]
from tela import abrir, recorte
TAMANHO = {"tile-piso": (96, 16), "tile-parede": (48, 32), "base-rocha": (32, 160), "coral": (28, 26), "alga-balanco": (32, 40)}
RECUO = 2                                                    # quanto a face da parede pode recuar: o piso avança 2 px sobre ela
falhas = 0


def ok(nome, certo, extra=""):
    global falhas
    falhas += not certo; print("ok   " if certo else "FALHA", nome, extra)


def alfas(caminho):
    """Todos os valores de alfa do arquivo, sem passar pelo abrir, que junta o alfa 0."""
    d = open(caminho, "rb").read(); w, h = struct.unpack(">II", d[16:24]); p, z = 8, b""
    while p < len(d):
        n = struct.unpack(">I", d[p:p + 4])[0]
        if d[p + 4:p + 8] == b"IDAT": z += d[p + 8:p + 8 + n]
        p += 12 + n
    r = zlib.decompress(z); return {r[y * (w * 4 + 1) + 4 + x * 4] for y in range(h) for x in range(w)}


def salto(a, b):
    """Diferença média de cor entre duas colunas ou linhas vizinhas. Vazio conta como preto."""
    return sum(sum(abs(i - j) for i, j in zip((p or (0, 0, 0))[:3], (q or (0, 0, 0))[:3])) for p, q in zip(a, b)) / len(a)


def emenda(nome, img, passo):
    """img já repetida ou montada; passo: distância entre as juntas. Compara a junta com o miolo (img em linhas)."""
    s = [salto(img[i], img[i + 1]) for i in range(len(img) - 1)]
    junta = [v for i, v in enumerate(s) if (i + 1) % passo == 0]; dentro = [v for i, v in enumerate(s) if (i + 1) % passo]
    ok(f"emenda {nome}", max(junta) <= max(dentro), f"junta {max(junta):.0f}, por dentro média {sum(dentro) / len(dentro):.0f} e máximo {max(dentro):.0f}")


vira = lambda img: [list(l) for l in zip(*img)]              # colunas viram linhas
lado = lambda *q: [sum((list(a[y]) for a in q), []) for y in range(len(q[0]))]


def conferir():
    I = {n: abrir(f"{AQUI}/{n}.png") for n in TAMANHO}
    for n, (w, h) in TAMANHO.items():
        img = I[n]; ok(f"{n}: tamanho", (len(img[0]), len(img)) == (w, h), f"{w}x{h}")
        ok(f"{n}: alfa só 0 ou 255", alfas(f"{AQUI}/{n}.png") <= {0, 255})
        c = len({p for l in img for p in l if p}); ok(f"{n}: até 16 cores", c <= 16, str(c))
    P, Q = ([recorte(I[n], i * w, 0, w, h) for i in range(3)] for n, w, h in (("tile-piso", 32, 16), ("tile-parede", 16, 32)))
    ok("piso: linha de cima cheia", all(P[0][0]) and all(P[1][0][10:]) and all(P[2][0][:22]))
    ok("piso: 10 px vazios nas pontas", not any(p for l in P[1] for p in l[:10]) and not any(p for l in P[2] for p in l[22:]))
    ok("piso: vazio só embaixo da rocha", all(not any(l[x] for l in q[y:]) for q, xs in zip(P, (range(32), range(10, 32), range(22))) for x in xs for y in range(16) if not q[y][x]))
    ok("piso: cheio até a linha 12", all(all(l) for l in P[0][:13]))
    ok("parede: meio opaco", all(all(l) for l in Q[0]))
    ok(f"parede: recuo de até {RECUO} px na água", all(all(l[RECUO:]) for l in Q[1]) and all(all(l[:-RECUO]) for l in Q[2]))
    ok("base: opaca", all(all(l) for l in I["base-rocha"]))
    A = [recorte(I["alga-balanco"], i * 16, 0, 16, 40) for i in (0, 1)]
    ok("coral: encosta na última linha", any(I["coral"][-1])); ok("alga: encosta na última linha", any(A[0][-1]) and any(A[1][-1]))
    ok("alga: pé parado", A[0][-4:] == A[1][-4:]); ok("alga: balança", A[0] != A[1], f"{sum(a != b for l, m in zip(*A) for a, b in zip(l, m))} px mudam")
    emenda("piso, meio 3 vezes", vira(lado(P[0], P[0], P[0])), 32); emenda("piso, ponta meio ponta", vira(lado(P[1], P[0], P[2])), 32)
    emenda("parede, meio 3 vezes de lado", vira(lado(Q[0], Q[0], Q[0])), 16); emenda("parede, face meio face", vira(lado(Q[1], Q[0], Q[2])), 16)
    for q, n in zip(Q, ("meio", "água à esquerda", "água à direita")): emenda(f"parede em pé, {n}", q * 3, 32)
    emenda("base 3 vezes de lado", vira(lado(*[I["base-rocha"]] * 3)), 32)
    import montar
    soma = lambda: {n: hashlib.sha256(open(f"{AQUI}/{n}.png", "rb").read()).hexdigest() for n in TAMANHO}
    antes = soma(); montar.montar(); ok("rodar de novo dá os mesmos bytes", soma() == antes)
    print("tudo certo" if not falhas else f"{falhas} falhas"); return falhas


if __name__ == "__main__": sys.exit(conferir())
