"""Barra de oxigênio do HUD (DIVE-68), opção B, aprovada em 21/12/2026. Usa o base.py sem mudar nada dele.

Grava as peças em design/hud/pecas e as pranchas em design/amostras.
Uso: python -X utf8 -B design/hud/oxigenio.py
Medidas em px da arte (1 px = 2 dp), a partir do canto de cima da área segura.
"""
from base import *

COR.update({"oxi": "#7cc4e0", "oxiLuz": "#c8f0f5", "oxiSombra": "#4fb4e0", "verm": "#d9304a", "vermLuz": "#ff7a5c"})
# x, y, largura, altura. Bolha, trilho e cheia contam do canto da placa, e o risco, do canto do trilho.
OXI = {"placa": [2, 21, 50, 18], "bolha": [0, 1, 16, 16], "trilho": [16, 4, 33, 10], "cheia": [16, 4, 33, 10],
       "cheiaAlerta": [17, 5, 31, 8], "risco": [8, 0, 1, 10], "peixes": [123, 2, 34, 18], "alerta": .25, "pisca": .25}
# Propostas, ainda sem aprovação: a placa cresce 2 px por nível do respirador (Sprint 12), e a regra de coracoes() (Sprint 10).
RESPIRADOR, CRESCE = [100, 120, 140, 160], 2

BOLHA = """
................ .....kkkkkk..... ...kkBBBBBBkk... ..kBBiiiiiiBBk.. ..kBiwwiiiiibk.. .kBiwwwiiiiiibk. .kBiwwiiiiiiibk. .kBiwiiiiiiiibk.
.kBiiiiiiiiiibk. .kBiiiiiiiiiibk. .kbiiiiiiiiBibk. ..kbiiiiiiBBbk.. ..kbiiiiiBBibk.. ...kkbbbbbbkk... .....kkkkkk..... ................""".split()
CHEIA = {"k": "#1b1a33", "B": "#c8f0f5", "b": "#7cc4e0", "i": "#205599", "w": "#e8f4f2"}
VAZIA = {"k": "#1b1a33", "B": "#8fa3b8", "b": "#8fa3b8", "i": "#34345c", "w": "#34345c"}     # como o coração vazio
def bolha(paleta): return [[None if c == "." else hx(paleta[c]) for c in l] for l in BOLHA]

def cheia(w, h, cor, luz=None, altoDaLuz=1, sombra=None):
    T = tela(w, h, hx(COR[cor]))
    if luz: ret(T, 0, 0, w, altoDaLuz, luz)
    if sombra: ret(T, 0, h - 1, w, 1, sombra)
    return T
def trilho_alerta(w, h): T = tela(w, h, hx(COR["verm"])); ret(T, 1, 1, w - 2, h - 2, "k"); return T

def pecas(mais=0):
    """As peças do jogo. A placa e o aro são os que o HUD já tem: placa.png e combo-aro.png. mais: px a mais de largura."""
    (_, _, w, h), (_, _, a, b) = OXI["trilho"], OXI["cheiaAlerta"]
    return {"bolha-cheia": bolha(CHEIA), "bolha-vazia": bolha(VAZIA), "trilho": tela(w + mais, h, hx(COR["fundo"])),
            "trilho-alerta": trilho_alerta(w + mais, h), "cheia": cheia(w + mais, h, "oxi", "oxiLuz", 2, "oxiSombra"),
            "cheia-alerta-1": cheia(a + mais, b, "verm", "vermLuz"), "cheia-alerta-2": cheia(a + mais, b, "vermLuz"),
            "risco": tela(1, h, hx(COR["k"]))}

def coracoes(T, vidas, maxima):
    """Até 3 inteiros, como no jogo. O resto é proposta: com 4 e 5 eles se sobrepõem, e de 6 em
    diante aparece um coração e o número. A placa nunca passa de 56 px."""
    x, y = 2, 2
    if maxima > 5:
        placa(T, x, y, 56, 18); por(T, ICONE["coracao-cheio" if vidas else "coracao-vazio"], x + 1, y + 1)
        a, b = str(vidas), str(maxima); w = largura(a, 10) + 7 + largura(b, 10); i = numero(T, x + 18 + (36 - w) // 2, y + 4, a, 10, "branco")
        for j in range(10): ret(T, i + 4 - j // 2, y + 4 + j, 1, 1, "apagado")
        numero(T, i + 6, y + 4, b, 10, "apagado"); return
    p = {4: 12, 5: 9}.get(maxima, 16); placa(T, x, y, 2 + 16 + p * (maxima - 1), 18)
    for i in reversed(range(maxima)): por(T, ICONE["coracao-cheio" if i < vidas else "coracao-vazio"], x + 1 + p * i, y + 1)

def oxigenio(T, nivel, maximo=100, pisca=0):
    """nivel: atual / máxima, de 0 a 1. pisca: 0 é o momento escuro e 1 o claro, só abaixo de 25%."""
    mais = CRESCE * RESPIRADOR.index(maximo); P = pecas(mais); x, y, w, h = OXI["placa"]
    alerta, vazia = nivel < OXI["alerta"], nivel <= 0; claro = alerta and not vazia and pisca
    def peca(nome, m, n=None): por(T, [l[:n] for l in P[nome]], x + m[0], y + m[1])
    placa(T, x, y, w + mais, h); peca("bolha-vazia" if vazia else "bolha-cheia", OXI["bolha"])
    if claro: aro(T, x, y, w + mais, h, "branco")
    if alerta:                                      # trilho escuro com borda vermelha, para o vermelho aparecer
        peca("trilho-alerta", OXI["trilho"]); m = OXI["cheiaAlerta"]
        peca("cheia-alerta-2" if claro else "cheia-alerta-1", m, 0 if vazia else max(1, round((m[2] + mais) * nivel))); return
    m = OXI["trilho"]; r = OXI["risco"]; peca("trilho", m); peca("cheia", OXI["cheia"], round((m[2] + mais) * nivel))
    peca("risco", [m[0] + round((m[2] + mais) * OXI["alerta"]), m[1] + r[1]])

def hud68(vidas=3, maxima=3, peixes=8, perolas=0, nivel=1.0, maximo=100, pisca=0, combo=0, resto=1.0, fase="normal"):
    T = tela(180, 58); coracoes(T, vidas, maxima); oxigenio(T, nivel, maximo, pisca)
    x, y, w, h = OXI["peixes"]; placa(T, x, y, w, h); por(T, ICONE["peixe"], x + 1, y + 1); numero(T, x + 18, y + 4, str(peixes), 10, "branco")
    t = str(perolas); w = largura(t, 10) + 22; x = 178 - w; placa(T, x, 21, w, 18); por(T, ICONE["perola"], x + 1, 22); numero(T, x + 19, 25, t, 10, "branco")
    placa(T, 158, 2, 20, 18, "azul", "azulLuz", "azulSombra"); por(T, ICONE["pausa"], 160, 3)
    if combo >= 2: desenhar_combo(T, "A", combo, resto, fase)
    return T

if __name__ == "__main__":
    JOGO = os.path.join(ARTE, "amostra", "sprint-6"); PAINEL, TINTA, OURO = hx("#102654"), "#e8f4f2", "#ffb84d"
    T16, T20 = abrir(f"{JOGO}/DIVE-56-jogo-9x16.png"), abrir(f"{JOGO}/DIVE-56-jogo-9x20.png")
    def sobre(F, c, seguro=0): T = [l[:] for l in F]; por(T, amplia(c, 6), 0, seguro * 6); return T
    def grava(nome, T): png(f"{AMOSTRAS}/DIVE-68-{nome}.png", T); print(nome, f"{len(T[0])}x{len(T)}")
    for nome, T in pecas().items(): png(f"{AQUI}/pecas/oxigenio-{nome}.png", T); print(f"oxigenio-{nome}: {len(T[0])}x{len(T)}")
    CENA = dict(vidas=2, peixes=10, perolas=1248, combo=4, resto=.62, nivel=.7)
    grava("oxigenio-final-9x16", sobre(T16, hud68(**CENA)))

    # 9:20 com área segura de 16 px (32 dp) no topo
    T = sobre(T20, hud68(**{**CENA, "nivel": .18, "pisca": 1}), 16)
    for x in range(1080):
        for y in list(range(96)) + list(range(2328, 2400)):
            if (x + y) % 24 < 3: T[y][x] = hx("#102654" if y < 96 else TINTA)
        if x % 18 < 10:
            for y in (94, 95, 2328, 2329): T[y][x] = hx(TINTA)
    for y in range(18, 84):
        for x in range(500, 580):
            if (x - 540) ** 2 + (y - 50) ** 2 <= 1089: T[y][x] = (0, 0, 0, 255)
    grava("oxigenio-final-9x20", T)

    # pranchas: faixa do topo, em 6 px por px da arte
    AGUA = [l[::6] for l in T16[:46 * 6:6]]; H = 46 * 6
    def prancha(nome, linhas):
        P = tela(1080 + 700, 32 + len(linhas) * (H + 78), PAINEL)
        for n, (rot, est) in enumerate(linhas):
            y = 40 + n * (H + 78); texto(P, 32, y, rot, TINTA, 6)
            T = [l[:] for l in AGUA]; por(T, hud68(**{**dict(perolas=1248, peixes=10), **est}), 0, 0); por(P, amplia(T, 6), 32, y + 40)
        grava(nome, P)
    prancha("oxigenio-final-estados", [("CHEIA, 100", dict()), ("PELA METADE, 50, COM O COMBO", dict(nivel=.5, combo=4, resto=.5)),
        ("LOGO ACIMA DO LIMITE, 26, AINDA AZUL", dict(nivel=.26)),
        ("ABAIXO DE 25, PISCA MOMENTO 1, 0,25 S", dict(nivel=.2)), ("ABAIXO DE 25, PISCA MOMENTO 2, 0,25 S, ARO BRANCO", dict(nivel=.2, pisca=1)),
        ("VAZIA, SEM PISCAR, BOLHA APAGADA", dict(nivel=0, vidas=1))])
    prancha("oxigenio-propostas", [("RESPIRADOR 120: A PLACA CRESCE 2 PX", dict(maximo=120)), ("RESPIRADOR 140: MAIS 2 PX", dict(maximo=140)),
        ("RESPIRADOR 160 E 4 CORAÇÕES", dict(maximo=160, vidas=3, maxima=4)), ("160 E 5 CORAÇÕES, COMBO NO MÁXIMO", dict(maximo=160, vidas=4, maxima=5, combo=20)),
        ("160 E 10 CORAÇÕES, MOMENTO DO ACERTO", dict(maximo=160, vidas=8, maxima=10, combo=8, fase="acerto")),
        ("160 E 10 CORAÇÕES CHEIOS, ALERTA E COMBO NO FIM DO TEMPO", dict(maximo=160, vidas=10, maxima=10, combo=20, resto=.2, nivel=.2, pisca=1, perolas=99999))])

    # ---- conferência: nenhuma placa cobre outra, com as pérolas em 5 algarismos, e contraste
    pw = largura("99999", 10) + 22
    R = {"coração": (2, 2, 50, 18), "oxigênio": OXI["placa"], "peixes": OXI["peixes"], "combo": MED["A"]["combo"], "pausa": MED["A"]["pausa"], "pérolas": (178 - pw, 21, pw, 18)}
    for i, a in enumerate(R):
        for b in list(R)[:i]:
            p, q = R[a], R[b]
            if p[0] < q[0] + q[2] and q[0] < p[0] + p[2] and p[1] < q[1] + q[3] and q[1] < p[1] + p[3]: print("COBRE", a, b)
    for nome, a, b in [("azul contra o trilho vazio", "oxi", "fundo"), ("azul contra a placa", "oxi", "k"), ("vermelho contra o trilho no alerta", "verm", "k"),
        ("se o trilho não escurecesse, vermelho", "verm", "fundo"), ("vermelho claro (momento 2)", "vermLuz", "k"), ("os dois momentos entre si", "verm", "vermLuz"),
        ("borda da bolha contra a placa", "oxi", "k"), ("bolha vazia contra a placa", "apagado", "k"), ("trilho vazio contra a placa", "fundo", "k"),
        ("placa contra a água clara", "k", "#63bde0"), ("aro branco contra a placa", "branco", "k"), ("azul contra vermelho", "oxi", "verm")]:
        print(f"  {contraste(a, b):5.1f}:1  {nome}")
