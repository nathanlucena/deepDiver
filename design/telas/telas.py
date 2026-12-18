"""Amostras de vitória (DIVE-37), derrota (DIVE-38) e pausa (DIVE-40): pranchas em design/amostras, peças em pecas/ e a prévia.

As telas são montadas só com as peças de pecas/ (e as do menu e do HUD que já estão no jogo) e as medidas de telas.json,
como o montador da Unity vai fazer. O fundo é a fase de hoje, montada das peças aprovadas (só leitura).
Uso: python -X utf8 -B telas.py
"""
import base64
from pecas import *
from base import hud, MED
sys.path.insert(0, os.path.join(ARTE, "icones"))
from tela import abrir as abrir_com_alfa, sprite, misturar, recorte, por as por_misturando   # o abrir do base.py ignora a transparência
M = gravar(); TINTA, OURO, FUNDO = "#e8f4f2", "#ffb84d", hx("#102654")

# ---- fase de hoje, com as mesmas contas de pixel-art/fundo/fundo.py e pixel-art/navio (que gravam arquivos ao abrir: aqui só lemos as peças)
FD = f"{ARTE}/fundo/pecas"; DADOS = json.load(open(f"{FD}/fundo.json", encoding="utf-8")); MONTA = DADOS.pop("montagem")
def quadros(img, w, h): return [recorte(img, i * w, 0, w, h) for i in range(len(img[0]) // w)]
ANIMA = {n: quadros(abrir_com_alfa(f"{FD}/{n}.png"), *d["quadro"]) for n, d in DADOS.items()}
FIXO = [abrir_com_alfa(f"{FD}/fundo-{n}.png") for n in ("recife", "ruinas", "caverna", "abismo")]
RAIO = {n: abrir_com_alfa(f"{FD}/{n}.png") for n in ("raio-fino", "raio-largo")}
TOPO, LIVRE, L_FUNDO, ACIMA = MONTA["topo_dos_andares"], [80, 56, 56, 56], 240, 80
espelho = lambda q: [l[::-1] for l in q]
def quadro(nome, n): d = DADOS[nome]["quadros"]; return ANIMA[nome][d[n % len(d)]]
def fundo(W, H, n=0):
    T = [[hx("#63bde0")] * W for _ in range(H)]; dx, dy = (W - L_FUNDO) // 2, (H - 320) // 2
    for k in range(4): por_misturando(T, FIXO[k], dx, dy + TOPO[k])
    for nome, k, x, y, atraso, vira in MONTA["enfeites"]:
        q = quadro(nome, n + atraso); q = espelho(q) if vira else q
        por_misturando(T, q, dx + x, dy + TOPO[k - 1] + (y if nome == "planta-caverna" else y - len(q)))
    for i, (nome, k, x, y, vel, _) in enumerate(MONTA["cardumes"]):
        q = quadro(nome, n + i); por_misturando(T, q if vel > 0 else espelho(q), dx + x, dy + TOPO[k - 1] + y)
    for nome, x in MONTA["raios"]: por_misturando(T, RAIO[nome], dx + x, dy - ACIMA)
    return T
CEN = os.path.join(os.path.dirname(ARTE), "Assets", "Sprites", "Cenario")       # só leitura
PISO, PAREDE, ROCHA = abrir_com_alfa(f"{ARTE}/proporcao/tile-piso.png"), abrir_com_alfa(f"{ARTE}/proporcao/tile-parede.png"), abrir_com_alfa(f"{CEN}/base-rocha.png")
MARINHO, ESCURECE = hx("#101e46"), (0, .12, .26, .40)
escuro = lambda img, k: misturar(img, MARINHO, ESCURECE[k])
def moldura(T, sem_coral_no_4=False):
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
        if sem_coral_no_4 and (img, k) == ("coral", 4): continue          # o coral do piso sai quando o baú aparece (ChegadaAoBau)
        g_ = escuro(sprite(img), k - 1); por_misturando(T, g_, ox + x, oy + TOPO[k - 1] + LIVRE[k - 1] - len(g_))
TOP = f"{ARTE}/protagonista/animacoes"; INFO = json.load(open(f"{TOP}/animacoes.json", encoding="utf-8"))["mergulhador"]
FT, FACA = abrir_com_alfa(f"{TOP}/topete-folha.png"), abrir_com_alfa(f"{TOP}/faca.png")
FP = {n: abrir_com_alfa(f"{ARTE}/peixes/{n}-folha.png") for n in ("peixe-passivo", "peixe-agressivo")}
QP = {n: json.load(open(f"{ARTE}/peixes/animacoes.json", encoding="utf-8"))[n]["quadro"] for n in FP}
PEROLA = sprite("perola"); NAVIO = abrir_com_alfa(f"{ARTE}/navio/pecas/navio.png"); BAU = abrir_com_alfa(f"{ARTE}/navio/pecas/bau.png")
BRILHO = quadros(abrir_com_alfa(f"{ARTE}/navio/pecas/bau-brilho-folha.png"), 26, 23); NJ = json.load(open(f"{ARTE}/navio/pecas/navio.json", encoding="utf-8"))
def topete(anim, i):
    a = INFO["animacoes"][anim]; T = tela(72, 40); f = a["faca_px"][i]
    if f: por_misturando(T, FACA, 36 + f[0] - 8, 20 - f[1] - 4)
    por_misturando(T, recorte(FT, a["quadros"][i] * 48, 0, 48, 40), 12, 0); return T
def peixe(nome, i): w, h = QP[nome]; return recorte(FP[nome], i * w, 0, w, h)
P_, A_ = "peixe-passivo", "peixe-agressivo"
# (desenho, x do centro na fase, altura do centro acima do piso, lado), por andar
CENAS = {
    "vitoria": [[("perola", 92, 4, 1)], [], [("perola", 112, 4, 1)], [(("parado", 1), 112, 10, 1)]],
    "derrota": [[((P_, 1), 122, 14, -1), ((A_, 3), 60, 50, 1), ("perola", 152, 4, 1)],
                [((A_, 4), 112, 18, -1), ((P_, 2), 142, 40, -1), ("perola", 30, 4, 1)],
                [((A_, 0), 136, 18, -1), ((P_, 3), 52, 40, 1), ("perola", 92, 4, 1)], [(("morto", 0), 62, 8, 1), ((A_, 2), 112, 22, -1), ((P_, 0), 150, 40, -1), ("perola", 146, 4, 1)]],
    "pausa": [[((P_, 1), 122, 14, -1), ((A_, 3), 40, 52, 1), ("perola", 152, 4, 1)],
              [((A_, 4), 128, 18, -1), ("perola", 96, 4, 1)],
              [((A_, 0), 136, 18, -1), ((P_, 3), 52, 40, 1), ("perola", 92, 4, 1)], [(("nadando", 3), 58, 12, 1), ((A_, 2), 128, 30, -1), ((P_, 0), 100, 40, -1), ("perola", 146, 4, 1)]]}
def fase(nome, W, H):
    T = fundo(W, H); ox, oy = (W - 176) // 2, (H - 320) // 2; chao4 = oy + TOPO[3] + LIVRE[3]
    if nome == "vitoria":                                                 # o navio e o baú, como em pixel-art/navio/pecas/navio.json
        por_misturando(T, NAVIO, ox + NJ["navio"]["x_na_fase"], chao4 - len(NAVIO))
    moldura(T, nome == "vitoria")
    if nome == "vitoria":
        bx = ox + NJ["bau"]["x_na_fase"]; por_misturando(T, BAU, bx, chao4 - len(BAU))
        cx, cy = NJ["bau"]["brilho"]["canto_do_bau_no_quadro"]; por_misturando(T, BRILHO[3], bx - cx, chao4 - len(BAU) - cy)
    for k, itens in enumerate(CENAS[nome]):
        for d, x, alt, lado in itens:
            q = PEROLA if d == "perola" else peixe(*d) if d[0] in FP else topete(*d); q = q if lado > 0 else espelho(q)
            por_misturando(T, q, ox + x - len(q[0]) // 2, oy + TOPO[k] + LIVRE[k] - alt - len(q) // 2)
    return T
CAMERA = {"9x16": (180, 320, 1920), "9x20": (176, 391, 2400)}
def cena_cheia(nome, prop):
    """Tela de 1080 px de largura, como no celular. Em 9:20 cada px de arte da fase vale 6,14 px de tela."""
    w, h, H = CAMERA[prop]; C = fase(nome, w, h); cols = [i * w // 1080 for i in range(1080)]
    return [[l[i] for i in cols] for l in (C[j * h // H] for j in range(H))]

# ---- interface, em px de arte: 180 de largura e a altura da tela (320 em 9:16, 400 em 9:20)
SEGURO = 16                                                              # recorte de 32 dp em cima
def fatias(T, nome, x, y, w, h):
    """9-slice: cantos fixos, o resto estica."""
    I = PECA[nome]; b = P9[nome]; W, H = len(I[0]), len(I)
    eixo = lambda i, tam_, orig: i if i < b else orig - (tam_ - i) if i >= tam_ - b else b + (i - b) % (orig - 2 * b)
    for j in range(h):
        for i in range(w):
            c = I[eixo(j, h, H)][eixo(i, w, W)]
            if c and 0 <= y + j < len(T) and 0 <= x + i < len(T[0]): T[y + j][x + i] = c
def chave(t, op, perolas): return f"{t}-{op}" if t != "pausa" else "pausa-com-aviso" if perolas else "pausa-sem-perolas"
def painel(t, op="A", fase_=7, total=42, apertado=None):
    """O painel sozinho, numa camada da largura dele. apertado: índice do botão com o dedo em cima."""
    d = M["telas"][chave(t, op, fase_)]; P = tela(L, d["altura"]); fatias(P, "painel", 0, 0, L, d["altura"])
    for parte in ("titulo", "frase"):
        if parte in d: x, y, *_ = d[parte]["xywh"]; por(P, PECA[d[parte]["peca"]], x, y)
    if "contas" in d:
        c = d["contas"]; x, y, w, h = c["divisa"]; ret(P, x, y, w, h, "painelLuz")
        for linha, v in (("fase", f"+{min(fase_, 999)}" if fase_ else "0"), ("total", str(min(total, 99999)))):
            e = c[linha]; por(P, PECA[e["rotulo_peca"]], *e["rotulo"][:2]); N = numero(v, e["numero_cor"])
            nx = e["numero_direita"] - len(N[0]); por(P, N, nx, e["numero_y"]); por(P, PECA["perola"], nx - e["perola_ate_o_numero"] - 16, e["perola_y"])
    if "aviso" in d:
        a = d["aviso"]; por(P, PECA["perola"], *a["perola"][:2]); por(P, PECA["aviso-1"], *a["linha1"][:2])
        N = escrever("pequena", str(min(fase_, 999)), "creme"); por(P, N, a["numero_x"], a["linha2_y"])
        por(P, PECA[a["linha2_plural"] if fase_ != 1 else a["linha2_singular"]], a["numero_x"] + len(N[0]) + a["linha2_depois_do_numero"], a["linha2_y"])
    for i, b in enumerate(d["botoes"]):
        ap = apertado == i; fatias(P, f"{b['peca']}-{'pressionado' if ap else 'normal'}", *b["xywh"]); x, y = b["texto_xy"]; por(P, PECA[b["texto"]], x, y + ap)
    return P
def topo_do_painel(t, op, perolas, H): return H // 2 - M["telas"][chave(t, op, perolas)]["altura"] // 2
VIDAS, PEIXES, PEROLAS = {"vitoria": 2, "derrota": 0, "pausa": 2}, {"vitoria": 0, "derrota": 9, "pausa": 12}, {"vitoria": 7, "derrota": 3, "pausa": 5}   # o HUD do fundo
def camada(t, H, op="A", fase_=7, total=42, apertado=None, aberto=1.0, pausa="normal", hud_vidas=None, quem=None):
    """Interface inteira em px de arte: HUD, véu e painel. Cor com alfa 255 cobre; com alfa menor, mistura com a fase.
    aberto: de 0 a 1, a entrada do painel. Com t=None, só o HUD (o jogo rodando)."""
    U = tela(180, H); vidas = VIDAS.get(t, 2) if hud_vidas is None else hud_vidas
    Hd = hud("A", vidas=vidas, peixes=PEIXES.get(t or quem, 12), perolas=fase_, pausa=pausa); por(U, Hd, 0, SEGURO); x, y, *_ = MED["A"]["pausa"]; por(U, PECA[f"pausa-{pausa}"], x, SEGURO + y)
    if t is None: return U
    e = M["entrar"]; a_veu = min(1, aberto * e["segundos"] / e["veu_segundos"]); a_p = 1 - (1 - aberto) ** 2
    veu = hx(COR["veu"])[:3] + (round(255 * M["veu"]["opacidade"] * a_veu),)
    U = [[(tuple(round(c[k] + (veu[k] - c[k]) * veu[3] / 255) for k in range(3)) + (255,)) if c else veu for c in l] for l in U]
    P = painel(t, op, fase_, total, apertado); y0 = topo_do_painel(t, op, fase_, H) + round(e["sobe"] * (1 - a_p))
    for j, l in enumerate(P):
        for i, c in enumerate(l):
            if c and 0 <= y0 + j < H:
                f = U[y0 + j][16 + i]; U[y0 + j][16 + i] = c if a_p >= 1 else tuple(round(f[k] + (c[k] - f[k]) * a_p) if f[3] == 255 else c[k] for k in range(3)) + ((255,) if f[3] == 255 else (max(f[3], round(255 * a_p)),))
    return U
def juntar(F, U):
    """Fase em 1080 px com a interface ampliada 6 vezes por cima."""
    T = []
    for y, l in enumerate(F):
        u = U[y // 6]; r = []
        for x, c in enumerate(l):
            v = u[x // 6]
            if v is None: r.append(c)
            elif v[3] == 255: r.append(v)
            else: a = v[3] / 255; r.append(tuple(round(c[k] + (v[k] - c[k]) * a) for k in range(3)) + (255,))
        T.append(r)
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
def alvos(t, op, perolas, H):
    """Retângulos de toque em px de arte, na tela."""
    d = M["telas"][chave(t, op, perolas)]; y0 = topo_do_painel(t, op, perolas, H)
    return [[16 + b["toque"][0], y0 + b["toque"][1], *b["toque"][2:]] for b in d["botoes"]]
def toques(T, rets):
    T = [l[:] for l in T]
    for x, y, w, h in rets:
        x, y, w, h = x * 6, y * 6, w * 6, h * 6
        for q in range(4):
            for a in range(w):
                if a % 18 < 11: T[y + q][x + a] = T[y + h - 1 - q][x + a] = hx("#ff7a5c")
            for b in range(h):
                if b % 18 < 11: T[y + b][x + q] = T[y + b][x + w - 1 - q] = hx("#ff7a5c")
    return T

# ---- pranchas
grava = lambda nome, T: (assert_reto(T), png(f"{AMOSTRAS}/{nome}.png", T), print(nome, f"{len(T[0])}x{len(T)}"))
def assert_reto(T): assert len({len(l) for l in T}) == 1, "uma linha passou da borda"
metade = lambda T: [l[::2] for l in T[::2]]
ALTURA = {"9x16": 320, "9x20": 400}
FASE = {}
def fase_cheia(t, p):
    if (t, p) not in FASE: FASE[t, p] = cena_cheia(t, p)
    return FASE[t, p]
def tela_final(t, p, **k): return juntar(fase_cheia(t, p), camada(t, ALTURA[p], **k))
def pranchas():
    for t, card in (("vitoria", "DIVE-37"), ("derrota", "DIVE-38")):
        for op in "AB":
            for p in ALTURA: grava(f"{card}-{t}-{op.lower()}-{p}", tela_final(t, p, op=op, fase_=7 if t == "vitoria" else 3, total=42 if t == "vitoria" else 38))
    for p in ALTURA: grava(f"DIVE-40-pausa-aviso-{p}", tela_final("pausa", p, fase_=5, pausa="pressionado"))
    grava("DIVE-40-pausa-sem-perolas-9x16", tela_final("pausa", "9x16", fase_=0, pausa="pressionado"))
    # ---- área segura e alvos de toque: as três telas nas duas proporções, na metade do tamanho
    casos = [("vitoria", "A", 7, "VITÓRIA", 42), ("derrota", "A", 3, "DERROTA", 38), ("pausa", "A", 5, "PAUSA", 0)]
    P = tela(3 * 564 + 24, 2 * (1200 + 72) + 48, FUNDO)
    for i, (t, op, n, rot, tot) in enumerate(casos):
        for j, p in enumerate(ALTURA):
            x, y = 24 + i * 564, 24 + j * 1272; texto(P, x, y + 6, f"{rot}, {p.replace('x', ':')}", TINTA, 5)
            T = recorte_da_camera(tela_final(t, p, op=op, fase_=n, total=tot), base=72 if p == "9x20" else 0)
            por(P, metade(toques(T, alvos(t, op, n, ALTURA[p]) + [[MED["toque"][0], SEGURO + MED["toque"][1], *MED["toque"][2:]]])), x, y + 48)
    grava("DIVE-37-38-40-area-segura", P)
    # ---- textos: as duas opções de vitória e de derrota, só o painel, 4 vezes
    P = tela(4 * 616 + 24, 760, FUNDO)
    for i, (t, op, rot) in enumerate((("vitoria", "A", "VITÓRIA A, RECOMENDADA"), ("vitoria", "B", "VITÓRIA B"), ("derrota", "A", "DERROTA A, RECOMENDADA"), ("derrota", "B", "DERROTA B"))):
        x = 24 + i * 616; texto(P, x, 30, rot, TINTA, 5); por(P, amplia(painel(t, op, 7 if t == "vitoria" else 3, 42 if t == "vitoria" else 38), 4), x, 80)
    grava("DIVE-37-38-textos", P)
    # ---- estados
    P = tela(4 * 616 + 24, 2 * 770 + 900, FUNDO)
    for i, (rot, t, k) in enumerate((("JOGAR DE NOVO PRESSIONADO", "vitoria", dict(apertado=0)), ("MENU PRESSIONADO", "vitoria", dict(apertado=1)),
                                     ("NÚMEROS NO LIMITE: 999 E 99999", "vitoria", dict(fase_=999, total=99999)), ("0 PÉROLAS, RECOMEÇAR APERTADO", "derrota", dict(apertado=0, fase_=0, total=0)))):
        x = 24 + i * 616; texto(P, x, 30, rot, TINTA, 5); por(P, amplia(painel(t, **k), 4), x, 80)
    for i, (rot, k) in enumerate((("PAUSA, CONTINUAR PRESSIONADO", dict(apertado=0, fase_=5)), ("PAUSA, 1 PÉROLA, NO SINGULAR", dict(fase_=1)),
                                  ("PAUSA, 999 PÉROLAS", dict(fase_=999)), ("PAUSA SEM PÉROLAS: SEM AVISO", dict(fase_=0)))):
        x = 24 + i * 616; texto(P, x, 800, rot, TINTA, 5); por(P, amplia(painel("pausa", **k), 4), x, 850)
    texto(P, 24, 1560, "ENTRADA: O VÉU ESCURECE EM 0,15 S E O PAINEL SOBE 6 PX E APARECE EM 0,2 S.", OURO, 5); texto(P, 24, 1596, "SAÍDA, SÓ NO CONTINUAR: 0,15 S AO CONTRÁRIO.", OURO, 5)
    for i, a in enumerate((0, .25, .5, .75, 1)):
        x = 24 + i * 490; texto(P, x, 1644, f"{a * .2:.2f} S".replace(".", ","), TINTA, 5)
        T = juntar(fase_cheia("pausa", "9x16"), camada("pausa", 320, fase_=5, aberto=a, pausa="pressionado"))
        por(P, [l[::3] for l in T[180:1500:3]], x, 1684)
    grava("DIVE-37-38-40-estados", P)
    # ---- botão de pausa no HUD: normal e pressionado, com o alvo de toque
    P = tela(2 * 560 + 72, 520, FUNDO); F = fase(("pausa"), 180, 320)
    for i, (rot, est) in enumerate((("PAUSA, NORMAL", "normal"), ("PAUSA, PRESSIONADO", "pressionado"))):
        x = 24 + i * 584; texto(P, x, 30, rot, TINTA, 5); U = camada(None, 320, pausa=est, fase_=5)
        C = [[U[y][x_] or F[y][x_] for x_ in range(124, 180)] for y in range(SEGURO - 4, SEGURO + 52)]
        Z = amplia(C, 10); bx, by, bw, bh = MED["toque"]
        for a in range(bw * 10):
            for q in range(3):
                if a % 18 < 11: Z[(4 + by) * 10 + q][(bx - 124) * 10 + a] = Z[(4 + by + bh) * 10 - 1 - q][(bx - 124) * 10 + a] = hx("#ff7a5c")
        for b in range(bh * 10):
            for q in range(3):
                if b % 18 < 11: Z[(4 + by) * 10 + b][(bx - 124) * 10 + q] = hx("#ff7a5c")
        por(P, Z, x, 80)
    grava("DIVE-40-botao-pausa", P)

# ---- prévia: as peças, as medidas, a fase de cada tela em 1x e o HUD
def previa():
    def uri(I):
        caminho = f"{PECAS}/_t.png"; png(caminho, I); d = base64.b64encode(open(caminho, "rb").read()).decode(); os.remove(caminho); return "data:image/png;base64," + d
    fases = {f"{t}-{p}": uri(fase(t, *CAMERA[p][:2])) for t in CENAS for p in CAMERA}
    huds = {f"{t}-{est}": uri(camada(None, 64, pausa=est, fase_=PEROLAS[t], hud_vidas=VIDAS[t], quem=t)[SEGURO:SEGURO + 44]) for t in CENAS for est in ("normal", "pressionado")}
    pag = open(f"{TELAS}/previa-molde.html", encoding="utf-8").read()
    for marca, v in (("PECAS", {n: uri(i) for n, i in PECA.items()}), ("FASES", fases), ("HUDS", huds), ("MEDIDAS", M), ("TEXTOS", TEXTOS),
                     ("FONTE", {c: ["".join("#" if p else "." for p in l) for l in g_] for c, g_ in PEQ.items()}), ("DIG", {c: ["".join("#" if p else "." for p in l) for l in g_] for c, g_ in {**DIG, "+": MAIS}.items()})):
        assert pag.count(f"/*{marca}*/null") == 1, marca; pag = pag.replace(f"/*{marca}*/null", json.dumps(v, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
    open(f"{TELAS}/previa.html", "w", encoding="utf-8", newline="\n").write(pag)

# ---- conferência
def conferir():
    ok = lambda nome, v, extra="": print("ok   " if v else "FALHA", nome, extra)
    for k, d in M["telas"].items():
        bs = [b["toque"] for b in d["botoes"]]
        ok(f"{k}: alvos de 24 px (48 dp) ou mais", all(min(b[2:]) >= 24 for b in bs), str([f"{b[2] * 2}x{b[3] * 2} dp" for b in bs]))
        folga = min(bs[i + 1][1] - bs[i][1] - bs[i][3] for i in range(len(bs) - 1)); ok(f"{k}: folga entre alvos", folga >= 4, f"{folga * 2} dp")
        for p, H in ALTURA.items():
            y = H // 2 - d["altura"] // 2; base = H - (12 if p == "9x20" else 0)
            ok(f"{k} em {p}: abaixo do HUD e dentro da área segura", y >= SEGURO + MED["altura"] and y + d["altura"] <= base, f"painel de {y} a {y + d['altura']}, HUD até {SEGURO + MED['altura']}, área segura até {base}")
        for parte in ("titulo", "frase"):
            if parte in d: x, y, w, h = d[parte]["xywh"]; ok(f"{k}: {parte} cabe no painel", x >= PAD and x + w <= L - PAD, f"{w} px de {L - 2 * PAD}")
    P = painel("vitoria", "A", 999, 99999); c = M["telas"]["vitoria-A"]["contas"]
    for linha, v in (("fase", "+999"), ("total", "99999")):
        e = c[linha]; fim_rotulo = e["rotulo"][0] + e["rotulo"][2]; ini = e["numero_direita"] - len(numero(v, "branco")[0]) - 3 - 16
        ok(f"{v}: rótulo, pérola e número sem encostar", ini - fim_rotulo >= 4, f"sobram {ini - fim_rotulo} px")
    a = M["telas"]["pausa-com-aviso"]["aviso"]; w = a["numero_x"] + len(escrever("pequena", "999", "creme")[0]) + 4 + tam("aviso-2")[0]
    ok("aviso com 999 pérolas cabe", w <= L - PAD, f"até {w} de {L - PAD}")
    veu = lambda c: tuple(round(hx(c)[k] + (hx(COR["veu"])[k] - hx(c)[k]) * .72) for k in range(3))
    print("contrastes:")
    for nome, v in (("título creme no painel", contraste("creme", "painel")), ("frase branca no painel", contraste("branco", "painel")), ("rótulo ciano no painel", contraste("ciano", "painel")),
                    ("número branco no painel", contraste("branco", "painel")), ("total creme no painel", contraste("creme", "painel")), ("aviso ciano no painel", contraste("ciano", "painel")),
                    ("texto escuro no botão laranja", contraste("k", "laranja")), ("texto escuro no laranja pressionado", contraste("k", "laranja")), ("texto claro no botão azul", contraste("branco", "azul")),
                    ("pérola (branco) no painel", contraste("branco", "painel")), ("ícone de pausa no botão azul", contraste("branco", "azul")), ("botão azul contra o painel", contraste("azul", "painel")),
                    ("contorno do botão contra o painel", contraste("k", "painel")), ("luz do topo do botão azul contra o painel", contraste("azulLuz", "painel")),
                    ("borda clara do painel contra o véu sobre a água clara", contraste("painelLuz", veu("#63bde0"))), ("painel contra o véu sobre a água clara", contraste("painel", veu("#63bde0"))),
                    ("número branco do HUD sob o véu, na placa", contraste(veu("#e8f4f2"), veu("#1b1a33")))):
        print(f"  {v:5.1f}:1  {nome}")

if __name__ == "__main__":
    pranchas(); conferir()
    if os.path.exists(f"{TELAS}/previa-molde.html"): previa()
