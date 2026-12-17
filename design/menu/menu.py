"""Amostra do menu inicial (DIVE-39): pranchas em design/amostras, peças em pecas/ e a prévia. Uso: python -X utf8 -B menu.py

As telas são montadas só com as peças de pecas/ e as medidas de menu.json, como o montador da Unity vai fazer.
"""
import base64
from pecas import *
from collections import Counter
sys.path.insert(0, os.path.join(ARTE, "icones"))
from tela import abrir as abrir_com_alfa                       # o do base.py ignora a transparência
M = gravar(); TINTA, OURO, FUNDO = "#e8f4f2", "#ffb84d", hx("#102654")

# ---- montagem do menu
def fatias(T, nome, x, y, w, h):
    """9-slice: cantos fixos, o resto estica."""
    I = PECA[nome]; b = P9[nome]; W, H = len(I[0]), len(I)
    eixo = lambda i, tam, orig: i if i < b else orig - (tam - i) if i >= tam - b else b + (i - b) % (orig - 2 * b)
    for j in range(h):
        for i in range(w):
            c = I[eixo(j, h, H)][eixo(i, w, W)]
            if c and 0 <= y + j < len(T) and 0 <= x + i < len(T[0]): T[y + j][x + i] = c
def numero(T, direita, y, v, cor):
    t = f"{v}%"; x = direita - len(t) * 5
    for c in t:
        i = M["numeros"]["ordem"].index(c); cel = [[p and hx(cor) for p in l[i * 5:i * 5 + 5]] for l in PECA["numeros-7px"]]; por(T, cel, x, y); x += 5
def menu(op="A", efeitos=None, ambiente=None, apertado=False, arrasta=None, titulo=None):
    """Camada de 180 px de largura com o bloco do menu."""
    o = M["opcoes"][op]; T = tela(180, o["altura"]); val = {"efeitos": efeitos, "ambiente": ambiente}
    x, y, w, h = o["titulo"]["xywh"]; n = titulo or o["titulo"]["peca"]; I = PECA[n]
    por(T, I, (180 - len(I[0])) // 2, y + (h - len(I)) // 2)
    fatias(T, "botao-pressionado" if apertado else "botao-normal", *o["jogar"]["botao"]); x, y, *_ = o["jogar"]["texto"]; por(T, PECA["jogar"], x, y + apertado)
    fatias(T, "painel", *o["painel"])
    if "divisa" in o: x, y, w, h = o["divisa"]; ret(T, x, y, w, h, "painelLuz")
    for n, d in o["volumes"].items():
        v = M["padrao"][n] if val[n] is None else val[n]; puxa = arrasta == n
        por(T, PECA[f"som-{n}" + ("-mudo" if v == 0 else "")], *d["icone"][:2]); por(T, PECA[n], *d["rotulo"][:2])
        numero(T, *d["numero_direita"], v, M["numeros"]["cor_arrastando" if puxa else "cor"])
        x, y, w, h = d["trilho"]; fatias(T, "trilho", x, y, w, h); meio = x + 4 + int((w - 8) * v / 100 + .5)
        if v: fatias(T, "cheia", x + 1, y + 1, meio - x - 1, h - 2)
        K = PECA["punho-arrastado" if puxa else "punho-normal"]; por(T, K, meio - len(K[0]) // 2, y + h // 2 - len(K) // 2)
    return T

# ---- cena da praia, das peças aprovadas no DIVE-44 (só leitura). A mesma conta de pixel-art/praia/praia.py
PR = f"{ARTE}/praia/pecas"; CENA = json.load(open(f"{PR}/praia.json", encoding="utf-8"))
IMG = {c["peca"]: abrir_com_alfa(f"{ARTE}/fundo/pecas/{c['peca']}.png" if c.get("do_fundo") else f"{PR}/{c['peca']}.png") for c in CENA["camadas"]}
TOP = f"{ARTE}/protagonista/animacoes"; ENTRA = json.load(open(f"{TOP}/entrada.json", encoding="utf-8")); IMG["topete"] = abrir_com_alfa(f"{TOP}/topete-praia-folha.png")
def cena(t=0, entrada=None, nuvens_claras=False):
    """O cenário inteiro, 180x400, com a Topete. entrada: segundos desde o toque em Jogar."""
    T = tela(180, 400)
    for c in CENA["camadas"]:
        I = IMG[c["peca"]]; x, y = c["xy"]; w = c.get("largura", len(I[0]))
        if "fps" in c: q = c["quadros"][int(t * c["fps"]) % len(c["quadros"])]; I = [l[q * w:q * w + w] for l in I]
        if c.get("vira"): I = [l[::-1] for l in I]
        I = I[c.get("corte", 0):]
        if "volta" in c: de = c.get("desde", -50); x = int((x + c["px_por_segundo"] * t - de) % c["volta"]) + de
        if "repete" in c: x = round(c["px_por_segundo"] * t) % c["repete"]; colar(T, I, x - c["repete"], y)
        colar(T, I, x, y)
    i = None if entrada is None else int(entrada * ENTRA["entrada"]["fps"] + 1e-6)
    q, xy = (ENTRA["pe"]["quadros"][int(t * 2) % 2], ENTRA["parado_xy"]) if i is None else (ENTRA["entrada"]["quadros"][i], ENTRA["caminho_xy"][i])
    colar(T, [l[q * 48:q * 48 + 48] for l in IMG["topete"]], *xy); return T
def colar(T, I, x0, y0):
    for j, l in enumerate(I):
        for i, c in enumerate(l):
            x, y = x0 + i, y0 + j
            if c and 0 <= y < len(T) and 0 <= x < len(T[0]):
                a = c[3] / 255; f = T[y][x]; T[y][x] = c if a == 1 or not f else tuple(round(f[k] + (c[k] - f[k]) * a) for k in range(3)) + (255,)
def tela_cheia(prop, t=0, entrada=None):
    """Tela de 1080 px de largura, como no celular. Em 9:20 cada px de arte do cenário vale 6,14 px de tela."""
    x, y, w, h = CENA[f"camera_{prop}"]; C = [l[x:x + w] for l in cena(t, entrada)[y:y + h]]; H = {"9x16": 1920, "9x20": 2400}[prop]
    cols = [i * w // 1080 for i in range(1080)]; return [[l[i] for i in cols] for l in (C[j * h // H] for j in range(H))]
def topo_do_bloco(op, H): return H // 12 + M["base_do_bloco_abaixo_do_centro_da_tela"] - M["opcoes"][op]["altura"]
def com_menu(T, op="A", sobe=0, opaco=1, **k):
    T = [l[:] for l in T]; y0 = (topo_do_bloco(op, len(T)) - sobe) * 6
    for j, l in enumerate(amplia(menu(op, **k), 6)):
        for i, c in enumerate(l):
            if c and 0 <= y0 + j < len(T): f = T[y0 + j][i]; T[y0 + j][i] = c if opaco == 1 else tuple(round(f[q] + (c[q] - f[q]) * opaco) for q in range(3)) + (255,)
    return T
def recorte_da_camera(T, seguro=96, base=0):
    """Furo da câmera e listras na parte que o celular pode cobrir: 32 dp em cima e, em 9:20, 24 dp embaixo."""
    T = [l[:] for l in T]; H = len(T)
    for y in [*range(seguro), *range(H - base, H)]:
        for x in range(1080):
            if (x + y) % 24 < 3: T[y][x] = FUNDO
    for y in (seguro, *([H - base] if base else [])):
        for x in range(1080):
            if x % 18 < 10: T[y][x] = T[y + 1][x] = T[y - 1][x] = hx("#1b1a33")
    for y in range(18, 84):
        for x in range(505, 575):
            if (x - 540) ** 2 + (y - 50) ** 2 <= 33 ** 2: T[y][x] = (0, 0, 0, 255)
    return T
def toques(T, op):
    T = [l[:] for l in T]; y0 = topo_do_bloco(op, len(T)); o = M["opcoes"][op]
    for x, y, w, h in (o["jogar"]["toque"], *(d["toque"] for d in o["volumes"].values())):
        x, y, w, h = x * 6, (y + y0) * 6, w * 6, h * 6
        for q in range(4):
            for a in range(w):
                if a % 18 < 11: T[y + q][x + a] = T[y + h - 1 - q][x + a] = hx("#ff7a5c")
            for b in range(h):
                if b % 18 < 11: T[y + b][x + q] = T[y + b][x + w - 1 - q] = hx("#ff7a5c")
    return T
grava = lambda nome, T: (png(f"{AMOSTRAS}/DIVE-39-menu-{nome}.png", T), print(nome, f"{len(T[0])}x{len(T)}"))
metade = lambda T: [l[::2] for l in T[::2]]

def pranchas():
    F = {p: tela_cheia(p) for p in ("9x16", "9x20")}
    for op in "AB":
        for p in F: grava(f"{op.lower()}-{p}", com_menu(F[p], op))
    # ---- área segura e alvos de toque: A e B nas duas proporções, na metade do tamanho
    P = tela(4 * 564 + 24, 1200 + 96, FUNDO)
    for i, (op, p) in enumerate((("A", "9x16"), ("A", "9x20"), ("B", "9x16"), ("B", "9x20"))):
        x = 24 + i * 564; texto(P, x, 30, f"OPÇÃO {op}, {p.replace('x', ':')}", TINTA, 5)
        por(P, metade(toques(recorte_da_camera(com_menu(F[p], op), base=72 if p == "9x20" else 0), op)), x, 72)
    grava("area-segura", P)
    # ---- título: logo e texto
    P = tela(2 * 1104 + 24, 780 + 96, FUNDO)
    for i, (nome, t) in enumerate((("LOGO DESENHADO, RECOMENDADO", None), ("TEXTO SIMPLES", "titulo-texto"))):
        x = 24 + i * 1104; texto(P, x, 30, nome, TINTA, 6); por(P, com_menu(F["9x16"], "A", titulo=t)[60:840], x, 80)
    grava("titulo", P)
    # ---- estados
    P = tela(2256, 2160, FUNDO); ceu = [l[:] for l in cena()[140:200]]
    def quadro(nome, x, y, corte, escala=6, **k):
        """corte: x, y, largura e altura dentro do bloco A."""
        texto(P, x, y, nome, TINTA, 5); a, b, w, h = corte; T = [l[a:a + w] for l in ceu[:h]]; por(T, [l[a:a + w] for l in menu("A", **k)[b:b + h]], 0, 0); por(P, amplia(T, escala), x, y + 40)
    o = M["opcoes"]["A"]; bx, by, bw, bh = o["jogar"]["botao"]; px, py, pw, ph = o["painel"]
    bt, pn = (bx - 4, by - 4, bw + 8, bh + 8), (px - 4, py - 4, pw + 8, ph + 8)
    quadro("JOGAR, NORMAL", 24, 30, bt); quadro("JOGAR, PRESSIONADO", 1140, 30, bt, apertado=True)
    quadro("EFEITOS EM 0%, AMBIENTE NO MEIO", 24, 340, pn, efeitos=0, ambiente=50); quadro("EFEITOS EM 100%, AMBIENTE EM 0%", 1140, 340, pn, efeitos=100, ambiente=0)
    quadro("ARRASTANDO EFEITOS", 24, 680, pn, efeitos=65, arrasta="efeitos"); quadro("ARRASTANDO AMBIENTE ATÉ 100%", 1140, 680, pn, ambiente=100, arrasta="ambiente")
    S = M["sumir"]
    texto(P, 24, 1040, "O MENU SOME EM 0,25 S: SOBE 12 PX E FICA TRANSPARENTE. A TOPETE SALTA JUNTO.", OURO, 5)
    for i, t in enumerate((0, .1, .2, .3)):
        x = 24 + i * 556; u = min(1, t / S["segundos"]); T = tela_cheia("9x16", 0, t)
        if u < 1: T = com_menu(T, "A", sobe=round(S["sobe"] * u * u), opaco=1 - u, apertado=t == 0)
        texto(P, x, 1096, f"{t:.1f} S".replace(".", ","), TINTA, 5); por(P, metade(T), x, 1136)
    grava("estados", P)

def previa():
    uri = lambda I: (png(f"{PECAS}/_t.png", I), "data:image/png;base64," + base64.b64encode(open(f"{PECAS}/_t.png", "rb").read()).decode(), os.remove(f"{PECAS}/_t.png"))[1]
    pag = open(f"{MENU}/previa-molde.html", encoding="utf-8").read()
    for marca, v in (("PECAS", {n: uri(i) for n, i in PECA.items()}), ("IMAGENS", {n: uri(i) for n, i in IMG.items()}), ("CENA", CENA), ("ENTRADA", ENTRA), ("MENU", M)):
        assert pag.count(f"/*{marca}*/null") == 1, marca; pag = pag.replace(f"/*{marca}*/null", json.dumps(v, ensure_ascii=False, separators=(",", ":")))
    open(f"{MENU}/previa.html", "w", encoding="utf-8", newline="\n").write(pag)

def conferir():
    ok = lambda nome, v, extra="": print("ok   " if v else "FALHA", nome, extra)
    for op in "AB":
        o = M["opcoes"][op]; a, b = (d["toque"] for d in o["volumes"].values()); j = o["jogar"]["toque"]
        ok(f"{op}: alvos de 24 px ou mais", all(min(t[2:]) >= 24 for t in (a, b, j)), str([f"{t[2] * 2}x{t[3] * 2} dp" for t in (j, a, b)]))
        folga = max(b[0] - a[0] - a[2], b[1] - a[1] - a[3]); acima = min(a[1], b[1]) - j[1] - j[3]
        ok(f"{op}: folga entre alvos", folga >= 4 and acima >= 4, f"entre os volumes {folga * 2} dp, Jogar até o volume {acima * 2} dp")
        for H, horiz in ((1920, 252 - 40), (2400, (252 - 4) * 2400 / 391 / 6)):
            y = topo_do_bloco(op, H); ok(f"{op} em {H}: dentro do recorte de 16 px e acima do mar", y >= 16 and y + o["altura"] <= horiz, f"de {y} a {y + o['altura']}, horizonte em {horiz:.0f}")
    # a nuvem anda: junta todas as cores que passam atrás do bloco em 4 minutos
    x = Counter()
    for t in range(0, 240, 12):
        for l in cena(t)[55:235]: x.update(l)
    pior = lambda a: min((contraste(a, c), "#%02x%02x%02x" % c[:3]) for c in x)
    print("cores do céu e das nuvens atrás do menu:", sorted("#%02x%02x%02x" % c[:3] for c in x))
    for nome, v in (("contorno do logo e das peças contra o céu (pior caso)", pior("k")[0]), ("título em texto simples contra o céu (pior caso)", pior("k")[0]), ("letra branca do logo contra o contorno", contraste("branco", "k")),
                    ("letra laranja do logo contra o contorno", contraste("laranja", "k")), ("sombra ferrugem do logo contra o contorno", contraste("ferrugem", "k")), ("Jogar no botão", contraste("k", "laranja")), ("rótulo no painel", contraste("branco", "painel")),
                    ("porcentagem no painel", contraste("ciano", "painel")), ("porcentagem arrastando", contraste("creme", "painel")),
                    ("barra cheia contra vazia", contraste("laranja", "fundoTrilho")), ("punho contra a barra cheia", contraste("branco", "laranja")), ("punho contra a vazia", contraste("branco", "fundoTrilho")),
                    ("ícone, branco no painel", contraste("branco", "painel")), ("ícone mudo no painel", contraste("apagado", "painel")), ("risco do mudo no painel", contraste("vermelhoLuz", "painel")), ("onda azul no painel", contraste("#4fb4e0", "painel"))):
        print(f"  {v:5.1f}:1  {nome}")
if __name__ == "__main__":
    pranchas(); conferir()
    if os.path.exists(f"{MENU}/previa-molde.html"): previa()
