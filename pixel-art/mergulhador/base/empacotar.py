"""Monta as folhas que o jogo lê, em jogo/: mergulhador.png, mergulhador-praia.png, faca.png, animacoes.json e entrada.json.
Uso: python -X utf8 -B empacotar.py (depois de gerar.py parado|nadando|bracada). Não redesenha nada: só reaproveita as poses.

Poses que o usuário ainda não gerou ficam com um quadro provisório, marcado em PROVISORIO, para trocar quando chegar a imagem.
"""
import json, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from recortar import AQUI, QW, QH, CX, CY, CW, CH
A = os.path.dirname(os.path.dirname(AQUI)); sys.path[:0] = [os.path.join(A, "ferramentas"), os.path.join(A, "icones")]
from pixels import png, ler, cores; from tela import abrir
ESCALA = 6                      # as poses são montadas a 6 px da imagem por px do jogo (96 por unidade)
REDUZ = 3                       # e saem a 2 (32 por unidade), decisão do usuário de 21/12/2026: a 96 destoava do resto
FINAL = ESCALA // REDUZ
COLUNAS = 6                     # folha em grade, para não passar de 4096 px de largura
SAIDA = os.path.join(AQUI, "jogo"); os.makedirs(SAIDA, exist_ok=True)
def reduzir(q, f=REDUZ):
    """Cada bloco f x f vira a cor que mais aparece nele (nunca a média, que borraria); vazio se a maior parte é vazia."""
    r = []
    for j in range(len(q) // f):
        l = []
        for i in range(len(q[0]) // f):
            c = [q[j * f + b][i * f + a] for b in range(f) for a in range(f)]; cheios = [tuple(p) for p in c if p and p[3]]
            l.append(Counter(cheios).most_common(1)[0][0] if len(cheios) * 2 > len(c) else None)
        r.append(l)
    return r
corta = lambda f: [[l[i:i + QW] for l in f] for i in range(0, len(f[0]), QW)]
P, N, B = (corta(abrir(f"{AQUI}/{n}.png")) for n in ("parado", "nadando", "bracada"))
# No nado e na braçada a cabeça aparece de lado e o cabelo mede mais largo: igualar pelo cabelo deixou o corpo ~15% maior
# que de pé. O usuário escolheu 85% em 21/12/2026. Reduz em volta do centro do quadro, que é o centro do colisor.
NADO = 0.85
def encolher(q, k=NADO):
    cx, cy = CX + CW / 2, CY + CH / 2; r = [[None] * QW for _ in range(QH)]
    for y in range(QH):
        for x in range(QW):
            sx, sy = round(cx + (x - cx) / k), round(cy + (y - cy) / k)
            if 0 <= sx < QW and 0 <= sy < QH: r[y][x] = q[sy][sx]
    return r
N, B = [encolher(q) for q in N], [encolher(q) for q in B]
topo = min(y for y, l in enumerate(P[0]) if any(l)); corte = topo + 2 * 60
P1 = [[None] * QW] * 2 + P[0][:corte] + P[0][corte + 2:]            # respiração: mesma arte, tronco 2 px abaixo
vira = lambda q: q[::-1]                                             # de cabeça para baixo, sem redesenhar
def mover(q, dx, dy):
    r = [[None] * QW for _ in range(QH)]
    for y, l in enumerate(q):
        for x, c in enumerate(l):
            if c and 0 <= x + dx < QW and 0 <= y + dy < QH: r[y + dy][x + dx] = c
    return r
def punho(q):
    x = max(i for l in q for i, c in enumerate(l) if c); ys = [y for y, l in enumerate(q) if any(l[x - 14:x + 1])]
    return x - 31, (min(ys) + max(ys)) // 2
# Faca a 75% do desenho (96x48 a 6x vira 72x36, e 24x12 na folha): grande perto dele, decisão do usuário de 21/12/2026.
FACA = 0.75
def faca_px(lugar):
    """Centro da faca em pixels do jogo, a partir do centro do quadro, y para cima. `lugar` é o canto esquerdo da faca inteira
    (96 de largura, cabo 31 px atrás do punho); a menor mantém o punho no mesmo ponto do cabo."""
    x, y = lugar; cx = x + 31 * (1 - FACA) + 48 * FACA
    return [round((cx - QW / 2) / ESCALA, 3), round((QH / 2 - y) / ESCALA, 3)]
N6 = [N[i] for i in (0, 1, 2, 5, 4, 3)]
PARADO = (184, 146)
# No ataque a arma recua e volta, sem passar do punho: a ponta não sai do alcance real do golpe (DIVE-114).
# nome: (fps, repete, quadros, lugar da faca ou None, ordem de reprodução)
ANIM = {
    "parado": (4, True, [P[0], P[0], P1, P1], [PARADO, PARADO, (184, 148), (184, 148)], None),
    "nadando": (8, True, N6, [punho(q) for q in N6], None),
    "bracada": (10, False, [B[1], B[2], B[3], B[3]], [punho(q) for q in (B[1], B[2], B[3], B[3])], None),
    "mergulho": (8, True, [N6[0], N6[1], N6[2]], [punho(q) for q in N6[:3]], [0, 1, 2, 1]),
    "ataque": (12, False, [N6[0]] * 3, [(punho(N6[0])[0] + dx, punho(N6[0])[1]) for dx in (-30, 0, -12)], None),
    "dano": (8, False, [N6[0], N6[3]], [punho(N6[0]), punho(N6[3])], None),
    "morto": (1, False, [vira(N6[0])], [None], None),
}
PROVISORIO = {"mergulho": "quadros do nado", "ataque": "nado parado, só a faca avança", "dano": "quadros do nado (a Vida já pisca)", "morto": "nado de cabeça para baixo"}
# Calção vermelho, pedido do usuário de 21/12/2026. O laranja do calção também aparece no cabelo, então a troca é por
# região: parte da estampa amarela, que só existe no calção, e se espalha pelos tons do calção até a pele e o contorno.
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
VERMELHO = {hx(a): hx(b) for a, b in (("#f4db5a", "#f2645a"), ("#f4923d", "#ef4a3f"), ("#fa8022", "#d8282e"), ("#c33a39", "#8e1a2a"))}
def calcao_vermelho(q):
    W, H = len(q[0]), len(q); vis = {(x, y) for y in range(H) for x in range(W) if q[y][x] and q[y][x][:3] == hx("#f4db5a")}
    pilha = list(vis)
    while pilha:
        x, y = pilha.pop()
        for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= a < W and 0 <= b < H and (a, b) not in vis and q[b][a] and q[b][a][:3] in VERMELHO: vis.add((a, b)); pilha.append((a, b))
    r = [l[:] for l in q]
    for x, y in vis: r[y][x] = VERMELHO[q[y][x][:3]] + tuple(q[y][x][3:])
    return r, len(vis)
def grade(qs):
    """Folha final: cada quadro reduzido para a escala do jogo, com o calção vermelho, e posto na grade."""
    qs = [reduzir(q) for q in qs]; feitos = [calcao_vermelho(q) for q in qs]; qs = [q for q, _ in feitos]
    sem = [i for i, (q, n) in enumerate(feitos) if n == 0 and any(c for l in q for c in l)]
    if sem: print("quadros com mergulhador e sem calção achado:", sem)
    w, h = QW // REDUZ, QH // REDUZ
    linhas = (len(qs) + COLUNAS - 1) // COLUNAS; T = [[None] * (w * COLUNAS) for _ in range(h * linhas)]
    for i, q in enumerate(qs):
        x0, y0 = i % COLUNAS * w, i // COLUNAS * h
        for y, l in enumerate(q): T[y0 + y][x0:x0 + w] = l
    return T
todos, info = [], {}
for nome, (fps, repete, qs, facas, ordem) in ANIM.items():
    n0 = len(todos); todos += qs; seq = ordem or list(range(len(qs)))
    info[nome] = {"fps": fps, "repete": repete, "quadros": [n0 + i for i in seq], "faca_px": [facas[i] and faca_px(facas[i]) for i in seq]}
png(f"{SAIDA}/mergulhador.png", grade(todos))
R = lambda *v: [x // REDUZ for x in v]
DADOS = {"mergulhador": {"quadro": R(QW, QH), "colunas": COLUNAS, "escala": FINAL, "colisor_px": R(CX, CY, CW, CH),
                         "ancora_px": R(CX + CW // 2, CY + CH // 2), "animacoes": info}}
json.dump(DADOS, open(f"{SAIDA}/animacoes.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
faca = [[c for c in l for _ in (0, 1)] for l in abrir(f"{os.path.dirname(AQUI)}/alta/faca.png") for _ in (0, 1)]; png(f"{SAIDA}/faca.png", reduzir(faca, round(REDUZ / FACA)))

# ---- praia: de pé, e a entrada na água com o respingo da folha do usuário (2x a grade dele)
AGUA = CY + CH                  # a água fica na base do colisor, como antes
def respingo(nome):
    pal, g = ler(f"{os.path.dirname(AQUI)}/alta/extraido/{nome}.txt"); img = cores(pal, g)
    return [[c for c in l for _ in (0, 1)] for l in img for _ in (0, 1)]
def com_agua(q, agua=None, corta=True):
    r = [l[:] if not corta or y < AGUA else [None] * QW for y, l in enumerate(q)]
    if agua:
        x0 = QW // 2 - len(agua[0]) // 2; y0 = AGUA - len(agua) + 6
        for j, l in enumerate(agua):
            for i, c in enumerate(l):
                if c and 0 <= y0 + j < QH: r[y0 + j][x0 + i] = c
    return r
mergulha = vira(B[2])           # a braçada de cabeça para baixo faz o mergulho de cabeça
ENTRADA = [("agacha", P1), ("salta", B[1]), ("vira", N6[0]), ("cabeca na agua", com_agua(mover(mergulha, 0, 0), respingo("respingo-1"))),
           ("pernas", com_agua(mover(mergulha, 0, 55), respingo("respingo-3"))), ("respingo", com_agua([[None] * QW] * QH, respingo("respingo-4"))),
           ("anel", com_agua([[None] * QW] * QH, respingo("anel")))]
praia = [P[0], P1] + [q for _, q in ENTRADA]
png(f"{SAIDA}/mergulhador-praia.png", grade(praia))
velho = json.load(open(f"{A}/protagonista/animacoes/entrada.json", encoding="utf-8"))
# O cenário põe a peça pelo canto de cima à esquerda: o quadro novo tem 60x44 px do jogo contra 48x40, então o canto
# recua 6 e 2 px para o centro ficar no mesmo lugar.
dx, dy = (QW // ESCALA - velho["quadro"][0]) // 2, (QH // ESCALA - velho["quadro"][1]) // 2
PRAIA = {**velho, "quadro": R(QW, QH), "colunas": COLUNAS, "escala": FINAL, "colisor_px": R(CX, CY, CW, CH), "linha_da_agua_no_quadro": AGUA // REDUZ,
         "parado_xy": [velho["parado_xy"][0] - dx, velho["parado_xy"][1] - dy], "caminho_xy": [[x - dx, y - dy] for x, y in velho["caminho_xy"]],
         "nomes": [n for n, _ in ENTRADA]}
json.dump(PRAIA, open(f"{SAIDA}/entrada.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print(len(todos), "quadros no jogo,", len(praia), "na praia; provisórios:", PROVISORIO)
