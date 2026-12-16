"""Amostra de proporção da fase (DIVE-49): sprites, telas e comparações. Uso: python -X utf8 -B proporcao.py"""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
from pecas import SPRITES, ARTE
sys.path.insert(0, os.path.join(ARTE, "icones"))
from tela import *
from gerar import montar, texto, amplia, caixa, LETRA, TINTA, PAINEL, APAGADO
LETRA["Ç"] = "34432"; LETRA["+"] = "02720"

S = {}
for arq, nome, cor, pecas in SPRITES:
    g = montar(pecas); usa = {c for l in g for c in l if c != "."}
    gravar_grade(f"{AQUI}/{arq}.txt", f"{nome}, {len(g[0])}x{len(g)}, luz de cima à esquerda", [(c, cor[c]) for c in cor if c in usa], g)
    S[arq] = img = cores(*ler(f"{AQUI}/{arq}.txt")); png(f"{AQUI}/{arq}.png", img); svg(f"{AQUI}/{arq}.svg", img)
    print(arq, f"{len(g[0])}x{len(g)}", len(lista_cores(img)), "cores")
vira = lambda i: [l[::-1] for l in i]
FACA = sprite("faca"); PEROLA, ALGA, CORAL = sprite("perola"), sprite("alga"), sprite("coral")
VELHO, VPAS, VAGR = sprite("mergulhador"), sprite("peixe-passivo"), sprite("peixe-agressivo")
TONS = [("#63bde0", "#3f9fd0", "#3590c6"), ("#2f80c2", "#2873b5", "#2266a6"),
        ("#205599", "#1c4d8f", "#194581"), ("#173875", "#142f66", "#102654")]
MARINHO, ESCURECE = hx("#101e46"), (0, .12, .26, .40)
escuro = lambda img, andar: misturar(img, MARINHO, ESCURECE[andar])

# ---- tiles novos: piso de 8 px e parede de 8 px, com as cores dos tiles atuais
TILE = {"k": "#1f1d3d", "d": "#34345c", "n": "#4b4f7d", "m": "#6f7aa3", "u": "#b87f4c", "y": "#e3b96c", "Y": "#f9e6a6", ".": None}
tile = lambda t: [[TILE[c] and hx(TILE[c]) for c in l] for l in t.split()]
PISO = tile("""YYYYYYYYYYYYYYYY yYYYyyyYYYYyyyyY yyyuyyyyyyyyuyyy uyyyyyyuuyyyyyyu uuyyyyuuuuyyyuuu
dmmmmddnmmmmmddn kdnnnkkdnnnnnkkd .kkk...kkkkk..kk""")
PAREDE = tile("""nmmmmmdk nnnnnndk nnnnnddk dddddddk kkkkkkk. mmmnkmdk nnndknnk nnddkndk nddkkddk kkkkkkk. mmmmmnk. nnnnnndk nnnnnndk nnnnnddk ddddddk. kkkkkkk.""")
ROCHA = sprite("rocha")

def agua(T, y0, altura, andar, alto=56):
    """Os três tons do andar com a passagem pontilhada da Sprint 4, encurtados de 80 para 64 px."""
    a, b, c = (hx(t) for t in TONS[andar])
    for y in range(altura):
        for x in range(len(T[0])):
            cor = a
            for t0, para in ((13, b), (38, c)):
                if y >= t0 + 8 or (y >= t0 and (y - t0 + .5) / 8 * 16 > BAYER[y % 4][x % 4]): cor = para
            if 0 <= y0 + y < len(T): T[y0 + y][x] = cor

def paredes(T, topo, andar_da_linha, larg):
    """larg: px visíveis da parede. A borda de dentro é sempre inteira; a tela corta a de fora."""
    for y in range(len(T)):
        l = escuro([PAREDE[(y - topo) % 16]], andar_da_linha(y - topo))[0]
        for i in range(larg):
            if l[8 - larg + i]: T[y][i] = l[8 - larg + i]
            if l[8 - larg + i]: T[y][len(T[0]) - 1 - i] = l[8 - larg + i]

def fase(W, H, agressivo="peixe-agressivo-a", hud=True):
    """W x H é o que a câmera mostra. A área da fase tem 176x320 e fica centrada."""
    T = tela(W, H); topo = (H - 320) // 2; dx = (W - 176) // 2
    for y in range(topo + 64): T[y] = [hx(TONS[0][0])] * W
    for k in range(4): agua(T, topo + 64 + 64 * k, 64, k)
    for y in range(topo + 320, H): T[y] = [hx("#102654")] * W
    paredes(T, topo, lambda y: max(0, min(3, (y - 64) // 64)), 8 - (2 - dx))
    if H > 320:      # acabamento embaixo: rocha do fundo, que escurece até a borda da tela
        for y in range(topo + 320, H):
            for x in range(W):
                T[y][x] = misturar([[ROCHA[(y - topo) % 16][(x - dx) % 16]]], MARINHO, min(.8, .45 + (y - topo - 320) // 8 * .1))[0][0]
    esp = dx + 6      # começo da água
    for k in range(4):
        p = escuro(PISO, k); y0 = topo + 64 * (k + 1) + 56
        for x in range(esp - 1, W - esp + 1):
            for j in range(8):
                c = p[j][(x - dx) % 16] or (escuro([[hx(TILE["d"])]], k)[0][0] if k == 3 else None)
                if c: T[y0 + j][x] = c
    chao = lambda k: topo + 64 * k + 56         # k = 1 a 4
    def pos(img, x, k, alt): por(T, img, dx + x, chao(k) - alt - len(img))
    for img, x, k in ((ALGA, 9, 1), (CORAL, 150, 2), (ALGA, 12, 3), (CORAL, 60, 4), (ALGA, 158, 4)): pos(escuro(img, k - 1), x, k, 0)
    P, A = S["peixe-passivo"], S[agressivo]
    pos(P, 30, 1, 5); pos(vira(P), 116, 1, 31)
    pos(S["protagonista-nadando"], 34, 2, 22); por(T, FACA, dx + 34 + 29, chao(2) - 22 - 24 + 16)
    pos(vira(P), 122, 2, 14)
    pos(P, 26, 3, 29); pos(vira(A), 104, 3, 5)
    pos(A, 16, 4, 20); pos(PEROLA, 126, 4, 8)
    if hud:
        c = TINTA; x0, x1, y0, y1 = esp + 3, W - esp - 4, topo + 3, topo + 59
        for x in range(x0, x1 + 1):
            if (x - x0) % 6 < 4: T[y0][x] = T[y1][x] = c
        for y in range(y0, y1 + 1):
            if (y - y0) % 6 < 4: T[y][x0] = T[y][x1] = c
        texto(T, (W - 102) // 2, topo + 26, "ESPAÇO DO HUD", hx("#1b1a33"), 2)
    return T

def fase_antiga():
    """A fase de hoje em 9:16: andares de 80 px, parede de 18 px e piso de 16 px, com a arte da Sprint 4."""
    W = 180; T = tela(W, 320); areia = sprite("areia")
    for k in range(4):
        f = saida(f"fundo-andar-{k + 1}")
        for y in range(80):
            for x in range(W): T[k * 80 + y][x] = f[y][x % 16]
    for k in range(4):
        for y in range(80):
            for x in range(18):
                T[k * 80 + y][x] = escuro([[ROCHA[(k * 80 + y) % 16][(x - 2) % 16]]], k)[0][0]
                T[k * 80 + y][W - 18 + x] = escuro([[ROCHA[(k * 80 + y) % 16][x % 16]]], k)[0][0]
    for k in range(4):
        for x in range(18, 162, 16): por(T, escuro(areia, k), x, k * 80 + 64)
    pos = lambda img, x, k, alt: por(T, img, x, k * 80 - 16 - alt - len(img))
    for img, x, k in ((ALGA, 24, 1), (CORAL, 140, 1), (CORAL, 28, 2), (ALGA, 150, 2), (ALGA, 36, 3), (CORAL, 130, 3), (CORAL, 62, 4), (ALGA, 150, 4)): pos(escuro(img, k - 1), x, k, 0)
    pos(VPAS, 34, 1, 12); pos(vira(VPAS), 122, 1, 36)
    pos(VELHO, 40, 2, 24); pos(FACA, 60, 2, 26); pos(vira(VPAS), 122, 2, 18)
    pos(VPAS, 34, 3, 36); pos(vira(VAGR), 104, 3, 14)
    pos(VAGR, 30, 4, 26); pos(PEROLA, 118, 4, 8)
    return T

# ---- colisores: (x, y, largura, altura) dentro do desenho, com y a partir do topo
COL = {"protagonista-nadando": (13, 3, 18, 20), "protagonista-parado": (1, 8, 18, 20),
       "peixe-agressivo-a": (8, 5, 26, 21), "peixe-agressivo-b": (7, 4, 21, 16), "peixe-passivo": (6, 4, 18, 13)}
def cobertura(nome):
    img, (x, y, w, h) = S[nome], COL[nome]
    d = {(i, j) for j, l in enumerate(img) for i, c in enumerate(l) if c}; b = {(i, j) for i in range(x, x + w) for j in range(y, y + h)}
    return round(100 * len(d & b) / len(d)), round(100 * len(b - d) / len(b))

def vaga(T, x, y, w, h, cor, e=2):
    for i in range(w):
        for q in range(e): T[y + q][x + i] = T[y + h - 1 - q][x + i] = cor
    for j in range(h):
        for q in range(e): T[y + j][x + q] = T[y + j][x + w - 1 - q] = cor

VERDE, ROSA, AMAR = hx("#a6dc6a"), hx("#ffb3b8"), hx("#f5dc5a")
def esquiva():
    """A e B: o mergulhador passa por cima do agressivo baixo, e por baixo do agressivo alto."""
    E = 8; L = 1080; mg = 28; bloco = 64 * E + 170; T = tela(L, 4 * bloco + 130, PAINEL); info = []
    n = 0
    for letra, nome, ALT in (("A", "peixe-agressivo-a", 2), ("B", "peixe-agressivo-b", 2)):
        for modo in ("por cima", "por baixo"):
            y = 20 + n * bloco; n += 1
            D, F = S["protagonista-nadando"], S[nome]; cd, cf = COL["protagonista-nadando"], COL[nome]
            q = tela(128, 64); agua(q, 0, 64, 2)
            for x in range(128):
                for j in range(8):
                    c = escuro(PISO, 2)[j][x % 16]
                    if c: q[56 + j][x] = c
            fy = 56 - ALT - len(F) if modo == "por cima" else ALT
            dy = 0 if modo == "por cima" else 56 - len(D)
            fx, dx_ = 46, 44
            por(q, F, fx, fy); por(q, D, dx_, dy)
            texto(T, mg, y, f"{letra}  AGRESSIVO {len(F[0])} X {len(F)}", hx("#ffb84d"), 6)
            texto(T, mg, y + 42, "MERGULHADOR PASSA " + modo.upper(), TINTA, 4)
            oy = y + 74
            for j, l in enumerate(amplia(q, E)): T[oy + j][mg:mg + 1024] = l
            dtop, dbase = dy + cd[1], dy + cd[1] + cd[3]; ftop, fbase = fy + cf[1], fy + cf[1] + cf[3]
            vaga(T, mg + (dx_ + cd[0]) * E, oy + dtop * E, cd[2] * E, cd[3] * E, VERDE, 4)
            vaga(T, mg + (fx + cf[0]) * E, oy + ftop * E, cf[2] * E, cf[3] * E, ROSA, 4)
            a, b = (dbase, ftop) if modo == "por cima" else (fbase, dtop)
            dd = (fy - dy - len(D)) if modo == "por cima" else (dy - fy - len(F))
            X = mg + 92 * E
            caixa(T, X, oy + a * E, 6, (b - a) * E, AMAR)
            for yy in (a * E, b * E - 4): caixa(T, X - 16, oy + yy, 38, 4, AMAR)
            my = oy + (a + b) * E // 2
            texto(T, X + 34, my - 28, f"FOLGA {b - a} PX", AMAR, 5); texto(T, X + 34, my + 6, "ENTRE COLISORES", AMAR, 3)
            texto(T, X + 34, my + 28, f"DESENHOS {dd} PX", TINTA, 3)
            info.append((letra, modo, "colisores", b - a, "desenhos", dd))
    y = 20 + 4 * bloco
    caixa(T, mg, y, 30, 18, VERDE); texto(T, mg + 44, y, "COLISOR DO MERGULHADOR 18 X 20", TINTA, 4)
    caixa(T, mg, y + 34, 30, 18, ROSA); texto(T, mg + 44, y + 34, "COLISOR DO AGRESSIVO  A 26 X 21  B 21 X 16", TINTA, 4)
    texto(T, mg, y + 70, "ANDAR DE 56 PX LIVRES", APAGADO, 4)
    png(f"{AQUI}/esquiva.png", T); return info

def topete():
    E = 10; L = 1080; mg = 24; w = (L - 3 * mg) // 2; h = 2 * 28 * E + 110
    T = tela(L, 2 * (h + 70) + 30, PAINEL)
    orig = {p: cores(*ler(f"{ARTE}/protagonista/opcao-2-topete-{p}.txt")) for p in ("parado", "nadando")}
    novo = {p: S["protagonista-" + p] for p in orig}
    for r, (andar, cor) in enumerate(((1, "#3f9fd0"), (4, "#142f66"))):
        for q, (rot, d) in enumerate((("ORIGINAL", orig), ("AJUSTADA", novo))):
            x, y = mg + q * (w + mg), 24 + r * (h + 70)
            texto(T, x, y, rot, hx("#ffb84d"), 6); texto(T, x + w - 130, y + 6, f"ANDAR {andar}", TINTA, 4)
            caixa(T, x, y + 44, w, h, hx(cor)); py = y + 56
            for p in ("parado", "nadando"):
                a = amplia(d[p], E); por(T, a, x + (w - len(a[0])) // 2, py + 28 * E - len(a)); py += 28 * E + 10
            texto(T, x + 10, y + 44 + h - 28, "TAMANHO REAL", TINTA, 2)
            por(T, d["parado"], x + 130, y + 44 + h - 34); por(T, d["nadando"], x + 170, y + 44 + h - 32)
    png(f"{AQUI}/topete-antes-depois.png", T)

def antes_depois():
    E = 3; A, B = amplia(fase_antiga(), E), amplia(fase(180, 320), E); mg = 24
    T = tela(3 * mg + 1080, 320 * E + 90, PAINEL)
    for x, rot, sub, im in ((mg, "HOJE", "ANDAR 80  PAREDE 18  PISO 16", A), (2 * mg + 540, "NOVA", "ANDAR 64  PAREDE 8  PISO 8", B)):
        texto(T, x, 14, rot, hx("#ffb84d"), 7); texto(T, x + 130, 26, sub, TINTA, 3)
        for j, l in enumerate(im): T[66 + j][x:x + 540] = l
    png(f"{AQUI}/antes-depois.png", T)

def contraste_andares():
    """Os sprites novos nos quatro fundos, para conferir se todos se destacam."""
    T = tela(170, 4 * 36)
    for k in range(4):
        agua(T, k * 36, 36, k); x = 3
        for n in ("protagonista-parado", "protagonista-nadando", "peixe-passivo", "peixe-agressivo-a", "peixe-agressivo-b"):
            por(T, S[n], x, k * 36 + 33 - len(S[n])); x += len(S[n][0]) + 5
    png(f"{AQUI}/contraste-andares.png", T, 6)

if __name__ == "__main__":
    png(f"{AQUI}/tile-piso.png", PISO); png(f"{AQUI}/tile-parede.png", PAREDE)
    png(f"{AQUI}/fase-9x16.png", fase(180, 320), 4)
    png(f"{AQUI}/fase-9x20.png", fase(176, 391), 4)
    png(f"{AQUI}/fase-9x16-agressivo-b.png", fase(180, 320, "peixe-agressivo-b"), 4)
    antes_depois(); topete(); contraste_andares()
    for l in esquiva(): print(*l)
    for n in COL: print(n, "colisor", COL[n], "cobre %d%% do desenho, %d%% do colisor vazio" % cobertura(n))
