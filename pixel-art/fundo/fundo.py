"""Gera as peças do fundo vivo (DIVE-56), as pranchas da amostra e a prévia. Uso: python -X utf8 -B fundo.py

Grava as peças, as grades e o fundo.json em pecas/, a prévia aqui e as pranchas em amostra/sprint-6. Não grava em
Assets/: quem leva as peças para lá é o ferramentas/cenario.py, e o MontarFundo.cs lê o fundo.json.
"""
import base64, json, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI)
for p in ("protagonista", "icones"): sys.path.insert(0, os.path.join(ARTE, p))
sys.path.insert(0, AQUI)
from cenas import CENAS, CORES, ALTURA, L
from enfeites import PECAS, raio, ALTO_DO_RAIO, ACIMA
from tela import abrir, recorte, tela, por, misturar, sprite, gravar_grade, lista_cores, png, folha, hx, ler, cores
from gerar import texto, amplia, caixa, LETRA, TINTA, PAINEL, APAGADO
LETRA["Ç"] = "34432"
SAIDA = os.path.join(AQUI, "pecas"); os.makedirs(SAIDA, exist_ok=True)
AMOSTRA = os.path.join(ARTE, "amostra", "sprint-6"); os.makedirs(AMOSTRA, exist_ok=True)
CENARIO = os.path.join(os.path.dirname(ARTE), "Assets", "Sprites", "Cenario")       # só leitura
espelho = lambda q: [l[::-1] for l in q]

# ---- peças
def gravar(nome, titulo, paleta, grade):
    usa = {c for l in grade for c in l}; caminho = f"{SAIDA}/{nome}.txt"
    gravar_grade(caminho, f"{titulo}, {len(grade[0])}x{len(grade)}", [(s, v) for s, v in paleta.items() if s in usa], grade)
    img = cores(*ler(caminho)); png(f"{SAIDA}/{nome}.png", img); return img
FIXO = [gravar(n, f"{n}, andar {k + 1}, luz de cima à esquerda", CORES[k], ["".join(l) for l in f()]) for k, (n, f) in enumerate(CENAS)]
ANIMA, DADOS = {}, {}
for nome, andar, fps, ordem, pal, qs in PECAS:
    w, h = len(qs[0][0]), len(qs[0]); f = gravar(nome, f"{nome}, andar {andar}, {len(qs)} quadros de {w}x{h}", pal, ["".join(q[y] for q in qs) for y in range(h)])
    ANIMA[nome] = [recorte(f, i * w, 0, w, h) for i in range(len(qs))]
    DADOS[nome] = {"andar": andar, "quadro": [w, h], "fps": fps, "quadros": ordem}
RAIO = {"raio-fino": raio(8), "raio-largo": raio(16)}
for n, img in RAIO.items(): png(f"{SAIDA}/{n}.png", img)

# ---- montagem: x e y contam do canto do cenário do andar (240 px de largura). atraso em quadros
TOPO = [40, 128, 192, 256]; LIVRE = [80, 56, 56, 56]; DX = (L - 176) // 2
ENFEITES = [  # peça, andar, x da esquerda, y da base (ou do topo, nas raízes), atraso, espelhado
    ("planta-recife", 1, 108, 80, 0, 0), ("planta-recife", 1, 119, 84, 2, 1), ("planta-recife", 1, 141, 80, 1, 0),
    ("planta-ruinas", 2, 87, 57, 0, 0), ("planta-ruinas", 2, 151, 57, 2, 1), ("planta-ruinas", 2, 40, 58, 1, 0),
    ("planta-caverna", 3, 62, 0, 0, 0), ("planta-caverna", 3, 112, 0, 2, 1), ("planta-caverna", 3, 148, 0, 1, 0),
    ("cristal", 3, 52, 57, 0, 0), ("cristal", 3, 164, 57, 2, 1),
    ("fumaca", 4, 181, 25, 0, 0), ("fumaca", 4, 192, 37, 2, 1), ("planta-abismo", 4, 38, 57, 1, 0), ("planta-abismo", 4, 157, 57, 0, 1),
]
# cardume, andar, x de partida, y do topo, px por segundo (sinal = lado), subida e descida em px
CARDUMES = [("cardume-recife", 1, 96, 24, 8, 2), ("cardume-recife", 1, 150, 8, -6, 1), ("cardume-ruinas", 2, 120, 8, -7, 2),
            ("cardume-caverna", 3, 116, 24, 5, 1), ("cardume-abismo", 4, 128, 8, -4, 2)]
RAIOS = [("raio-fino", 54), ("raio-largo", 102), ("raio-fino", 152)]        # x da esquerda
DADOS["montagem"] = {"enfeites": ENFEITES, "cardumes": CARDUMES, "raios": RAIOS, "topo_dos_andares": TOPO}
json.dump(DADOS, open(f"{SAIDA}/fundo.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
def quadro(nome, n): d = DADOS[nome]["quadros"]; return ANIMA[nome][d[n % len(d)]]
def enfeite(T, dx, dy, n=0):
    for nome, k, x, y, atraso, vira in ENFEITES:
        q = quadro(nome, n + atraso); q = espelho(q) if vira else q
        por(T, q, dx + x, dy + TOPO[k - 1] + (y if nome == "planta-caverna" else y - len(q)))

def fundo_novo(W, H, peixinhos=True, n=0):
    T = tela(W, H, hx(CORES[0]["a"].split()[0])); dx, dy = (W - L) // 2, (H - 320) // 2
    for k in range(4): por(T, FIXO[k], dx, dy + TOPO[k])
    enfeite(T, dx, dy, n)
    if peixinhos:
        for i, (nome, k, x, y, vel, _) in enumerate(CARDUMES):
            q = quadro(nome, n + i); por(T, q if vel > 0 else espelho(q), dx + x, dy + TOPO[k - 1] + y)
    for nome, x in RAIOS: por(T, RAIO[nome], dx + x, dy - ACIMA)
    return T

# ---- o que fica na frente: paredes, piso, plantas do piso e personagens, como no jogo
PISO, PAREDE = abrir(f"{ARTE}/proporcao/tile-piso.png"), abrir(f"{ARTE}/proporcao/tile-parede.png"); ROCHA = abrir(f"{ARTE}/cenario/antes/base-rocha.png")
MARINHO, ESCURECE = hx("#101e46"), (0, .12, .26, .40)
escuro = lambda img, k: misturar(img, MARINHO, ESCURECE[k])
TOP = os.path.join(ARTE, "protagonista", "animacoes"); INFO = json.load(open(f"{TOP}/animacoes.json", encoding="utf-8"))["mergulhador"]
FT, FACA = abrir(f"{TOP}/topete-folha.png"), abrir(f"{TOP}/faca.png")
FP = {n: abrir(f"{ARTE}/peixes/{n}-folha.png") for n in ("peixe-passivo", "peixe-agressivo")}
QP = {n: json.load(open(f"{ARTE}/peixes/animacoes.json", encoding="utf-8"))[n]["quadro"] for n in FP}
PEROLA = sprite("perola")
def topete(anim, i):
    a = INFO["animacoes"][anim]; T = tela(72, 40); f = a["faca_px"][i]
    if f: por(T, FACA, 36 + f[0] - 8, 20 - f[1] - 4)
    por(T, recorte(FT, a["quadros"][i] * 48, 0, 48, 40), 12, 0); return T
def peixe(nome, i): w, h = QP[nome]; return recorte(FP[nome], i * w, 0, w, h)
def moldura(T):
    W, H = len(T[0]), len(T); ox, oy = (W - 176) // 2, (H - 320) // 2
    for y in range(H):
        k = max(0, min(3, (y - oy - 64) // 64)); l = escuro([PAREDE[(y - oy) % 16]], k)[0]
        for i, c in enumerate(l):
            if c:
                for x in (ox - 2 + i, W - 1 - (ox - 2 + i)):
                    if 0 <= x < W: T[y][x] = c
    for k in range(4):
        y0 = oy + TOPO[k] + LIVRE[k]; p = escuro(PISO, k)
        for y in range(8):
            for x in range(ox + 5, W - ox - 5):
                if p[y][(x - ox) % 16]: T[y0 + y][x] = p[y][(x - ox) % 16]
    for y in range(oy + 320, H):
        for x in range(W): T[y][x] = ROCHA[y - oy - 320][(x - ox) % 16]
    for img, x, k in (("alga", 9, 1), ("coral", 150, 2), ("alga", 12, 3), ("coral", 112, 4), ("alga", 158, 4)):
        g = escuro(sprite(img), k - 1); por(T, g, ox + x, oy + TOPO[k - 1] + LIVRE[k - 1] - len(g))
P, A = "peixe-passivo", "peixe-agressivo"
CENA = [  # (desenho, x do centro na fase, altura do centro acima do piso, lado)
    [(("parado", 0), 34, 10, 1), ((P, 1), 122, 14, -1), ((A, 3), 60, 58, 1), ("perola", 92, 4, 1), ("perola", 152, 4, 1)],
    [(("nadando", 3), 96, 10, -1), ((A, 4), 42, 16, 1), ((P, 2), 138, 44, -1), ("perola", 66, 4, 1)],
    [(("nadando", 1), 46, 10, 1), ((A, 0), 136, 18, -1), ((P, 3), 92, 42, -1), ("perola", 112, 4, 1)],
    [(("ataque", 1), 46, 10, 1), ((P, 0), 100, 14, -1), ((A, 2), 134, 40, -1), ((A, 4), 46, 42, 1), ("perola", 146, 4, 1)]]
def personagens(T):
    ox, oy = (len(T[0]) - 176) // 2, (len(T) - 320) // 2
    for k, itens in enumerate(CENA):
        for d, x, alt, lado in itens:
            q = PEROLA if d == "perola" else peixe(*d) if d[0] in FP else topete(*d); q = q if lado > 0 else espelho(q)
            por(T, q, ox + x - len(q[0]) // 2, oy + TOPO[k] + LIVRE[k] - alt - len(q) // 2)
def fase(W, H, gente=True, n=0):
    T = fundo_novo(W, H, True, n); moldura(T)
    if gente: personagens(T)
    return T

# ---- pranchas
def colar(T, img, x, y):
    for j, l in enumerate(img): T[y + j][x:x + len(l)] = l
LETRA["Ó"] = LETRA["O"]
NOMES = ("RECIFE", "RUINAS", "CAVERNA", "ABISMO")
def pecas():
    E = 5; W = L * E + 48; linhas = [[] for _ in range(4)]
    for nome in ANIMA: linhas[DADOS[nome]["andar"] - 1].append(nome)
    def arruma(nomes):                                        # peças lado a lado, quebrando a linha quando falta espaço
        r, x, y, alto = [], 24, 0, 0
        for n in nomes:
            w, h = DADOS[n]["quadro"]; larg = len(ANIMA[n]) * (w * 4 + 4)
            if x + larg > W - 24: x, y, alto = 24, y + alto + 34, 0
            r.append((n, x, y)); x += larg + 24; alto = max(alto, h * 4)
        return r, y + alto + 34
    blocos = [arruma(l) for l in linhas]; alt = sum(ALTURA[k] * E + 50 + blocos[k][1] + 30 for k in range(4)) + 200 * 3 + 90
    T = tela(W, alt, PAINEL); y = 18
    for k in range(4):
        texto(T, 24, y, f"ANDAR {k + 1}  {NOMES[k]}  240 X {ALTURA[k]}", hx("#ffb84d"), 5); y += 34
        colar(T, amplia(FIXO[k], E), 24, y); y += ALTURA[k] * E + 16
        for n, x, dy in blocos[k][0]:
            w, h = DADOS[n]["quadro"]; texto(T, x, y + dy, f"{n.upper().replace('-', ' ')} {w} X {h}  {DADOS[n]['fps']} FPS", TINTA, 2)
            for i, q in enumerate(ANIMA[n]):
                c = tela(w, h, hx(CORES[k]["b"].split()[0])); por(c, q, 0, 0); colar(T, amplia(c, 4), x + i * (w * 4 + 4), y + dy + 16)
        y += blocos[k][1] + 30
    texto(T, 24, y, "RAIOS DE LUZ  58 X 200 E 66 X 200", hx("#ffb84d"), 5); y += 34
    for i, n in enumerate(RAIO):
        c = tela(len(RAIO[n][0]), 200, hx("#63bde0")); por(c, RAIO[n], 0, 0); colar(T, amplia(c, 3), 24 + i * 230, y)
    for i, l in enumerate(("TOPO  80 PX ACIMA DA FASE", "COBRE ATE 9 POR 24", "A FORÇA CAI EM PONTILHADO", "E SOME ANTES DO PISO DO ANDAR 1")): texto(T, 500, y + 20 + i * 30, l, TINTA, 4)
    png(f"{AMOSTRA}/DIVE-56-pecas.png", T)

# ---- prévia
def dados(img):
    t = f"{AQUI}/.tmp.png"; png(t, img); b = open(t, "rb").read(); os.remove(t)
    return "data:image/png;base64," + base64.b64encode(b).decode()
def previa():
    W, H = 240, 480; F = tela(W, H); M = tela(W, H); dy = 80             # moldura sobre fundo vazio, 80 px de sobra em cada ponta
    for y in range(H):
        for x in range(W): F[y][x] = hx("#63bde0")
    for k in range(4): por(F, FIXO[k], 0, dy + TOPO[k])
    moldura(M)
    imgs = {"fixo": F, "moldura": M, "topete": FT, "faca": FACA, "perola": PEROLA, **FP, **RAIO, **{n: folha(q) for n, q in ANIMA.items()}}
    peixes = json.load(open(f"{ARTE}/peixes/animacoes.json", encoding="utf-8"))
    pag = open(f"{AQUI}/previa-molde.html", encoding="utf-8").read()
    for marca, v in (("IMAGENS", {k: dados(v) for k, v in imgs.items()}), ("FUNDO", DADOS), ("PEIXES", peixes), ("TOPETE", INFO)):
        assert f"/*{marca}*/{{}}" in pag, marca; pag = pag.replace(f"/*{marca}*/{{}}", json.dumps(v))
    open(f"{AQUI}/previa.html", "w", encoding="utf-8", newline="\n").write(pag)

if __name__ == "__main__":
    png(f"{AMOSTRA}/DIVE-56-fase-9x16.png", fase(180, 320), 6)
    png(f"{AMOSTRA}/DIVE-56-fase-9x20.png", fase(176, 391), 5)
    png(f"{AMOSTRA}/DIVE-56-fase-9x24.png", fase(176, 469), 4)
    pecas()
    if os.path.exists(f"{AQUI}/previa-molde.html"): previa()
    area = sum(len(f) * len(f[0]) for f in FIXO) + sum(len(q) * len(q[0]) * len(q[0][0]) for q in ANIMA.values()) + sum(len(r) * len(r[0]) for r in RAIO.values())
    print("área das texturas:", area, "px, cabe em 512x512 =", 512 * 512)
    for n in DADOS:
        if n != "montagem": print(n, DADOS[n], len(lista_cores(sum(ANIMA[n], []))), "cores")
