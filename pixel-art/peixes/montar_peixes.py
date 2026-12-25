"""Gera as folhas, o animacoes.json, as grades em texto, as pranchas e a prévia. Uso: python -X utf8 -B montar_peixes.py

No jogo, só o peixe-espada sai daqui: o passivo e o agressivo são os de passivo/ e agressivo/, a 32 px por unidade. As
folhas antigas dos dois continuam nesta pasta porque outras pranchas e prévias as usam.

Só grava nesta pasta. Os desenhos ficam em peixes.py, e o molde da página, em previa-molde.html.
"""
import base64, json, os, re, sys
from peixes import *
from tela import abrir, recorte, tela, por, misturar, sprite, gravar_grade, lista_cores, png, folha, hx, BAYER
from gerar import texto, amplia, LETRA, TINTA, PAINEL
TOPETE = os.path.join(ARTE, "protagonista", "animacoes")
TEXTOS = os.path.join(AQUI, "quadros"); os.makedirs(TEXTOS, exist_ok=True)
NADO, QUEDA, FOLHA, DADOS, TEXTO_NADO, TEXTO_QUEDA = {}, {}, {}, {}, {}, {}
for nome, f in PEIXES.items():
    cor = {**f["cor"], "W": "#ffffff clarão"}; pal = {c: hx(v.split()[0]) for c, v in cor.items()}; pal["."] = None
    a, b = grades(nome); TEXTO_NADO[nome], TEXTO_QUEDA[nome] = a, b; w, h = f["quadro"]
    for anim, gs in (("nadando", a), ("dano", b)):
        for i, g in enumerate(gs):
            usa = {c for l in g for c in l}
            gravar_grade(f"{TEXTOS}/{nome}-{anim}-{i}.txt", f"{nome}, {anim}, quadro {i}, {w}x{h}, luz de cima à esquerda", [(c, cor[c]) for c in cor if c in usa], g)
    NADO[nome], QUEDA[nome] = ([[[pal[c] for c in l] for l in g] for g in gs] for gs in (a, b))
    FOLHA[nome] = folha(NADO[nome] + QUEDA[nome]); png(f"{AQUI}/{nome}-folha.png", FOLHA[nome])
    # "colisor_px" e "ancora_px" vêm antes de "animacoes": a leitura da Unity procura o fim do bloco em }}}.
    DADOS[nome] = {"quadro": [w, h], "colisor_px": list(f["colisor"]), "ancora_px": [w // 2, h // 2], "animacoes": {
        "nadando": {"fps": f["fps"], "repete": True, "quadros": list(range(len(a)))},
        "dano": {"fps": 10, "repete": False, "quadros": list(range(len(a), len(a) + len(b)))}}}
json.dump(DADOS, open(f"{AQUI}/animacoes.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)

# ---- cenário
TONS = [("#63bde0", "#3f9fd0", "#3590c6"), ("#2f80c2", "#2873b5", "#2266a6"), ("#205599", "#1c4d8f", "#194581"), ("#173875", "#142f66", "#102654")]
ESCURECE = (0, .12, .26, .40); MARINHO = hx("#101e46"); LIVRE = (80, 56, 56, 56)
PISO, PAREDE = abrir(f"{ARTE}/proporcao/tile-piso.png"), abrir(f"{ARTE}/proporcao/tile-parede.png")
escuro = lambda img, k: misturar(img, MARINHO, ESCURECE[k])
def agua(w, h, k):
    T = tela(w, h); a, b, c = (hx(t) for t in TONS[k])
    for y in range(h):
        for x in range(w):
            cor = a
            for t0, para in ((h // 5, b), (h * 3 // 5, c)):
                if y >= t0 + 8 or (y >= t0 and (y - t0 + .5) / 8 * 16 > BAYER[y % 4][x % 4]): cor = para
            T[y][x] = cor
    return T
def andar(k, enfeites=True):
    """Um andar em 9:16: 180 px de largura, parede de 8 px, água livre e piso de 8 px."""
    chao = LIVRE[k]; T = agua(180, chao + 8, k)
    for y in range(chao, chao + 8): T[y] = [escuro([[hx("#34345c")]], k)[0][0]] * 180
    for x in range(8, 172, 16): por(T, escuro(recorte(PISO, 0, 0, min(16, 172 - x), 8), k), x, chao)
    if enfeites:
        for img, x in ((sprite("alga"), 18), (sprite("coral"), 146)): por(T, escuro(img, k), x, chao - len(img))
    for y in range(0, chao + 8, 16):
        p = escuro(PAREDE, k); por(T, p, 0, y); por(T, [l[::-1] for l in p], 172, y)
    return T
info = json.load(open(f"{TOPETE}/animacoes.json", encoding="utf-8"))["mergulhador"]
FT, FACA = abrir(f"{TOPETE}/topete-folha.png"), abrir(f"{TOPETE}/faca.png")
def topete(anim, i):
    """Quadro da Topete com a faca por trás da mão, em 72x40, com o colisor no centro."""
    a = info["animacoes"][anim]; T = tela(72, 40); f = a["faca_px"][i]
    if f: por(T, FACA, 36 + f[0] - 8, 20 - f[1] - 4)
    por(T, recorte(FT, a["quadros"][i] * 48, 0, 48, 40), 12, 0); return T
espelho = lambda q: [l[::-1] for l in q]
def centro(T, q, x, y, lado=1): por(T, q if lado > 0 else espelho(q), x - len(q[0]) // 2, y - len(q) // 2)

# ---- pranchas
def prancha():
    # cada casa cabe o maior quadro com folga; duas linhas (nado e derrota) por peixe
    E = 6; W = max(f["quadro"][0] for f in PEIXES.values()) + 2; H = max(f["quadro"][1] for f in PEIXES.values()) + 10
    larg = 6 * W * E + 24; bloco = 2 * H * E + 50
    T = tela(larg, 2 * len(PEIXES) * bloco + 12, PAINEL); verde = hx("#a6dc6a"); r = 0
    for nome in PEIXES:
        for rot, qs, fps in (("NADANDO", NADO[nome], PEIXES[nome]["fps"]), ("DERROTA", QUEDA[nome], 10)):
            y = 12 + r * bloco; r += 1
            texto(T, 12, y, f"{nome.upper().replace('-', ' ')}  {rot}  {fps} FPS", hx("#ffb84d"), 5)
            for i, q in enumerate(qs):
                for faixa in (0, 1):
                    c = tela(W, H, hx(TONS[0][1])); centro(c, q, W // 2, H // 2); px, py = 12 + i * W * E, y + 34 + faixa * H * E
                    for j, l in enumerate(amplia(c, E)): T[py + j][px:px + W * E] = l
                    for j in range(H * E): T[py + j][px] = PAINEL
                    if faixa:
                        _, _, cw, ch = PEIXES[nome]["colisor"]; a, b = px + int((W - cw) * E / 2), py + int((H - ch) * E / 2)
                        for e in (0, 1):
                            for k in range(cw * E): T[b + e][a + k] = T[b + ch * E - 1 - e][a + k] = verde
                            for k in range(ch * E): T[b + k][a + e] = T[b + k][a + cw * E - 1 - e] = verde
    png(f"{AQUI}/quadros.png", T)
def andares():
    """A fase em 9:16 (180x320): 40 px de HUD, andar 1 com 80 px livres e os outros com 56."""
    T = tela(180, 320, hx(TONS[0][0])); topo = 40; P, A = NADO["peixe-passivo"], NADO["peixe-agressivo"]
    for y in range(0, 48, 16): por(T, recorte(PAREDE, 0, 0, 8, min(16, 40 - y)), 0, y); por(T, espelho(recorte(PAREDE, 0, 0, 8, min(16, 40 - y))), 172, y)
    texto(T, 84, 18, "HUD", hx("#1b1a33"))
    # (peixe, quadro, x do centro, altura do centro acima do piso, lado)
    POR_ANDAR = [([("nadando", 0, 60, 10, 1)], [(P, 1, 128, 14, -1), (A, 3, 40, 60, 1), (P, 4, 112, 48, 1)]),
                 ([("nadando", 3, 96, 10, -1)], [(A, 4, 48, 16, 1), (P, 2, 130, 18, -1), (P, 5, 78, 44, 1)]),
                 ([("parado", 0, 40, 10, 1)], [(A, 0, 130, 28, -1), (P, 3, 88, 44, -1)]),
                 ([("ataque", 1, 50, 10, 1)], [(QUEDA["peixe-agressivo"], 2, 92, 24, -1), (P, 0, 128, 14, -1), (A, 2, 130, 42, -1)])]
    for k, (ela, peixes) in enumerate(POR_ANDAR):
        por(T, andar(k), 0, topo); chao = topo + LIVRE[k]
        for q, i, x, alt, lado in peixes: centro(T, q[i], x, chao - alt, lado)
        for anim, i, x, alt, lado in ela: centro(T, topete(anim, i), x, chao - alt, lado)
        topo += LIVRE[k] + 8
    S = tela(180 * 4 + 180 + 36, 320 * 4 + 24, PAINEL); por(S, amplia(T, 4), 12, 12); por(S, T, 744, 12)
    texto(S, 744, 340, "TAMANHO REAL", TINTA, 2); png(f"{AQUI}/andares.png", S)
prancha(); andares()

# ---- prévia
def dados(img):
    caminho = f"{AQUI}/.tmp.png"; png(caminho, img); b = open(caminho, "rb").read(); os.remove(caminho)
    return "data:image/png;base64," + base64.b64encode(b).decode()
IMAGENS = {"topete": FT, "faca": FACA, **FOLHA}
for k in range(4): IMAGENS[f"cena{k + 1}"] = andar(k); IMAGENS[f"mar{k + 1}"] = agua(44, 36, k)
pagina = open(f"{AQUI}/previa-molde.html", encoding="utf-8").read()
for marca, v in (("IMAGENS", {k: dados(v) for k, v in IMAGENS.items()}), ("PEIXES", DADOS), ("TOPETE", info), ("LIVRE", LIVRE)):
    assert f"/*{marca}*/{{}}" in pagina; pagina = pagina.replace(f"/*{marca}*/{{}}", json.dumps(v))
open(f"{AQUI}/previa.html", "w", encoding="utf-8", newline="\n").write(pagina)

# ---- conferência
def conferir():
    ok = lambda nome, v, extra="": print("ok   " if v else "FALHA", nome, extra)
    def caixa_de(q):
        ys = [y for y, l in enumerate(q) if any(c not in (None, ".") for c in l)]; xs = [x for l in q for x, c in enumerate(l) if c not in (None, ".")]
        return min(xs), min(ys), max(xs), max(ys)
    compacto = re.sub(r"\s", "", open(f"{AQUI}/animacoes.json", encoding="utf-8").read())
    for nome, f in PEIXES.items():
        g = TEXTO_NADO[nome][0]; x0, y0, x1, y1 = caixa_de(g)
        if f["aprovado"]:                                    # o peixe-espada nasceu aqui, sem amostra em proporcao/
            alvo = open(f"{ARTE}/proporcao/{f['aprovado']}.txt", encoding="utf-8").read().split("grade:\n")[1].split()
            ok(f"{nome}: nado 0 é a pose aprovada", [l[x0:x1 + 1] for l in g[y0:y1 + 1]] == alvo)
        w, h = f["quadro"]; cx, cy, cw, ch = f["colisor"]
        ok(f"{nome}: colisor no centro", cx + cw / 2 == w / 2 and cy + ch / 2 == h / 2, f"{cw}x{ch} em {cx},{cy}, quadro {w}x{h}")
        ok(f"{nome}: até 16 cores", len(lista_cores(FOLHA[nome])) <= 16, str(len(lista_cores(FOLHA[nome]))))
        # as mesmas expressões de MontarAnimacoes.cs
        bloco = re.search(rf'"{nome}":{{"quadro".*?}}}}}}', compacto).group(0)
        lido = re.findall(r'"(\w+)":\{"fps":(\d+),"repete":(true|false),"quadros":\[([\d,]+)\](?:,"faca_px":\[(.*?)\])?\}', bloco)
        ok(f"{nome}: leitura da Unity", [l[0] for l in lido] == ["nadando", "dano"], str([l[:4] for l in lido]))
        todos = NADO[nome] + QUEDA[nome]
        for i, q in enumerate(todos):
            x0, y0, x1, y1 = caixa_de(q); dentro = sum(bool(q[y][x]) for y in range(int(cy + .5), int(cy + .5) + ch) for x in range(int(cx + .5), int(cx + .5) + cw))
            ok(f"{nome}-{i}: folga da borda", min(x0, y0, w - 1 - x1, h - 1 - y1) >= 1, f"x {x0}-{x1}, y {y0}-{y1}, colisor cheio {100 * dentro // (cw * ch)}%")
        n = NADO[nome]; muda = [sum(a != b for l, m in zip(n[i], n[(i + 1) % 6]) for a, b in zip(l, m)) for i in range(6)]
        print("      pixels que mudam de um quadro ao outro, com a volta do laço no fim:", muda)
        if nome == "peixe-agressivo": d = [sum(l.count("w") for l in g) for g in TEXTO_NADO[nome]]; ok("dentes em todos os quadros", min(d) >= d[0], str(d))
conferir()
