"""Confere as peças: medidas, alfa, divisas, emendas, nomes, panoramas.json e contraste. Uso: python -X utf8 -B conferir.py [sem-contraste]"""
import os, re, struct, sys, zlib
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); PECAS = f"{AQUI}/pecas"
sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "icones")]
from tela import abrir, hx
DIVISA, ALTO, TETO = hx("#142f66"), hx("#63bde0"), hx("#205599")
falhas = 0


def ok(nome, certo, extra=""):
    global falhas
    falhas += not certo; print("ok   " if certo else "FALHA", nome, extra)


def alfas(nome):
    d = open(f"{PECAS}/{nome}.png", "rb").read(); w, h = struct.unpack(">II", d[16:24]); p, z = 8, b""
    while p < len(d):
        n = struct.unpack(">I", d[p:p + 4])[0]; z += d[p + 8:p + 8 + n] if d[p + 4:p + 8] == b"IDAT" else b""; p += 12 + n
    r = zlib.decompress(z); return {v for y in range(h) for v in r[y * (w * 4 + 1) + 4:(y + 1) * (w * 4 + 1):4]}


salto = lambda a, b: sum(sum(abs(i - j) for i, j in zip(p[:3], q[:3])) for p, q in zip(a, b)) / len(a)


class Leitura:
    """O panoramas.json lido como o jogo lê (DadosDoFundo.cs), por expressão regular."""
    texto = open(f"{PECAS}/panoramas.json", encoding="utf-8").read(); numeros = staticmethod(lambda t: [int(n) for n in re.findall(r"-?\d+", t)])
    def peca(s, nome): m = re.search(rf'"{nome}":\s*{{.*?"fps":\s*(\d+),\s*"quadros":\s*\[(.*?)\]', s.texto, re.S); return int(m[1]), s.numeros(m[2])
    def lista(s, nome): return [(a, s.numeros(b)) for a, b in re.findall(r'"([a-z-]+)",([^\]]*)', re.search(rf'"{nome}":\s*\[(.*?\])\s*\]', s.texto, re.S)[1])]


def conferir(contraste=True):
    import json
    J, D = Leitura(), json.load(open(f"{PECAS}/panoramas.json", encoding="utf-8")); nomes = sorted(f[:-4] for f in os.listdir(PECAS) if f.endswith(".png"))
    mares = [n for n in nomes if n.startswith("mar-")]; I = {int(n[4:]): abrir(f"{PECAS}/{n}.png") for n in mares}; animadas = [n for n in D if n != "montagem"]
    ok("andares seguidos, de 4 em 4", sorted(I) == list(range(1, len(I) + 1)) and len(I) % 4 == 0, str(len(I)))
    ok("fatias: medida", all((len(f[0]), len(f)) == (480, 176 if k == 1 else 128) for k, f in I.items())); ok("fatias: opacas", all(alfas(n) == {255} for n in mares))
    ok("topo do andar 1 liso", all(c == ALTO for l in I[1][:24] for c in l))
    lisa = lambda ls: all(c == DIVISA for l in ls for c in l)
    for k in range(4, len(I) + 1, 4): ok(f"divisa: base do andar {k}", lisa(I[k][-6:]), "6 linhas de #142f66")
    for k in range(5, len(I) + 1, 4): ok(f"divisa: topo do andar {k}", lisa(I[k][:6]), "6 linhas de #142f66")
    for k in range(1, len(I)):
        T = I[k][-24:] + I[k + 1][:24]; s = [salto(a, b) for a, b in zip(T, T[1:])]; ok(f"emenda {k} com {k + 1}", s[23] <= max(s[:23] + s[24:]), f"{s[23]:.1f}; em volta, até {max(s[:23] + s[24:]):.1f}")
    if len(I) > 4:                                           # depois do último, a sequência volta ao andar 5, normal ou espelhada
        for lado, cima in (("", I[len(I)]), (" espelhado", [l[::-1] for l in I[len(I)]])):
            T = cima[-24:] + I[5][:24]; s = [salto(a, b) for a, b in zip(T, T[1:])]; ok(f"emenda {len(I)}{lado} com 5", s[23] <= max(s[:23] + s[24:]), f"{s[23]:.1f}; em volta, até {max(s[:23] + s[24:]):.1f}")
    from contraste import lab, novo
    limite, teto = lab(TETO)[0], 45                          # a água alta do andar 3 de antes, e o mais claro que aquele andar tinha
    import importlib
    for n in range(2, len(I) // 4 + 1):
        t = max(lab(hx(c))[0] for c in importlib.import_module(f"panorama_{n}").TONS); ok(f"panorama {n}: água não passa de #205599", t <= limite + .2, f"L* {t:.0f} de {limite:.0f}")
    for k in range(5, len(I) + 1):
        v = sorted(lab(c)[0] for l in novo(k)[:112:2] for c in l[76:404:2]); ok(    # com as peças paradas por cima
            f"andar {k}: claro até o andar 3 de antes", v[-len(v) // 50] <= teto, f"L* {v[-len(v) // 50]:.0f} de {teto}, em 98% do andar")
    luz = {k: sum(lab(c)[0] for l in I[k][::2] for c in l[76:404:2]) / (len(I[k][::2]) * 164) for k in I}
    for n in range(3, len(I) // 4 + 1):
        ks = range(4 * n - 3, 4 * n + 1); m = sum(luz[k] for k in ks) / 4; ok(f"panorama {n}: em média, não é mais escuro que o andar 4", m >= luz[4], f"L* {m:.1f} contra {luz[4]:.1f}; por andar: " + ", ".join(f"{luz[k]:.1f}" for k in ks))
    def agito(k):                                            # diferença de cor entre vizinhos, onde ficam o navio e o baú
        F = I[k]; d = [sum((a - b) ** 2 for a, b in zip(lab(F[y][x]), lab(q))) ** .5 for y in range(56, 112) for f in ((80, 272), (324, 364)) for x in range(*f) for q in (F[y][x + 1], F[y + 1][x])]; return sum(d) / len(d)
    for k in range(11, len(I) + 1, 4): ok(f"andar {k}: metade de baixo tão calma quanto a do 7", agito(k) <= agito(7), f"{agito(k):.2f} contra {agito(7):.2f}")
    ok("nomes só com a-z e hífen", all(re.fullmatch(r"[a-z-]+", n) for n in nomes if n not in mares)); ok("toda peça tem folha, e toda folha tem peça", set(animadas) | {"raio-fino", "raio-largo"} == set(nomes) - set(mares))
    for n in animadas:
        (w, h), f = D[n]["quadro"], abrir(f"{PECAS}/{n}.png"); q = [[l[i:i + w] for l in f] for i in range(0, len(f[0]), w)]; usa = set(D[n]["quadros"])
        certo = len(f) == h and len(f[0]) % w == 0 and usa == set(range(len(q))) and alfas(n) == {0, 255} and len({str(a) for a in q}) == len(q) and J.peca(n) == (D[n]["fps"], D[n]["quadros"]) and 2 <= D[n]["fps"] <= 5
        ok(n, certo, f"{len(q)} quadros de {w}x{h}, {D[n]['fps']} por segundo, {len({c for l in f for c in l if c})} cores")
    E, C, R = (J.lista(n) for n in ("enfeites", "cardumes", "raios")); M = D["montagem"]
    ok("montagem lida como no jogo", [[a, *b] for a, b in E] == M["enfeites"] and [[a, *b] for a, b in C] == M["cardumes"] and [[a, *b] for a, b in R] == M["raios"])
    for n, v in E + C:
        w, h = D[n]["quadro"]; k, x, y = v[:3]
        if not (0 <= y + h / 2 < len(I[k]) and 0 <= x and x + w <= 480): ok(f"{n} no andar {k}", False, "fora da fatia")
    ok("enfeites: atraso e lado", all(0 <= v[3] < 4 and v[4] in (0, 1) for _, v in E)); ok("nados: até 8 px por segundo e onda até 3", all(0 < abs(v[3]) <= 8 and 0 <= v[4] <= 3 for _, v in C))
    for k in I:
        q = {n for n, v in E + C if v[0] == k}; ok(f"andar {k}: 2 a 5 peças que se mexem", 2 <= len(q) <= 5, ", ".join(sorted(q)))
    for n, w in (("raio-fino", 116), ("raio-largo", 132)): r = abrir(f"{PECAS}/{n}.png"); ok(n, (len(r[0]), len(r)) == (w, 400), f"{w}x400, forças {sorted(alfas(n) - {0})}")
    print("área das texturas:", sum(len(abrir(f"{PECAS}/{n}.png")) * len(abrir(f"{PECAS}/{n}.png")[0]) for n in nomes), "px;", "cores por fatia:", ", ".join(str(len({c for l in I[k] for c in l})) for k in I))
    if contraste:
        from contraste import comparar
        p = comparar(); ok("contraste dos personagens não piora de modo que se note", not p, str(p) if p else "")
    print("tudo certo" if not falhas else f"{falhas} falhas"); return falhas


if __name__ == "__main__": sys.exit(1 if conferir("sem-contraste" not in sys.argv) else 0)
