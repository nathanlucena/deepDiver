"""Amostra do HUD novo (DIVE-58). Gera as pranchas em design/amostras, as peças em design/hud/pecas e a prévia.

Uso: python -X utf8 -B hud.py
"""
import base64, json
from base import *
TINTA, OURO, PAINEL, VERDE = "#e8f4f2", "#ffb84d", hx("#102654"), "#a6dc6a"
JOGO = os.path.join(ARTE, "amostra", "sprint-6")
T16, T20 = abrir(f"{JOGO}/DIVE-56-jogo-9x16.png"), abrir(f"{JOGO}/DIVE-56-jogo-9x20.png")
copia = lambda T: [l[:] for l in T]
CENA = dict(vidas=2, peixes=14, perolas=1248, combo=4, resto=.62)
def sobre(fundo, camada, seguro=0, e=6):
    T = copia(fundo); por(T, amplia(camada, e), 0, seguro * e); return T
grava = lambda nome, T: (png(f"{AMOSTRAS}/{nome}.png", T), print(nome, f"{len(T[0])}x{len(T)}"))
metade = lambda T: [l[::2] for l in T[::2]]

# ---- telas com o combo ativo
for op in "AB": grava(f"DIVE-58-hud-{op.lower()}-9x16", sobre(T16, hud(op, **CENA)))

# ---- sem combo, lado a lado (metade do tamanho: 3 px de tela por px de arte)
P = tela(540 * 2 + 72, 960 + 90, PAINEL)
for i, op in enumerate("AB"):
    x = 24 + i * 564; texto(P, x, 34, f"OPÇÃO {op}, SEM COMBO", TINTA, 5)
    por(P, metade(sobre(T16, hud(op, vidas=3, peixes=20, perolas=7))), x, 72)
grava("DIVE-58-hud-sem-combo", P)

# ---- 9:20 com furo da câmera e área segura (tela de 1080x2400)
SEGURO = 16                                     # 32 dp, o recorte do topo
def listras(T, y0, y1, cor):
    for y in range(y0, y1):
        for x in range(len(T[0])):
            if (x + y) % 24 < 3: T[y][x] = hx(cor)
P = tela(1080 * 2 + 96, 2400 + 130, PAINEL)
for i, op in enumerate("AB"):
    T = sobre(T20, hud(op, vidas=3, peixes=9, perolas=1248, combo=12, resto=.8), SEGURO)
    y0 = SEGURO * 6; topo = [l[:] for l in T[:y0]]; listras(T, 0, y0, "#102654"); listras(T, 2400 - 72, 2400, TINTA)
    for x in range(1080):
        if x % 18 < 10:
            for q in range(3): T[y0 - 3 + q][x] = T[2400 - 72 + q][x] = hx("#1b1a33" if q != 1 else TINTA)
    for y in range(18, 84):
        for x in range(500, 580):
            if (x - 540) ** 2 + (y - 50) ** 2 <= 33 ** 2: T[y][x] = (0, 0, 0, 255)
    x = 32 + i * 1112; texto(P, x, 52, f"OPÇÃO {op}, 9:20, ÁREA SEGURA ENTRE AS LINHAS", TINTA, 6); por(P, T, x, 100)
grava("DIVE-58-hud-9x20", P)

# ---- estados do combo
E = 6; AGUA = [l[::6] for l in T16[:48 * 6:6]]      # faixa do topo em px de arte, com os raios de luz
ESTADOS = [("1 PEIXE: O COMBO AINDA NÃO APARECE", dict(combo=1)),
    ("X2: APARECE, BARRA CHEIA, 2 S", dict(combo=2)), ("X4: MEIA BARRA, 1 S", dict(combo=4, resto=.5)),
    ("X7: QUASE VAZIA, 0,3 S, ARO BRANCO", dict(combo=7, resto=.15)), ("X8: MOMENTO DO ACERTO, 0,08 S", dict(combo=8, fase="acerto")),
    ("X8: LOGO DEPOIS DO ACERTO", dict(combo=8)), ("X12: 2 DÍGITOS, NÍVEL 3", dict(combo=12, resto=.7)),
    ("X20: O MÁXIMO, QUASE VAZIA", dict(combo=20, resto=.2)), ("X12: FIM, 0,4 S, DEPOIS SOME", dict(combo=12, fase="fim"))]
corte = lambda T, x, w: [l[x:x + w] for l in T]
LA, LB = 76, 180; P = tela((LA + LB) * E + 72, 70 + len(ESTADOS) * (46 * E + 62), PAINEL)
texto(P, 24, 30, "OPÇÃO A", OURO, 6); texto(P, 48 + LA * E, 30, "OPÇÃO B", OURO, 6)
for n, (nome, est) in enumerate(ESTADOS):
    y = 78 + n * (46 * E + 62); texto(P, 24, y + 12, nome, TINTA, 5)
    for op, x, x0, w in (("A", 24, 52, LA), ("B", 48 + LA * E, 0, LB)):
        T = copia(AGUA)[:46]; por(T, hud(op, vidas=3, peixes=15, perolas=32, **est), 0, 2)
        por(P, amplia(corte(T, x0, w), E), x, y + 48)
grava("DIVE-58-hud-estados", P)

# ---- toque: alvo da pausa, caixa dos ícones e o botão pressionado
P = tela(1080 * 2 + 96, 46 * 6 * 1 + 190, PAINEL)
for i, (op, est) in enumerate((("A", "normal"), ("B", "pressionado"))):
    T = copia(AGUA)[:46]; por(T, hud(op, perolas=1248, peixes=14, pausa=est), 0, 0); T = amplia(T, 6)
    x, y, w, h = [v * 6 for v in MED["toque"]]
    for a in range(w):
        for q in range(4):
            if a % 16 < 10: T[y + q][x + a] = T[y + h - 1 - q][x + a] = hx("#d9304a")
    for b in range(h):
        for q in range(4):
            if b % 16 < 10: T[y + b][x + q] = T[y + b][x + w - 1 - q] = hx("#d9304a")
    X = 32 + i * 1112; texto(P, X, 34, f"OPÇÃO {op}, BOTÃO DE PAUSA {est.upper()}", TINTA, 6); por(P, T, X, 82)
    texto(P, X, 82 + 46 * 6 + 28, "TRACEJADO: ÁREA DE TOQUE DE 56X52 DP", TINTA, 6)
grava("DIVE-58-hud-toque", P)

# ---- peças para a Unity, 1 px de arte = 1 px
PECAS = f"{AQUI}/pecas"
def peca(nome, w, h, f): T = tela(w, h); f(T); png(f"{PECAS}/{nome}.png", T)
peca("placa", 8, 8, lambda T: placa(T, 0, 0, 8, 8))
peca("pausa-normal", 20, 18, lambda T: (placa(T, 0, 0, 20, 18, "azul", "azulLuz", "azulSombra"), por(T, ICONE["pausa"], 2, 1)))
peca("pausa-pressionado", 20, 18, lambda T: (placa(T, 0, 0, 20, 18, "azulSombra", "k"), por(T, ICONE["pausa"], 2, 2)))
for nome, c, fase in (("nivel-1", 2, "normal"), ("nivel-2", 5, "normal"), ("acerto", 2, "acerto"), ("fim", 2, "fim")):
    s = estilo(c, fase); peca(f"combo-{nome}", 12, 12, lambda T: placa(T, 0, 0, 12, 12, s["miolo"], s["luz"], s["sombra"]))
def nivel3(T):
    s = estilo(10, "normal"); placa(T, 0, 0, 12, 12, "creme"); placa(T, 2, 2, 8, 8, s["miolo"], s["luz"], s["sombra"])
peca("combo-nivel-3-a", 12, 12, nivel3)
def nivel3b(T):
    s = estilo(10, "normal"); placa(T, 0, 0, 12, 12, s["miolo"], s["luz"], s["sombra"])
    for i, cor in ((1, "creme"), (2, "creme"), (3, "k")): ret(T, i, 1, 1, 10, cor); ret(T, 11 - i, 1, 1, 10, cor)
peca("combo-nivel-3-b", 12, 12, nivel3b)
peca("combo-aro", 14, 14, lambda T: aro(T, 1, 1, 12, 12, "branco"))
for op, (_, _, w, h) in (("a", MED["A"]["barra"]), ("b", MED["B"]["barraEsq"])):
    peca(f"barra-{op}-trilho", w, h, lambda T: barra(T, 0, 0, w, h, 0, "creme", "e"))
    for cor in ("laranja", "creme"):
        def cheia(T):
            seg = (w - 5) // 4
            for s in range(4): ret(T, s * (seg + 1), 0, seg, h - 2, cor)
        peca(f"barra-{op}-cheia-{cor}", w - 2, h - 2, cheia)
for tam in (10, 15, 20):
    if tam == 10: txt = "0123456789x"
    else: txt = "0123456789"
    cel = 7 * tam // 10 + (tam == 15); T = tela(cel * len(txt), tam)
    for i, c in enumerate(txt): numero(T, i * cel, 0, c, tam, "branco")
    png(f"{PECAS}/numeros-{tam}px.png", T); print(f"numeros-{tam}px: células de {cel}x{tam}")

# ---- prévia em arquivo único
arte = [l[::6] for l in T16[::6]]; png(f"{PECAS}/_fundo.png", arte)
fundo = base64.b64encode(open(f"{PECAS}/_fundo.png", "rb").read()).decode(); os.remove(f"{PECAS}/_fundo.png")
hexa = lambda c: c and "#%02x%02x%02x" % c[:3]
dados = {"MED": MED, "COR": COR, "ICONE": {n: [[hexa(c) for c in l] for l in g] for n, g in ICONE.items()},
         "FONTE": {t: {c: ["".join("#" if p else "." for p in l) for l in g] for c, g in f.items()} for t, f in FONTE.items()}}
modelo = open(f"{AQUI}/previa-modelo.html", encoding="utf-8").read()
with open(f"{AQUI}/previa.html", "w", encoding="utf-8", newline="\n") as f:
    f.write(modelo.replace("/*DADOS*/null", json.dumps(dados, ensure_ascii=False, separators=(",", ":"))).replace("/*FUNDO*/", "data:image/png;base64," + fundo))

# ---- contraste medido (WCAG), com a água e os raios tirados da tela real
from collections import Counter
agua = Counter(c for l in AGUA[:40] for c in l[10:170]); claro = max(agua, key=lambda c: contraste(c, "#000000"))
escuro = min(agua, key=lambda c: contraste(c, "#000000")); h = lambda c: "#%02x%02x%02x" % c[:3]
print(f"água da faixa: mais escura {h(escuro)}, mais clara (raio) {h(claro)}")
for nome, a, b in [("placa sobre a água", "k", escuro), ("placa sobre o raio de luz", "k", claro), ("números sobre a placa", "branco", "k"),
    ("se fosse número branco direto na água", "branco", escuro), ("se fosse número branco direto no raio", "branco", claro),
    ("coração cheio, vermelho", "#d9304a", "k"), ("coração vazio, borda", "#8fa3b8", "k"), ("peixe, amarelo", "#f5c945", "k"),
    ("pérola", "#f3e6f0", "k"), ("pausa sobre o botão", "branco", "azul"), ("pausa pressionada", "branco", "azulSombra"), ("combo nível 1, número", "ouro", "k"),
    ("combo nível 2, número", "k", "laranja"), ("combo nível 3, número", "k", "ouro"), ("combo no acerto, número", "k", "creme"),
    ("combo no fim, número", "apagado", "k"), ("barra cheia laranja contra casa vazia", "laranja", "fundo"),
    ("barra cheia creme contra casa vazia", "creme", "fundo"), ("barra laranja contra trilho", "laranja", "k")]:
    print(f"  {contraste(a, b):5.1f}:1  {nome}")
