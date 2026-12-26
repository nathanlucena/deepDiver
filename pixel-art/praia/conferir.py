"""Confere a praia: medidas, alfa, emendas, a linha da areia, o mergulhador e o praia.json lido pelo jogo. Uso: python -X utf8 -B conferir.py"""
import hashlib, re, struct, zlib
from praia import *
import praia
ANTES = f"{AQUI}/antes"
# peça: (largura e altura do quadro na imagem, número de quadros)
MEDIDAS = {"ceu-e-mar": (360, 800, 1), "nuvem-1": (56, 14, 1), "nuvem-2": (74, 16, 1), "nuvem-3": (78, 16, 1), "nuvem-4": (56, 12, 1), "nuvens-do-horizonte": (480, 44, 1),
           "ilha": (88, 24, 1), "brilhos-do-mar": (360, 132, 4), "capim-do-recife": (32, 40, 4), "cardume-da-praia": (84, 40, 4), "raio-fino": (56, 160, 1),
           "raio-largo": (72, 160, 1), "espuma": (184, 10, 4), "areia": (360, 180, 1), "coqueiro": (120, 152, 3)}
CHAVES = {"peca", "xy", "fps", "quadros", "largura", "px_por_segundo", "volta", "repete", "desde", "vira"}
falhas = 0


def ok(nome, certo, extra=""):
    global falhas
    falhas += not certo; print("ok   " if certo else "FALHA", nome, extra)


def alfas(nome):
    """Todos os valores de alfa do arquivo, sem passar pelo abrir, que junta o alfa 0."""
    d = open(f"{PECAS}/{nome}.png", "rb").read(); w, h = struct.unpack(">II", d[16:24]); p, z = 8, b""
    while p < len(d):
        n = struct.unpack(">I", d[p:p + 4])[0]; z += d[p + 8:p + 8 + n] if d[p + 4:p + 8] == b"IDAT" else b""; p += 12 + n
    r = zlib.decompress(z); return {v for y in range(h) for v in r[y * (w * 4 + 1) + 4:(y + 1) * (w * 4 + 1):4]}


salto = lambda a, b: sum(sum(abs(i - j) for i, j in zip((p or (0, 0, 0))[:3], (q or (0, 0, 0))[:3])) for p, q in zip(a, b)) / len(a)
coluna = lambda img, x: [l[x] for l in img]


def conferir():
    J = json.load(open(f"{PECAS}/praia.json", encoding="utf-8")); velho = json.load(open(f"{ANTES}/praia.json", encoding="utf-8")); C = J["camadas"]
    I = {n: abrir(f"{PECAS}/{n}.png") for n in MEDIDAS}
    ok("arquivos em pecas/", sorted(os.listdir(PECAS)) == sorted([f"{n}.png" for n in MEDIDAS] + ["praia.json"]))
    for n, (w, h, q) in MEDIDAS.items():
        a, img = alfas(n), I[n]; quadros = [recorte(img, i * w, 0, w, h) for i in range(q)]
        certo = {255} if n == "ceu-e-mar" else {0, 14 // 2, 14, 28, 44 // 2, 44, 62 // 2, 62} if n.startswith("raio-") else {0, 255}
        ok(n, (len(img[0]), len(img)) == (w * q, h) and (a <= certo) and len({str(k) for k in quadros}) == q, f"{q} quadro(s) de {w}x{h}, {len({c[:3] for l in img for c in l if c})} cores")

    # ---- praia.json
    inteiro = lambda v: isinstance(v, int) or isinstance(v, list) and all(isinstance(i, int) for i in v)
    ok("json: chaves conhecidas, sem do_fundo nem corte", all(set(c) <= CHAVES for c in C) and list(J) == list(velho))
    ok("json: medidas inteiras", all(inteiro(c[k]) for c in C for k in c if k not in ("peca", "vira", "px_por_segundo")) and all(inteiro(J[k]) for k in J if k != "camadas"))
    ok("json: cenário, câmeras e linha da água de antes", all(J[k] == velho[k] for k in J if k != "camadas"))
    lugar = lambda D: {c["peca"]: (c["xy"], c.get("fps"), c.get("quadros"), c.get("largura"), c.get("volta"), c.get("repete")) for c in D["camadas"] if not c.get("do_fundo")}
    novo, antigo = lugar(J), lugar(velho); ok("json: as peças de antes no mesmo lugar e no mesmo ritmo", all(novo[n] == v for n, v in antigo.items()), f"{len(antigo)} peças")
    ok("json: toda peça existe e toda folha é usada", {c["peca"] for c in C} == set(MEDIDAS))
    ok("json: a largura do quadro bate com a folha", all(2 * c["largura"] == MEDIDAS[c["peca"]][0] and set(c["quadros"]) == set(range(MEDIDAS[c["peca"]][2])) for c in C if "fps" in c))
    ok("nomes só com minúsculas, número e hífen", all(re.fullmatch(r"[a-z0-9-]+", n) for n in MEDIDAS))
    ordem = [c["peca"] for c in C]; ok("a areia fica na frente dos raios, do recife e da espuma", ordem.index("areia") > max(i for i, n in enumerate(ordem) if n.startswith("raio-") or n in ("cardume-da-praia", "capim-do-recife", "espuma")))
    ok("nado sem espelhar no jogo: velocidade positiva", all(c.get("px_por_segundo", 0) >= 0 for c in C))

    # ---- a cena
    for t in (0, 3.3, 47, 200): ok(f"sem fresta em t={t}", all(c and c[3] == 255 for l in cenario(t) for c in l))
    F = I["nuvens-do-horizonte"]; dentro = max(salto(coluna(F, x), coluna(F, x + 1)) for x in range(479)); beira = salto(coluna(F, 479), coluna(F, 0))
    ok("faixa de nuvens emenda nela mesma", beira <= dentro, f"emenda {beira:.1f}; por dentro, até {dentro:.1f}")
    nova, velha = I["areia"], abrir(f"{ANTES}/areia.png"); alto = lambda img, x: next(y for y, l in enumerate(img) if l[x])
    dif = [alto(nova, X) - 2 * alto(velha, X // 2) for X in range(248) if not 7 <= X // 2 <= 16]     # de 7 a 16 a antiga tem o capim
    ok("linha de cima da areia igual à antiga, com folga de 1 px da imagem", max(map(abs, dif)) <= 1, f"diferença de {min(dif)} a {max(dif)}, até onde começa a alga do barranco")
    ok("areia cheia: sem buraco debaixo da linha de cima", all(all(l[X] for l in nova[topo_da_imagem(X) - 2 * AREIA_Y:]) for X in range(360) if topo_da_imagem(X) < 800))
    H = I["ceu-e-mar"]; ok("horizonte e linha da água no lugar", len({c for c in H[2 * HORIZONTE]}) == 1 and all(c[:3] == hx("#63bde0") for c in H[2 * AGUA]) and all(c[:3] != hx("#63bde0") for c in H[2 * AGUA - 1]), f"y={HORIZONTE} e y={AGUA}")
    ok("alto do céu na cor que o jogo pinta acima do cenário", all(c[:3] == hx("#7cc4e0") for c in H[0]))
    folha_ = lambda n, i: recorte(I[n], i * MEDIDAS[n][0], 0, MEDIDAS[n][0], MEDIDAS[n][1])
    E_ = [folha_("espuma", i) for i in range(4)]; ok("espuma: a crista clara encosta na linha da água em todos os quadros", all(all(q[6]) and all(q[5]) for q in E_))
    c = next(c for c in C if c["peca"] == "cardume-da-praia"); xs = [i for q in range(4) for l in folha_("cardume-da-praia", q) for i, p in enumerate(l) if p]
    some = all(2 * c["desde"] + i < 2 * L and 2 * c["xy"][1] + y >= topo_da_imagem(2 * c["desde"] + i) for q in range(4) for y, l in enumerate(folha_("cardume-da-praia", q)) for i, p in enumerate(l) if p)
    ok("cardume: some atrás da areia e fora da tela ao dar a volta", some and c["desde"] + c["volta"] + min(xs) / 2 >= L, f"de x={c['desde']} a x={c['desde'] + c['volta']}")
    for n in ("raio-fino", "raio-largo"):
        r = I[n]; ini = [min(i for i, p in enumerate(l) if p) for l in r[:140]]; ok(f"{n}: desce para a direita, 1 px a cada 4 linhas", all(b == y // 4 for y, b in enumerate(ini)) and {p[:3] for l in r for p in l if p} == {(232, 250, 236)})

    # ---- o mergulhador
    def pontos(i, xy): return [(2 * xy[0] + x, 2 * xy[1] + y) for y, l in enumerate(pose(i)) for x, p in enumerate(l) if p]
    for nome, i, xy in (("de pé 0", 0, ENTRA["parado_xy"]), ("de pé 1", 1, ENTRA["parado_xy"]), ("agacha", 2, ENTRA["caminho_xy"][0])):
        p = pontos(i, xy); base = max(y for _, y in p); pe = [x for x, y in p if y == base]; a = {topo_da_imagem(x) for x in pe}
        ok(f"pés na areia, {nome}", all(0 <= base + 1 - y <= 2 for y in a), f"o pé acaba em y={base} e a areia começa em y={sorted(a)}, em px da imagem")
    for i in range(3, 7):
        base = max(y for _, y in pontos(i + 2, ENTRA["caminho_xy"][i])); ok(f"respingo na linha da água, {ENTRA['nomes'][i]}", 0 <= base + 1 - 2 * AGUA <= 2, f"acaba em y={base}, a água começa em y={2 * AGUA}")
    parado = set(pontos(0, ENTRA["parado_xy"])); ok("mergulhador abaixo do menu em 9:16", min(y for _, y in parado) / 2 - 40 > 192, f"topo em y={min(y for _, y in parado) / 2 - 40:.0f}, menu até 192")
    copa = {(x - 6, y + 482) for q in range(3) for y, l in enumerate(folha_("coqueiro", q)) for x, p in enumerate(l) if p}; ok("mergulhador longe do coqueiro", not copa & parado)
    ok("coqueiro inteiro na tela em 9:16 e 9:20", min(x for x, _ in copa) >= 2 * J["camera_9x20"][0], f"começa em x={min(x for x, _ in copa)}, em px da imagem, e a câmera de 9:20 em x={2 * J['camera_9x20'][0]}")
    ok("céu do menu só com nuvens", all(2 * c["xy"][1] >= 2 * 230 for c in C if c["peca"] != "ceu-e-mar" and not c["peca"].startswith("nuvem-")), "de y=60 a y=230 só há nuvem solta")
    ok("praia-cenario.png é a cena de t=0", abrir(f"{AQUI}/praia-cenario.png") == cenario(0))
    soma = lambda: {f: hashlib.sha256(open(f"{PECAS}/{f}", "rb").read()).hexdigest() for f in sorted(os.listdir(PECAS))}
    antes = soma(); praia.gravar(); ok("rodar de novo dá os mesmos bytes", soma() == antes)
    print("área das texturas:", sum(w * h * q for w, h, q in MEDIDAS.values()), "px"); print("tudo certo" if not falhas else f"{falhas} falhas"); return falhas


if __name__ == "__main__": sys.exit(1 if conferir() else 0)
