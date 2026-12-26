"""Confere as seis folhas por código, com a arte antiga (antes/, a 16 px por unidade) ampliada em 2 vezes como referência.

Uso: python -X utf8 -B conferir.py. Mede o tamanho, o alfa, as cores, a silhueta, os pixels soltos, o laço da bolha e o
contraste de cada desenho contra os 16 fundos, sem véu e com o véu de 80%. No contraste, cada quadro passa por posições
espalhadas pelo andar, e ficam as médias por andar de dois valores (Delta E 76, os mesmos do panoramas/contraste.py):
- miolo: o desenho inteiro, sem o contorno escuro, contra o fundo atrás dele;
- borda: o contorno, ou a cor logo dentro dele, o que se separar mais do fundo vizinho.
"""
import hashlib, os, re, struct, sys, zlib
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI)
TAMANHO = {"perola": (1, 16, 16), "bolhas": (3, 16, 16), "bolha-grande-folha": (4, 40, 40), "bolha-estouro-folha": (4, 64, 64),
           "coracao-drop": (1, 22, 20), "falta-de-ar-folha": (3, 12, 12)}
ACIMA_DO_VEU = ("bolhas", "falta-de-ar-folha"); VEU_ESCURO = .8
FOLGA = 1.0                                                  # diferença de Delta E que não se nota: o olho percebe a partir de 2,3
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


pontos = lambda q: {(x, y): c for y, l in enumerate(q) for x, c in enumerate(l) if c}
def caixa(d): xs, ys = [p[0] for p in d], [p[1] for p in d]; return min(xs), min(ys), max(xs), max(ys)
def centro(d): return sum(p[0] for p in d) / len(d), sum(p[1] for p in d) / len(d)
def soltos(d):
    """Pixels sem nenhum vizinho, nem na diagonal, da mesma cor."""
    return [(x, y) for (x, y), c in d.items() if not any(d.get((x + a, y + b)) == c for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)]


def conferir():
    sys.path[:0] = [AQUI, os.path.join(ARTE, "icones")]
    import drops
    from drops import PALETA, ENTRE
    sys.path[:0] = [os.path.join(ARTE, "panoramas")]         # antes desta pasta: o previa que o contraste.py importa é o de lá
    from contraste import abrir, recorte, amplia, hx, de, novo, CONTORNO, VEU, X0, X1
    N, V = {}, {}
    for n, (t, w, h) in TAMANHO.items():
        a, b = abrir(f"{AQUI}/{n}.png"), amplia(abrir(f"{AQUI}/antes/{n}.png"), 2)
        ok(f"{n}: tamanho", (len(a[0]), len(a)) == (t * w, h) == (len(b[0]), len(b)), f"{t} de {w}x{h}")
        ok(f"{n}: alfa só 0 ou 255", alfas(f"{AQUI}/{n}.png") <= {0, 255})
        N[n], V[n] = ([recorte(q, i * w, 0, w, h) for i in range(t)] for q in (a, b))

    # cores: as da paleta do guia, lidas dele, e os tons novos, que ficam entre dois dela
    guia = open(f"{ARTE}/guia-de-estilo.md", encoding="utf-8").read().split("## Paleta")[1].split("```")[1]
    dela = {hx(c) for c in re.findall(r"^\S = (#\w{6})", guia, re.M)}; tom = {s: hx(v.split()[0]) for s, v in PALETA.items()}
    for s, (a, b) in ENTRE.items():
        ok(f"tom novo {PALETA[s]}", tom[a] in dela and tom[b] in dela and all(min(p) <= m <= max(p) for m, *p in zip(tom[s], tom[a], tom[b])), f"({PALETA[a].split()[0]} e {PALETA[b].split()[0]})")
    for n in N:
        usa = {c for q in N[n] for l in q for c in l if c}; novas = usa - dela
        ok(f"{n}: até 8 cores, da paleta ou anotadas", len(usa) <= 8 and novas <= {tom[s] for s in ENTRE}, f"{len(usa)}" + (f", {len(novas)} fora da paleta" if novas else ""))

    # silhueta: a caixa de cada quadro é a de antes vezes 2, e o centro do desenho não anda mais de 1 px (meio px do jogo). No
    # estouro a folga é de 3 px: as bolhinhas de dentro sobem, e isso puxa a média para cima. O anel e as gotas não saem do lugar.
    for n in N:
        d, e = [pontos(q) for q in N[n]], [pontos(q) for q in V[n]]
        ok(f"{n}: caixa da silhueta igual à de antes", all(caixa(a) == caixa(b) for a, b in zip(d, e)), " ".join("%d,%d a %d,%d" % caixa(a) for a in d))
        anda = max(max(abs(p - q) for p, q in zip(centro(a), centro(b))) for a, b in zip(d, e)); ok(f"{n}: centro no lugar", anda <= (3 if "estouro" in n else 1), f"anda {anda:.1f} px")
        area = sum(map(len, d)) / sum(map(len, e)); ok(f"{n}: área desenhada, de pelo menos 90% da de antes", area >= .9, f"{area:.0%}")
        s = [(i, p) for i, a in enumerate(d) for p in soltos(a)]; ok(f"{n}: nenhum pixel solto", not s, str(s[:6]) if s else "")
    ok("bolhas: anéis vazios", all(not q[8][8] and not q[7][7] for q in N["bolhas"]))
    ok("falta de ar: bolhinhas cheias", all(q[11 - d // 2][d // 2] and q[12 - d // 2][d // 2 - 1] for q, d in zip(N["falta-de-ar-folha"], (10, 8, 4))))

    # laço: a troca do último para o primeiro quadro não é maior que as outras
    q = N["bolha-grande-folha"]; muda = [sum(a != b for l, m in zip(q[i], q[(i + 1) % 4]) for a, b in zip(l, m)) for i in range(4)]
    ok("bolha grande: laço sem salto", muda[3] <= max(muda[:3]) * 1.1, f"px que mudam: {muda[:3]} e, na volta, {muda[3]}")

    # contraste
    escurece = lambda c, v: tuple(round(a + (b - a) * v) for a, b in zip(c[:3], VEU))
    def partes(q):
        d = pontos(q); passo = 1 if len(d) < 300 else 2; miolo = [(x, y, c[:3]) for (x, y), c in d.items() if c != CONTORNO and (x + y) % passo == 0]
        beira = [(x + a, y + b, [d[p][:3] for p in ((x, y), (x - a, y - b), (x - 2 * a, y - 2 * b)) if p in d]) for x, y in d if (x + y) % passo == 0 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, y + b) not in d]
        return miolo, beira
    FUNDO = {k: [[c[:3] for c in l] for l in novo(k)] for k in range(1, 17)}
    print("contraste, na média dos 16 andares e no pior deles")
    for veu in (0, VEU_ESCURO):
        F = {k: [[escurece(c, veu) for c in l] for l in T] for k, T in FUNDO.items()} if veu else FUNDO
        for n, (t, w, h) in TAMANHO.items():
            tom_ = (lambda c: escurece(c, veu)) if veu and n not in ACIMA_DO_VEU else (lambda c: c); r = []
            for arte in (V, N):
                soma = {k: [0, 0] for k in F}
                for q in arte[n]:
                    miolo, beira = partes(q); miolo = [(x, y, tom_(c)) for x, y, c in miolo]; beira = [(x, y, [tom_(c) for c in l]) for x, y, l in beira]
                    for k, T in F.items():
                        alto = len(T) - 16 - h; lugares = [(X0 + (X1 - X0 - w) * i // 5, 2 + (alto - 4) * j // 2) for j in range(3) for i in range(j % 2, 6, 2)]
                        for X, Y in lugares:
                            soma[k][0] += sum(de(c, T[Y + y][X + x]) for x, y, c in miolo) / len(miolo) / len(lugares) / t
                            soma[k][1] += sum(max(de(c, T[Y + y][X + x]) for c in l) for x, y, l in beira) / len(beira) / len(lugares) / t
                r.append(soma)
            a, b = r; media = lambda s, i: sum(v[i] for v in s.values()) / len(s); pior = lambda s, i: min(v[i] for v in s.values())
            mal = [k for k in F for i in (0, 1) if b[k][i] < a[k][i] - FOLGA]
            conta = "".join(f"  {p} {media(a, i):.0f} -> {media(b, i):.0f} (pior {pior(a, i):.0f} -> {pior(b, i):.0f})" for i, p in enumerate(("miolo", "borda")))
            ok(f"{n}: {'véu de 80%' if veu else 'sem véu  '}", not mal, conta + (f"  pior nos andares {sorted(set(mal))}" if mal else ""))

    soma = lambda: [hashlib.sha256(open(f"{AQUI}/{n}", "rb").read()).hexdigest() for n in [f"{m}.png" for m in TAMANHO] + ["drops.json"]]
    antes = soma(); drops.montar(); ok("rodar de novo dá os mesmos bytes", soma() == antes)
    print("tudo certo" if not falhas else f"{falhas} falhas"); return falhas


if __name__ == "__main__": sys.exit(conferir())
