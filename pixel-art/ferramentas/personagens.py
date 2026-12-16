"""Leva o mergulhador e a faca para Assets/Sprites, monta os quadros dos peixes e grava o animacoes.json.

O mergulhador é desenhado em protagonista/animacoes/ (montar_folhas.py). Aqui ele só é copiado.

Uso: python personagens.py [previa-dos-peixes.png]
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixels import ler, cores, png, folha, pasta, ARTE as R
SAIDA = pasta("Sprites", "Personagens")

# ---- mergulhador e faca
PROTAGONISTA = f"{R}/protagonista/animacoes"
shutil.copyfile(f"{PROTAGONISTA}/topete-folha.png", f"{SAIDA}/mergulhador.png")
shutil.copyfile(f"{PROTAGONISTA}/faca.png", f"{SAIDA}/faca.png")
info = {"mergulhador": json.load(open(f"{PROTAGONISTA}/animacoes.json", encoding="utf-8"))["mergulhador"]}

# ---- peixes
def cauda(g, col, quanto):
    """Encurta a cauda tirando colunas, como se ela virasse para o fundo."""
    fora = {col - 1 - i for i in range(quanto)}
    return ["." * quanto + "".join(c for x, c in enumerate(l) if x not in fora) for l in g]
def boca_aberta(g, col, lin):
    alto = len(g) + 1
    sai = [["."] * len(g[0]) for _ in range(alto)]
    for y, l in enumerate(g):
        for x, c in enumerate(l):
            if c == ".": continue
            sai[y + (1 if y >= lin and x >= col else 0)][x] = c
    for x in range(col, len(g[0])):
        if sai[lin][x] == "." and g[lin][x] != ".": sai[lin][x] = "k"
    return ["".join(l) for l in sai]
def peixe(nome, quadro_wh, quadros, dano, fps):
    p, g = ler(f"{R}/sprites/{nome}.txt")
    p["W"] = (255, 255, 255, 255)
    w, h = quadro_wh
    def enq(x):
        ox, oy = (w - len(x[0])) // 2, (h - len(g)) // 2
        s = [["."] * w for _ in range(h)]
        for j, l in enumerate(x):
            for i, c in enumerate(l): s[j + oy][i + ox] = c
        return cores(p, s)
    qs = [enq(q) for q in quadros(g)] + [enq(q) for q in dano(g)]
    n = len(quadros(g)); m = len(dano(g))
    info[nome] = {"quadro": [w, h], "animacoes": {
        "nadando": {"fps": fps, "repete": True, "quadros": list(range(n))},
        "dano": {"fps": 10, "repete": False, "quadros": list(range(n, n + m))}}}
    png(f"{SAIDA}/{nome}.png", folha(qs)); return qs
branco = lambda g: ["".join(c if c in ".k" else "W" for c in l) for l in g]
def olho_x(g, x, y):
    s = [list(l) for l in g]
    for dx, dy in ((0, 0), (2, 0), (1, 1), (0, 2), (2, 2)): s[y + dy][x + dx] = "k"
    for dx, dy in ((1, 0), (0, 1), (2, 1), (1, 2)): s[y + dy][x + dx] = "w"
    return ["".join(l) for l in s]
P = peixe("peixe-passivo", (20, 16), lambda g: [g, cauda(g, 3, 1), cauda(g, 3, 2), cauda(g, 3, 1)],
          lambda g: [branco(g), olho_x(g, 10, 4), olho_x(g, 10, 4)[::-1]], 6)
G = peixe("peixe-agressivo", (20, 16), lambda g: [g, cauda(g, 4, 1), boca_aberta(cauda(g, 4, 2), 8, 9), boca_aberta(cauda(g, 4, 1), 8, 9)],
          lambda g: [branco(g), olho_x(g, 12, 4), olho_x(g, 12, 4)[::-1]], 8)
json.dump(info, open(f"{R}/animacoes.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# ---- prévia dos peixes
if len(sys.argv) > 1:
    linhas, larg = [], 7 * 24
    for qs in (P, G):
        faixa = [[None] * larg for _ in range(18)]
        for i, q in enumerate(qs):
            for y, l in enumerate(q):
                for x, c in enumerate(l):
                    if c: faixa[y][i * 24 + x] = c
        linhas += faixa
    png(sys.argv[1], linhas, 5, (40, 115, 181, 255))
