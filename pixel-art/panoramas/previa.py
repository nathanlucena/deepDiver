"""Gera as pranchas em previa/: panorama-N.png, descida.png e pecas.png. Uso: python -X utf8 -B previa.py

Lê pecas/ (rode o montar.py antes), as peças do cenário e as folhas dos personagens. Tudo a 32 px por unidade.
"""
import json, os, sys, unicodedata
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI); SPRITES = os.path.join(os.path.dirname(ARTE), "Assets", "Sprites")
sys.path[:0] = [os.path.join(ARTE, p) for p in ("protagonista", "icones", "ferramentas")]
from tela import abrir, recorte, tela, por, png, hx
from gerar import texto, amplia, TINTA, PAINEL
PECAS, SAIDA = f"{AQUI}/pecas", f"{AQUI}/previa"
OURO = hx("#ffb84d"); espelho = lambda q: [l[::-1] for l in q]
SINAL = {"\u0301": "24", "\u0300": "42", "\u0302": "25", "\u0303": "36"}


def legenda(T, x, y, t, cor=TINTA, e=3):
    """texto() com acento e cedilha, desenhados em volta da letra 3x5."""
    for c in t.upper():
        b = unicodedata.normalize("NFD", c); texto(T, x, y, b[0] if b[0].isalnum() else " ", cor, e)
        for j, d in [(j - 3, int(d)) for j, d in enumerate(SINAL.get(b[1:], ""))] + ([(5, 2)] if b[1:] == "\u0327" else []):
            for i in range(3):
                if d >> (2 - i) & 1:
                    for k in range(e): T[y + j * e + k][x + i * e:x + i * e + e] = [cor] * e
        x += 4 * e


# ---- o fundo, montado como o jogo monta: fatias, enfeites, cardumes e raios
DADOS = json.load(open(f"{PECAS}/panoramas.json", encoding="utf-8")); LARG = 480
FATIA = {int(f[4:6]): abrir(f"{PECAS}/{f}") for f in sorted(os.listdir(PECAS)) if f.startswith("mar-")}
FOLHA = {n: abrir(f"{PECAS}/{n}.png") for n in DADOS if n != "montagem"}; RAIO = {n: abrir(f"{PECAS}/{n}.png") for n in ("raio-fino", "raio-largo")}


def quadro(nome, n):
    d = DADOS[nome]; w, h = d["quadro"]; return recorte(FOLHA[nome], d["quadros"][n % len(d["quadros"])] * w, 0, w, h)


def molde(k):
    """Depois do 16, a sequência volta ao andar 5: a primeira volta vem espelhada, a seguinte não, e assim por diante."""
    n = max(FATIA); return (k, False) if k <= n else ((k - 5) % (n - 4) + 5, (k - 5) // (n - 4) % 2 == 1)


def andar(T, k, x0, base, n=0, luz=True):
    """O fundo do andar k, com a base da fatia na linha base. n: tempo, em quadros."""
    k, virado = molde(k); f = FATIA[k]; topo = base - len(f); por(T, espelho(f) if virado else f, x0, topo)
    def peca(q, x, y, vira): por(T, espelho(q) if vira != virado else q, x0 + (LARG - x - len(q[0]) if virado else x), topo + y)
    for nome, a, x, y, atraso, vira in DADOS["montagem"]["enfeites"]:
        if a == k: peca(quadro(nome, n + atraso), x, y, bool(vira))
    for i, (nome, a, x, y, vel, _) in enumerate(DADOS["montagem"]["cardumes"]):
        if a == k: peca(quadro(nome, n + i), x, y, vel < 0)
    if k == 1 and luz:                                       # no jogo, a força dos raios é multiplicada por 0,6
        for nome, x in DADOS["montagem"]["raios"]: por(T, [[c and c[:3] + (round(c[3] * .6),) for c in l] for l in RAIO[nome]], x0 + x, topo - 240)


# ---- a fase em 9:20: 352x782 px, com 4 andares na tela
W, H, SOBE = 352, 782, 70
BASE = [SOBE + v for v in (256, 384, 512, 640)]
ESCURECE, MARINHO, VEU = (0, .12, .26, .40), hx("#101e46"), hx("#060a1c")
CENARIO = {n: abrir(f"{ARTE}/cenario/{n}.png") for n in ("tile-piso", "tile-parede", "base-rocha", "coral", "alga-balanco")}
PISO, PAREDE = [recorte(CENARIO["tile-piso"], i * 32, 0, 32, 16) for i in range(3)], [recorte(CENARIO["tile-parede"], i * 16, 0, 16, 32) for i in range(3)]
BICHOS, SOLTO = {}, {}
for pasta in ("mergulhador/base/jogo", "peixes/passivo", "peixes/agressivo", "peixes/espada", "peixes/baiacu", "peixes/enguia", "peixes/tubarao", "peixes/alga-que-puxa"):
    BICHOS.update(json.load(open(f"{ARTE}/{pasta}/animacoes.json", encoding="utf-8")))


def bicho(nome, anim, i):
    f = SOLTO.setdefault(nome, abrir(f"{SPRITES}/Personagens/{nome}.png")); d = BICHOS[nome]; w, h = d["quadro"]; n = d["animacoes"][anim]["quadros"][i]
    c = len(f[0]) // w; return recorte(f, n % c * w, n // c * h, w, h), d["ancora_px"]


def tinta(img, k):
    """Como o Tilemap do jogo: multiplica a arte pelo branco puxado para o azul-marinho."""
    t = [1 + (MARINHO[j] / 255 - 1) * ESCURECE[min(3, k)] for j in range(3)]
    return [[c and tuple(round(c[j] * t[j]) for j in range(3)) + (255,) for c in l] for l in img]


# (nome, animação, quadro, x do centro na fase, altura da âncora acima do piso, lado), em px do jogo, por andar
CENAS = {1: [("mergulhador", "parado", 0, 60, 10, 1), ("peixe-passivo", "nadando", 1, 128, 22, -1), ("peixe-agressivo", "nadando", 3, 60, 60, 1)],
         2: [("alga-que-puxa", "repouso", 0, 34, 0, 1), ("peixe-passivo", "nadando", 2, 128, 40, -1), ("peixe-espada", "nadando", 0, 104, 14, -1)],
         3: [("baiacu", "pequeno", 0, 62, 36, -1), ("enguia", "nadando", 1, 128, 14, -1)],
         4: [("tubarao", "nadando", 0, 112, 40, -1), ("peixe-agressivo", "perseguindo", 2, 40, 14, -1)],
         5: [("mergulhador", "nadando", 3, 58, 16, 1), ("peixe-passivo", "nadando", 1, 130, 22, -1), ("peixe-agressivo", "nadando", 3, 84, 40, 1)],
         6: [("peixe-espada", "nadando", 0, 60, 40, 1), ("alga-que-puxa", "repouso", 2, 140, 0, 1)],
         7: [("enguia", "nadando", 1, 60, 14, 1), ("baiacu", "pequeno", 0, 128, 34, -1)],
         8: [("tubarao", "nadando", 0, 70, 38, 1), ("peixe-agressivo", "perseguindo", 2, 140, 14, -1)],
         9: [("peixe-agressivo", "nadando", 1, 60, 26, 1), ("peixe-espada", "nadando", 2, 124, 12, -1)],
         10: [("enguia", "nadando", 0, 58, 38, 1), ("alga-que-puxa", "repouso", 1, 36, 0, 1), ("peixe-passivo", "nadando", 2, 130, 20, -1)],
         11: [("mergulhador", "nadando", 3, 124, 34, 1)],
         12: [("tubarao", "nadando", 0, 104, 34, -1), ("baiacu", "pequeno", 0, 34, 16, 1)],
         13: [("peixe-espada", "nadando", 0, 120, 14, -1), ("peixe-passivo", "nadando", 1, 44, 40, 1)],
         14: [("tubarao", "nadando", 0, 72, 34, 1), ("baiacu", "pequeno", 0, 144, 26, -1)],
         15: [("mergulhador", "nadando", 1, 60, 42, 1)],
         16: [("enguia", "nadando", 1, 120, 36, -1), ("peixe-agressivo", "nadando", 3, 44, 14, 1)],
         17: [("peixe-agressivo", "nadando", 1, 126, 20, -1), ("enguia", "nadando", 0, 56, 30, 1)],
         18: [("alga-que-puxa", "repouso", 1, 34, 0, 1), ("peixe-espada", "nadando", 0, 120, 30, -1)]}
NAVIO, BAU = abrir(f"{SPRITES}/Navio/navio.png"), abrir(f"{SPRITES}/Navio/bau.png")      # nos andares do baú, 7, 11 e 15


def fase(primeiro, gente=True, veu=0.0, n=0, navio=False):
    """A tela com os andares de primeiro a primeiro + 3. Acima deles ficam as fatias dos que já saíram, sem piso.

    veu: um valor para a tela toda ou quatro, um por andar. navio: mostra o navio e o baú no andar deles."""
    F = tela(LARG, H, hx("#63bde0")); T = tela(W, H)
    for k in range(max(1, primeiro - 2), primeiro + 4): andar(F, k, 0, BASE[0] + 128 * (k - primeiro), n)
    T = recorte(F, 64, 0, W, H); chao = BASE[3]; tom = lambda j: primeiro - 1 + j
    for i in range(24):
        y = chao - 32 * (i + 1); j = next(j for j in range(4) if y + 16 < BASE[j])
        if y > -32: por(T, tinta(PAREDE[2], tom(j)), -4, y); por(T, tinta(PAREDE[1], tom(j)), W - 12, y)
    for x in range(0, W, 32): por(T, CENARIO["base-rocha"], x, chao)
    for j in range(4):
        for i in range(11): por(T, tinta(PISO[1 if i == 0 else 2 if i == 10 else 0], tom(j)), i * 32, BASE[j] - 16)
    herois = []
    for j in range(4):
        if navio and primeiro + j in (7, 11, 15): por(T, NAVIO, 80 - 64, BASE[j] - 16 - len(NAVIO)); por(T, BAU, 324 - 64, BASE[j] - 16 - len(BAU))
        for nome, anim, i, x, alt, lado in CENAS[primeiro + j] if gente else ():
            q, (ax, ay) = bicho(nome, anim, i); w = len(q[0]); q, ax = (q, ax) if lado > 0 else (espelho(q), w - ax)
            p = (q, 2 * x - ax, BASE[j] - 16 - 2 * alt - ay)
            if nome == "mergulhador": herois.append(p)
            else: por(T, *p)
    veus = veu if isinstance(veu, tuple) else (veu,) * 4
    if any(veus): T = [[tuple(round(a + (b - a) * v) for a, b in zip(c[:3], VEU)) + (255,) for c in l] for v, l in ((veus[next((j for j in range(4) if y < BASE[j]), 3)], l) for y, l in enumerate(T))]
    for p in herois: por(T, *p)
    return T


# ---- pranchas
def panorama(numero):
    a = 4 * (numero - 1) + 1; D = sum((FATIA[k] for k in range(a, a + 4)), []); m = 24
    T = tela(2 * LARG + 2 * W + 3 * m, 2 * H + 80, PAINEL)
    legenda(T, m, 26, f"Panorama {numero}  andares {a} a {a + 3}", OURO, 5); por(T, amplia(D, 2), m, 60)
    legenda(T, 2 * m + 2 * LARG, 26, "Na fase", OURO, 5); por(T, amplia(fase(a, veu=.12 * (numero - 1), navio=numero > 2), 2), 2 * m + 2 * LARG, 60)
    png(f"{SAIDA}/panorama-{numero}.png", T)


def descida():
    """Três telas da descida, só com o que aparece entre as paredes. Do 17 em diante a sequência volta ao andar 5, espelhada."""
    m, c = 8, 12; w = W - 2 * c; T = tela(3 * 2 * w + 4 * m, 2 * H + 64, PAINEL)
    for i, (p, veu, t) in enumerate(((7, .12, "Andares 7 a 10  véu 12"), (11, .24, "Andares 11 a 14  véu 24"), (15, (.36, .36, .48, .48), "Andares 15 a 18  véu 36 e 48"))):
        x = m + i * (2 * w + m); legenda(T, x + 4, 24, t, OURO, 4); por(T, amplia([l[c:W - c] for l in fase(p, veu=veu, n=i, navio=True)], 2), x, 52)
    png(f"{SAIDA}/descida.png", T)


def pecas():
    E, m = 3, 20; x, y, alto, lugares = m, 50, 0, []
    for nome in FOLHA:
        w, h = DADOS[nome]["quadro"]; larg = len(FOLHA[nome][0]) // w * (w + 2) * E
        if x + larg > 1900: x, y, alto = m, y + alto + 34, 0
        lugares.append((nome, x, y)); x += larg + 24; alto = max(alto, h * E)
    T = tela(1920, y + alto + 20, PAINEL)
    for nome, x, y in lugares:
        w, h = DADOS[nome]["quadro"]; k = DADOS[nome]["andar"]; f = FATIA[k]; c = f[len(f) // 2][240]; legenda(T, x, y - 18, nome.replace("-", " "), TINTA, 2)
        for i in range(len(FOLHA[nome][0]) // w): q = tela(w, h, c); por(q, recorte(FOLHA[nome], i * w, 0, w, h), 0, 0); por(T, amplia(q, E), x + i * (w + 2) * E, y)
    png(f"{SAIDA}/pecas.png", T)


if __name__ == "__main__":
    os.makedirs(SAIDA, exist_ok=True)
    for i in range(1, len(FATIA) // 4 + 1): panorama(i)
    descida(); pecas()
