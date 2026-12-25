"""Amostras das armas na mão do mergulhador (DIVE-114). Uso: python -X utf8 -B amostras.py. Só lê Assets/ e animacoes.json; grava em amostras/.

- <arma>-direita.png (água clara) e <arma>-esquerda.png (água escura): uma linha por animação, na ordem parado, nadando,
  braçada, mergulho, ataque de hoje, dano e ataque proposto. O retângulo é a área real do golpe.
- recarga.png: faca e as três armas (linhas) com 0%, 50% e 100% de recarga, na água clara e na escura.
- recarga-proposta.png: o mesmo, com a carga começando na borda da mão em vez do fim do cabo, que fica escondido.
- lado-a-lado.png: as quatro, prontas, parado, nadando e na braçada.
"""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI); RAIZ = os.path.dirname(ARTE)
sys.path[:0] = [f"{ARTE}/ferramentas", f"{ARTE}/icones"]
from pixels import png, hx, ler, cores
from tela import abrir
PERS = f"{RAIZ}/Assets/Sprites/Personagens"
os.makedirs(f"{AQUI}/amostras", exist_ok=True)
CORPO, ANIM = abrir(f"{PERS}/mergulhador.png"), json.load(open(f"{ARTE}/animacoes.json", encoding="utf-8"))["mergulhador"]["animacoes"]
DADOS = json.load(open(f"{AQUI}/armas.json", encoding="utf-8"))
QW, QH = 120, 88
CLARA, ESCURA, AREA = hx("#3f9fd0"), hx("#142f66"), hx("#ff7a5c")
MENOR, MAIOR = ((0.65, 0.125), (1.3, 0.9)), ((0.95, 0.125), (1.9, 1.3))       # centro e tamanho do golpe, das ConfigArma
# nome: (desenho, pivô em pixels, golpe)
ARMAS = {"faca": (abrir(f"{PERS}/faca.png"), (12, 6), MENOR)}
for n, d in DADOS.items():
    ARMAS[n] = (cores(*ler(f"{AQUI}/{n}.txt")), d["pivo_px"], MAIOR if n.startswith("tridente") else MENOR)
# Ataque proposto: recua e estoca até o ponto do nado, em vez de passar 5 px do jogo dele. Em pixels do jogo.
NADO = ANIM["nadando"]["faca_px"][0]
PROPOSTO = {"quadros": ANIM["ataque"]["quadros"], "faca_px": [[round(NADO[0] + d, 3), NADO[1]] for d in (-5, 0, -2)]}
LINHAS = [(n, ANIM[n]) for n in ("parado", "nadando", "bracada", "mergulho", "ataque", "dano")] + [("ataque proposto", PROPOSTO)]
X0, Y0, W, H = 2, 1, 124, 80                                                 # recorte do quadro que aparece

def cena(arma, quadro, faca_px, lado=1, carga=1.0, fundo=CLARA, area=True, S=3, inicio=0):
    """Um quadro ampliado S vezes. A arma cai na fração de pixel, como no jogo, atrás do corpo (ordem 10 contra 11)."""
    img, (px, py), ((gx, gy), (gw, gh)) = ARMAS[arma]
    T = [[fundo] * (W * S) for _ in range(H * S)]
    def bloco(x, y, c):
        for b in range(S):
            for a in range(S):
                i, j = round((x - X0) * S) + a, round((y - Y0) * S) + b
                if 0 <= i < W * S and 0 <= j < H * S: T[j][i] = c
    ox, oy = QW / 2 + faca_px[0] * 2 - px, QH / 2 - faca_px[1] * 2 - py
    larg = len(img[0]); cheias = larg if carga >= 1 else min(inicio + math.floor(carga * (larg - inicio)), larg - 1)
    for y, l in enumerate(img):
        for x, c in enumerate(l):
            if c: bloco(ox + x, oy + y, c if x < cheias else (round(c[0] * .3), round(c[1] * .3), round(c[2] * .4), 255))
    qx, qy = quadro % 6 * QW, quadro // 6 * QH
    for y in range(QH):
        for x, c in enumerate(CORPO[qy + y][qx:qx + QW]):
            if c: bloco(x, y, c)
    if area:
        e, d = (round((QW / 2 + (gx + s * gw / 2) * 32 - X0) * S) for s in (-1, 1)); t, b = (round((QH / 2 - (gy + s * gh / 2) * 32 - Y0) * S) for s in (1, -1))
        for i in range(e, d + 1):
            for j in (t, b):
                if 0 <= i < W * S and 0 <= j < H * S: T[j][i] = AREA
        for j in range(t, b + 1):
            for i in (e, d):
                if 0 <= i < W * S and 0 <= j < H * S: T[j][i] = AREA
    return T if lado == 1 else [l[::-1] for l in T]

def montar(linhas, S=3, vao=6):
    """Junta as cenas numa prancha com vãos escuros."""
    cinza = hx("#1b1a33"); larg = max(len(l) for l in linhas) * (W * S + vao) - vao; r = []
    for l in linhas:
        for y in range(H * S): r.append((sum((c[y] + [cinza] * vao for c in l), []) + [cinza] * larg)[:larg])
        r += [[cinza] * larg for _ in range(vao)]
    return r[:-vao]

for arma in ARMAS:
    for lado, nome, fundo in ((1, "direita", CLARA), (-1, "esquerda", ESCURA)):
        png(f"{AQUI}/amostras/{arma}-{nome}.png", montar([[cena(arma, q, f, lado, fundo=fundo) for q, f in zip(a["quadros"], a["faca_px"])] for _, a in LINHAS]))
q, f = ANIM["nadando"]["quadros"][0], NADO
png(f"{AQUI}/amostras/recarga.png", montar([[cena(a, q, f, carga=c, fundo=b, area=False) for b in (CLARA, ESCURA) for c in (0, .5, 1)] for a in ARMAS]))
png(f"{AQUI}/amostras/recarga-proposta.png", montar([[cena(a, q, f, carga=c, fundo=b, area=False, inicio=DADOS[a]["inicio_da_carga"] if a in DADOS else 8)
                                                      for b in (CLARA, ESCURA) for c in (0, .5, 1)] for a in ARMAS]))
png(f"{AQUI}/amostras/lado-a-lado.png", montar([[cena(a, ANIM[n]["quadros"][0], ANIM[n]["faca_px"][0], fundo=b, area=False, S=4) for b in (CLARA, ESCURA) for n in ("parado", "nadando", "bracada")] for a in ARMAS], 4))
# Folga entre o desenho e a área do golpe, em pixels da imagem; negativo = o desenho passa da área.
for arma, (img, (px, py), ((gx, gy), (gw, gh))) in ARMAS.items():
    print(arma)
    ys = [y for y, l in enumerate(img) if any(l)]; dir_ = max(x for l in img for x, c in enumerate(l) if c) + 1
    for n, a in LINHAS:
        fs = a["faca_px"]
        print(f"  {n:16} ponta {min((gx + gw / 2) * 32 - (x * 2 - px + dir_) for x, _ in fs):6.1f}"
              f"  cima {min((gy + gh / 2) * 32 - (y * 2 + py - ys[0]) for _, y in fs):6.1f}  baixo {min((y * 2 + py - ys[-1] - 1) - (gy - gh / 2) * 32 for _, y in fs):6.1f}")
