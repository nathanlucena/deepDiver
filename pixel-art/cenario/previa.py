"""Gera as pranchas do cenário em previa/: antes-e-depois.png, pecas.png e escuro.png. Uso: python -X utf8 -B previa.py

Só lê Assets/, fundo/pecas/ e as folhas dos inimigos. Tudo é montado a 32 px por unidade; a arte de 16 entra dobrada.
"""
import json, os, sys, unicodedata
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI); SPRITES = os.path.join(os.path.dirname(ARTE), "Assets", "Sprites")
sys.path[:0] = [os.path.join(ARTE, p) for p in ("protagonista", "icones", "ferramentas")]
from tela import abrir, recorte, tela, por, png, hx
from gerar import texto, amplia, TINTA, PAINEL
SAIDA = f"{AQUI}/previa"; os.makedirs(SAIDA, exist_ok=True)
OURO = hx("#ffb84d"); espelho = lambda q: [l[::-1] for l in q]
SINAL = {"\u0301": "24", "\u0300": "42", "\u0302": "25", "\u0303": "36"}


def legenda(T, x, y, t, cor=TINTA, e=3):
    """texto() com acento e cedilha, desenhados em volta da letra 3x5."""
    for c in t.upper():
        b = unicodedata.normalize("NFD", c); texto(T, x, y, b[0] if b[0].isalnum() else " ", cor, e)
        marcas = [(j - 3, int(d)) for j, d in enumerate(SINAL.get(b[1:], ""))] + ([(5, 2)] if b[1:] == "\u0327" else []) + ([(4, 2)] if c == "." else [])
        for j, d in marcas:
            for i in range(3):
                if d >> (2 - i) & 1:
                    for k in range(e): T[y + j * e + k][x + i * e:x + i * e + e] = [cor] * e
        x += 4 * e


# ---- peças: as duas versões na mesma escala
def folhas(pasta, dobra):
    n = {k: abrir(f"{pasta}/{k}.png") for k in ("tile-piso", "tile-parede", "base-rocha", "coral", "alga-balanco")}
    if dobra: n = {k: amplia(v, 2) for k, v in n.items()}
    q = lambda k, w, t: [recorte(n[k], i * w, 0, w, len(n[k])) for i in range(t)]
    return {"piso": q("tile-piso", 32, 3), "parede": q("tile-parede", 16, 3), "base": n["base-rocha"], "coral": n["coral"], "alga": q("alga-balanco", 16, 2)}


ANTES, DEPOIS = folhas(f"{AQUI}/antes", True), folhas(AQUI, False)
DADOS, ONDE = {}, {"mergulhador": "mergulhador/base/jogo"}
for pasta in ("mergulhador/base/jogo", "peixes/passivo", "peixes/agressivo", "peixes/espada", "peixes/baiacu", "peixes/enguia", "peixes/tubarao", "peixes/alga-que-puxa"):
    DADOS.update(json.load(open(f"{ARTE}/{pasta}/animacoes.json", encoding="utf-8")))
FOLHA = {}


def bicho(nome, anim, i):
    f = FOLHA.setdefault(nome, abrir(f"{SPRITES}/Personagens/{nome}.png")); d = DADOS[nome]; w, h = d["quadro"]; n = d["animacoes"][anim]["quadros"][i]
    c = len(f[0]) // w; return recorte(f, n % c * w, n // c * h, w, h), d["ancora_px"]


# ---- a fase em 9:20: 176x391 px do jogo, com 35 px de água em cima e 36 de rocha embaixo
LARG, ALT, SOBE = 352, 782, 70
TOPO, LIVRE = (40, 128, 192, 256), (80, 56, 56, 56)
ESCURECE, MARINHO = (0, .12, .26, .40), hx("#101e46")
BASE_DO_ANDAR = [SOBE + 2 * (t + l + 8) for t, l in zip(TOPO, LIVRE)]
ENFEITES = (("alga", 1, 9), ("coral", 2, 150), ("alga", 3, 12), ("coral", 4, 112), ("alga", 4, 158))   # MontarAndares.cs


def tinta(img, k):
    """Como o Tilemap do jogo: multiplica a arte pelo branco puxado para o azul-marinho."""
    t = [1 + (MARINHO[j] / 255 - 1) * ESCURECE[k] for j in range(3)]
    return [[c and tuple(round(c[j] * t[j]) for j in range(3)) + (255,) for c in l] for l in img]


def agua():
    F = f"{ARTE}/fundo/pecas"; info = json.load(open(f"{F}/fundo.json", encoding="utf-8")); T = tela(240, 391, hx("#63bde0")); oy = SOBE // 2
    for k, n in enumerate(("recife", "ruinas", "caverna", "abismo")): por(T, abrir(f"{F}/fundo-{n}.png"), 0, oy + TOPO[k])
    for n, k, x, y, atraso, vira in info["montagem"]["enfeites"]:
        w, h = info[n]["quadro"]; o = info[n]["quadros"]; q = recorte(abrir(f"{F}/{n}.png"), o[atraso % len(o)] * w, 0, w, h)
        por(T, espelho(q) if vira else q, x, oy + TOPO[k - 1] + (y if n == "planta-caverna" else y - h))
    for n, x in info["montagem"]["raios"]: por(T, [[c and c[:3] + (round(c[3] * .6),) for c in l] for l in abrir(f"{F}/{n}.png")], x, oy - 80)
    return amplia(recorte(T, 32, 0, 176, 391), 2)


AGUA = agua()
# (nome, animação, quadro, x do centro na fase, altura da âncora acima do piso, lado), em px do jogo, por andar
CENA = ([("mergulhador", "parado", 0, 44, 10, 1), ("peixe-passivo", "nadando", 1, 128, 22, -1), ("peixe-agressivo", "nadando", 3, 60, 58, 1), ("peixe-espada", "nadando", 0, 122, 56, -1)],
        [("mergulhador", "nadando", 1, 98, 12, -1), ("alga-que-puxa", "repouso", 0, 34, 0, 1), ("peixe-passivo", "nadando", 2, 136, 40, -1)],
        [("mergulhador", "nadando", 3, 58, 16, 1), ("baiacu", "pequeno", 0, 104, 34, -1), ("enguia", "nadando", 1, 136, 14, -1)],
        [("mergulhador", "ataque", 1, 46, 12, 1), ("tubarao", "nadando", 0, 96, 40, -1), ("peixe-agressivo", "perseguindo", 2, 88, 14, -1), ("alga-que-puxa", "repouso", 2, 143, 0, 1)])


def fase(P, gente=True, quadro=0):
    T = [list(l) for l in AGUA]; chao = BASE_DO_ANDAR[3]
    for i in range(24):
        y = chao - 32 * (i + 1); k = next(j for j in range(4) if y + 16 < BASE_DO_ANDAR[j])
        if y > -32: por(T, tinta(P["parede"][2], k), -4, y); por(T, tinta(P["parede"][1], k), LARG - 12, y)
    for x in range(0, LARG, 32): por(T, P["base"], x, chao)
    for k in range(4):
        for i in range(11): por(T, tinta(P["piso"][1 if i == 0 else 2 if i == 10 else 0], k), i * 32, BASE_DO_ANDAR[k] - 16)
    for n, k, x in ENFEITES:
        q = P["coral"] if n == "coral" else P["alga"][quadro]; por(T, tinta(q, k - 1), 2 * x, BASE_DO_ANDAR[k - 1] - 16 - len(q))
    for k, itens in enumerate(CENA if gente else ()):
        for nome, anim, i, x, alt, lado in itens:
            q, (ax, ay) = bicho(nome, anim, i); w = len(q[0]); q, ax = (q, ax) if lado > 0 else (espelho(q), w - ax)
            por(T, q, 2 * x - ax, BASE_DO_ANDAR[k] - 16 - 2 * alt - ay)
    return T


def antes_e_depois():
    E, m = 2, 24; T = tela(2 * LARG * E + 3 * m, ALT * E + 96, PAINEL)
    for i, (P, t) in enumerate(((ANTES, "Antes  16 px por unidade"), (DEPOIS, "Depois  32 px por unidade"))):
        x = m + i * (LARG * E + m); legenda(T, x, 34, t, OURO, 5); por(T, amplia(fase(P), E), x, 76)
    png(f"{SAIDA}/antes-e-depois.png", T)


def escuro():
    E, m = 2, 24; y0, y1 = BASE_DO_ANDAR[3] - 150, BASE_DO_ANDAR[3] + 34; h = (y1 - y0) * E + 56; veu = hx("#060a1c")
    T = tela(2 * LARG * E + 3 * m, 3 * h + 34, PAINEL)
    for i, (P, t) in enumerate(((ANTES, "Antes"), (DEPOIS, "Depois"))):
        f = fase(P)[y0:y1]; x = m + i * (LARG * E + m)
        for j, v in enumerate((0, .4, .8)):
            c = [[tuple(round(a + (b - a) * v) for a, b in zip(p[:3], veu)) + (255,) for p in l] for l in f]
            y = 30 + j * h; legenda(T, x, y, f"{t}  andar 4  " + (f"véu de {round(v * 100)} por cento" if v else "sem véu"), OURO, 4); por(T, amplia(c, E), x, y + 32)
    png(f"{SAIDA}/escuro.png", T)


def pecas():
    E, m = 4, 28; W = 768 + 2 * m; T = tela(2 * W, 1370, PAINEL); mar = hx("#3590c6")
    def quadro(x, y, w, h, itens):
        c = tela(w, h, mar)
        for q, a, b in itens: por(c, q, a, b)
        por(T, amplia(c, E), x, y)
    for i, (P, t) in enumerate(((ANTES, "Antes"), (DEPOIS, "Depois"))):
        x = m + i * W; legenda(T, x, 30, t, OURO, 6)
        legenda(T, x, 86, "Piso  ponta, meio 4 vezes e ponta")
        quadro(x, 110, 192, 24, [(q, j * 32, 4) for j, q in enumerate([P["piso"][1]] + [P["piso"][0]] * 4 + [P["piso"][2]])])
        legenda(T, x, 232, "Parede  face, meio e face"); q = P["parede"]
        quadro(x, 256, 88, 160, [(q[f], a, 32 * j) for f, a in ((2, 0), (0, 28), (0, 44), (1, 72)) for j in range(5)])
        quadro(x + 376, 256, 96, 160, [(P["base"], 32 * j, 0) for j in range(3)])
        legenda(T, x + 376, 232, "Base 3 vezes lado a lado")
        legenda(T, x, 962, "Coral, alga nos 2 quadros e a inimiga alga que puxa")
        quadro(x, 986, 192, 88, [(P["coral"], 8, 62), (P["alga"][0], 50, 48), (P["alga"][1], 76, 48), (bicho("alga-que-puxa", "repouso", 0)[0], 112, 8)])
    png(f"{SAIDA}/pecas.png", T)


antes_e_depois(); pecas(); escuro()
