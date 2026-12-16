"""Gera as opções de protagonista (txt, png, svg), comparacao.png e no-andar.png. Uso: python -X utf8 gerar.py"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "icones"))
from tela import *
from opcoes import COR, OPCOES

def montar(pecas):
    """Cola as peças de trás para a frente, com contorno só nos quatro lados para não sobrar canto em L."""
    P = 12; g = [["."] * 70 for _ in range(60)]
    for x0, y0, txt, *semk in pecas:
        px = {(x0 + i + P, y0 + j + P): c for j, l in enumerate(txt.strip("\n").split("\n")) for i, c in enumerate(l) if c != "."}
        if not semk:
            for x, y in px:
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + a, y + b) not in px: g[y + b][x + a] = "k"
        for (x, y), c in px.items(): g[y][x] = c
    ys = [y for y, l in enumerate(g) if set(l) != {"."}]; xs = [x for l in g for x, c in enumerate(l) if c != "."]
    return ["".join(l[min(xs):max(xs) + 1]) for l in g[min(ys):max(ys) + 1]]

IMG = {}
def gerar():
    for n, (arq, nome, poses) in enumerate(OPCOES, 1):
        for pose, pecas in poses.items():
            if not pecas: continue
            g = montar(pecas); usa = sorted({c for l in g for c in l if c != "."})
            base = f"{AQUI}/opcao-{n}-{arq}-{pose}"
            gravar_grade(base + ".txt", f"{nome}, {pose}, {len(g[0])}x{len(g)}, luz de cima à esquerda", [(c, COR[c]) for c in COR if c in usa], g)
            img = cores(*ler(base + ".txt")); png(base + ".png", img); svg(base + ".svg", img)
            IMG[n, pose] = img
            print(n, nome, pose, f"{len(g[0])}x{len(g)}", len(lista_cores(img)), "cores")

# ---- pranchas
FUNDO = {1: hx("#3f9fd0"), 4: hx("#142f66")}
TINTA, PAINEL, APAGADO = hx("#e8f4f2"), hx("#1b1a33"), hx("#8fa3b8")
LETRA = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ",  # letra 3x5 própria, uma linha por dígito octal
 "25755 65656 34443 65556 74647 74644 34553 55755 72227 11152 55655 44447 57755 65555 25552 65644 25563 65655 34216 72222 55557 55552 55775 55255 55222 71247 "
 "25552 26227 61247 61216 55711 74616 34652 71222 25252 25316 00000".split()))
def texto(T, x, y, t, cor, e=1):
    for c in t:
        for j, d in enumerate(LETRA[c]):
            for i in range(3):
                if int(d) >> (2 - i) & 1:
                    for a in range(e):
                        for b in range(e): T[y + j * e + a][x + i * e + b] = cor
        x += 4 * e
def amplia(img, e): return [[c for c in l for _ in range(e)] for l in img for _ in range(e)]
def caixa(T, x, y, w, h, cor):
    for j in range(y, y + h): T[j][x:x + w] = [cor] * w
preto = lambda img: [[c and (0, 0, 0, 255) for c in l] for l in img]

def comparacao():
    """Vertical, 1080 de largura: cada opção x8 sobre os dois fundos e em tamanho real, depois a arte atual."""
    E, L = 8, 1080; mg = 24; w = (L - mg * 3) // 2; h = 2 * 28 * E + 72; bloco = h + 190
    T = tela(L, 60 + bloco * 3 + 470, PAINEL)
    for n, (_, nome, _) in enumerate(OPCOES, 1):
        y = 30 + bloco * (n - 1)
        texto(T, mg, y, f"{n} {nome.upper()}", hx("#ffb84d"), 8)
        for q, andar in enumerate((1, 4)):
            x = mg + q * (w + mg); caixa(T, x, y + 56, w, h + 60, FUNDO[andar])
            texto(T, x + 10, y + 66, f"ANDAR {andar}", TINTA, 3)
            py = y + 92
            for pose in ("parado", "nadando"):
                a = amplia(IMG[n, pose], E)
                por(T, a, x + (w - len(a[0])) // 2, py + 28 * E - len(a)); py += 28 * E + 16
            texto(T, x + 10, y + 56 + h + 60 - 25, "TAMANHO REAL", TINTA, 2)
            px = x + 130
            for pose in ("parado", "nadando"):
                por(T, IMG[n, pose], px, y + 56 + h + 60 - 6 - len(IMG[n, pose])); px += 44
            for pose in ("parado", "nadando"):
                por(T, preto(IMG[n, pose]), px + 20, y + 56 + h + 60 - 6 - len(IMG[n, pose])); px += 44
    y = 30 + bloco * 3
    caixa(T, mg, y, L - 2 * mg, 3, APAGADO)
    texto(T, mg, y + 22, "APENAS PARA COMPARAR TAMANHO", APAGADO, 4)
    texto(T, mg, y + 52, "ARTE ATUAL DO JOGO", APAGADO, 3)
    caixa(T, mg, y + 80, L - 2 * mg, 330, FUNDO[1]); x = mg + 16
    for rot, img in (("MERGULHADOR ATUAL", sprite("mergulhador")), ("PEIXE PASSIVO", sprite("peixe-passivo")), ("PEIXE AGRESSIVO", sprite("peixe-agressivo"))):
        a = amplia(img, E); por(T, a, x, y + 290 - len(a)); texto(T, x, y + 306, rot, TINTA, 3)
        por(T, img, x, y + 372 - len(img) // 2 - 8); x += len(a[0]) + 110 if rot[0] == "M" else len(a[0]) + 90
    png(f"{AQUI}/comparacao.png", T)

ESCURO = {1: 0, 4: .40}
def andar_jogo(n, prof):
    """Tela 180x320 com cinco andares de 56 px livres e piso de 8 px."""
    fundo = saida(f"fundo-andar-{prof}"); T = [[fundo[y % 64][x % len(fundo[0])] for x in range(180)] for y in range(320)]
    areia = misturar(sprite("areia"), hx("#101e46"), ESCURO[prof]); rocha = misturar(sprite("rocha"), hx("#101e46"), ESCURO[prof])
    for k in range(5):
        for x in range(0, 180, 16): por(T, recorte(areia, 0, 0, 16, 8), x, k * 64 + 56)
        for y in range(0, 56, 16):
            for x in (-8, 172): por(T, recorte(rocha, 0, 0, 16, min(16, 56 - y)), x, k * 64 + y)
    chao = lambda img, x, k, alto=0, vira=False: por(T, [l[::-1] for l in img] if vira else img, x, k * 64 + 56 - alto - len(img))
    P, A = sprite("peixe-passivo"), sprite("peixe-agressivo")
    chao(P, 120, 0, 24); chao(A, 40, 0, 12, False)
    chao(IMG[n, "nadando"], 34, 1, 16); chao(P, 130, 1, 20, True)
    chao(IMG[n, "parado"], 50, 2); chao(A, 124, 2, 10, True)
    chao(IMG[n, "nadando"], 96, 3, 14, True); chao(A, 34, 3, 18)
    chao(IMG[n, "parado"], 110, 4, 0, True); chao(P, 40, 4, 26)
    return T
def no_andar():
    """Três opções por linha, andar 1 em cima e andar 4 embaixo, tela x3."""
    E = 3; w, h = 180 * E, 320 * E; mg = 24; topo = 60
    T = tela(mg + 3 * (w + mg), 2 * (h + topo) + mg, PAINEL)
    for r, prof in enumerate((1, 4)):
        for n, (_, nome, _) in enumerate(OPCOES, 1):
            x, y = mg + (n - 1) * (w + mg), r * (h + topo)
            texto(T, x, y + 18, f"{n} {nome.upper()}", hx("#ffb84d"), 5); texto(T, x + w - 84, y + 24, f"ANDAR {prof}", TINTA, 3)
            for j, l in enumerate(amplia(andar_jogo(n, prof), E)): T[y + topo + j][x:x + w] = l
    png(f"{AQUI}/no-andar.png", T)

if __name__ == "__main__":
    gerar(); comparacao(); no_andar()
