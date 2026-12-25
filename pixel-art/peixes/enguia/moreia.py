"""Moreia da A2 em movimento: 4 quadros de nado, 4 de aviso, 3 de choque e 3 de derrota. Quadro de 128x64, pivô no centro.

O corpo, com a boca, é pintado uma vez, na pose aprovada, e cada coluna dele sobe ou desce inteira. Da coluna 88
para a frente (guelra, olho e boca) nada se mexe. A crista é redesenhada na mesma onda. No aviso e no choque ela para.
"""
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "comum"))
from motor_a2 import *
from direcao_a2 import olho, DENTE, BOCA
W, H = 128, 64; VOLTA = 2 * math.pi; CX, CY = 64, 32
C = ["#143c4e", "#1f6468", "#2f9480", "#63c48c", "#b9ec9f"]; P = ["#5f9a80", "#a9c884", "#e6eaa6"]; F = ["#143c4e", "#c25a2c", "#f0953c", "#ffd05c"]
igual = lambda x, y: (x, y)
def leva(f, pts): return [(*f(p[0], p[1]), *p[2:]) for p in pts]
def giro(cx, cy, graus, sx=1.0, sy=1.0):
    c, s = math.cos(math.radians(graus)), math.sin(math.radians(graus))
    return lambda x, y: (cx + (x - cx) * sx * c - (y - cy) * sy * s, cy + (x - cx) * sx * s + (y - cy) * sy * c)
CABECA, PONTA = 88, 12
def onda(x, fase, forca=6.0):
    """A onda corre da cabeça para o rabo e cresce até a ponta."""
    u = max(0.0, (CABECA - x) / (CABECA - PONTA)); return forca * u ** 1.25 * math.sin(fase - 3.6 * u)

EIXO = [(12, 25, 1), (20, 32, 3.4), (32, 37, 5.4), (46, 37, 7), (59, 33, 8), (72, 30, 8.8), (85, 30, 9.4), (95, 31, 9.4)]
CAB = [(84, 21), (94, 19), (103, 20), (110, 24), (117, 29), (118, 32, 1), (113, 34, 1), (116, 36.5, 1), (110, 41), (102, 43), (90, 41), (82, 36)]
PINTAS = [(24, 34, 1), (31, 35, 1.4), (39, 36, 1.7), (47, 34, 2), (55, 31, 2.1), (63, 29, 2.2), (72, 27, 2.3), (81, 27, 2.2), (68, 34, 1.4), (77, 33, 1.5), (51, 38, 1.4)]

def alisa(m):
    """Tira o dente de 1 coluna que o deslocamento deixa: na borda e nas faixas de luz. A cabeça não entra."""
    m = dict(m)
    for _ in range(2):
        for ponta, s in ((max, 1), (min, -1)):
            b = {}
            for x, y in m: b[x] = ponta(b.get(x, y), y)
            for x in range(min(b) + 1, CABECA):
                if x + 1 not in b or x not in b or x - 1 not in b: continue
                e, c, d = b[x - 1] * s, b[x] * s, b[x + 1] * s
                if c > e and c > d and (x, b[x] - s) in m: m.pop((x, b[x])); b[x] -= s
                elif c < e and c < d: m[x, b[x] + s] = m[x, b[x]]; b[x] += s
        m.update({(x, y): m[x - 1, y] for x, y in m if x < CABECA and (x - 1, y) in m and m[x - 1, y] == m.get((x + 1, y)) != m[x, y]})
    return m

def crista(T, f, cores=F, sobe=0.0, fase=0.0, sinal=1):
    """Faixa do dorso. sobe: quanto ela se arma no aviso e no choque. fase: o babado corre junto com a onda."""
    pts = leva(f, EIXO); c = curva([(p[0], p[1]) for p in pts], False, 14); alto = []
    for i, (x, y) in enumerate(c[:84]):
        a, b = c[max(0, i - 1)], c[i + 1]; q = math.hypot(b[0] - a[0], b[1] - a[1]); k = min(len(pts) - 2, i // 14); g = i / 14 - k
        r = pts[k][2] * (1 - g) + pts[k + 1][2] * g; fim = min(1, i / 16) * min(1, (84 - i) / 12)
        e = r + 1.5 + fim * (2.4 + sobe + (.8 + sobe * .3) * math.sin(i * .5 + fase)); alto.append((x + sinal * (b[1] - a[1]) / q * e, y - sinal * (b[0] - a[0]) / q * e))
    m = set(alisa(dict.fromkeys(cheio(alto + c[:84][::-1]), 1))); T.contorno(m, K, C[0]); T.pinta(m, cores[2]); T.pinta({(x, y) for x, y in m if (x, y - sinal) not in m}, cores[3])
    for i in range(8, 80, 7): T.linha([alto[i], c[i]], cores[1], m, False)

def corpo(T, f, s=1, soma=lambda x, y: -.08, pintas=True):
    m, v, t, lado = tubo(leva(f, EIXO)); cab = forma(*leva(f, CAB)); m2 = m | cab; vc = domo(cab, 12); x0 = f(92, 30)[0]
    v.update({p: vc[p] if p[0] > x0 else (vc[p] + v.get(p, vc[p])) / 2 for p in cab})
    ventre = {p for p in m if lado[p] * s > .42 and p not in cab} | (forma(*leva(f, [(78, 36), (90, 39), (102, 40), (120, 36), (118, 50), (80, 50)])) & m2)
    T.parte(m2, C, v=v, zonas=[(ventre, P, .5)], soma=soma, luz=C[0], rim=P[0])
    if pintas:
        for x, y, r in PINTAS: x, y = (round(q) for q in f(x, y)); T.pinta(elipse(x, y, r + 1, r + 1) & m2, C[1]); T.pinta(elipse(x, y, r, r) & m2, F[3])
    # boca entreaberta: fresta escura e três dentinhos
    T.pinta(reto(*leva(f, [(117, 31.5), (106, 34), (97, 36), (106, 37), (115, 36.5), (112, 34)])) & m2, BOCA)
    T.linha(leva(f, [(118, 32), (106, 33.6), (96, 36.4), (93, 35.5)]), K, m2); T.linha(leva(f, [(97, 36.6), (106, 37.4), (115, 37)]), K, m2)
    for x, y in ((102, 35), (106, 34), (110, 34)):
        x, y = (math.floor(q) for q in f(x + .5, y + .5)); T.pinta({(x, y), (x + 1, y), (x, y + s)}, DENTE)
    return m2
def detalhes(T, f):
    T.linha(leva(f, [(89, 27), (87, 32), (89, 37)]), C[0]); x, y = (math.floor(q) for q in f(113.5, 28.5)); T.pinta({(x, y), (x + 1, y)}, C[0])
def aberto(T): olho(T, 103, 26, 3.4, .64)
def fechado(T, f, cor):
    cx, cy = (math.floor(q) + .5 for q in f(103, 26)); s = 1 if f(0, 1)[1] > f(0, 0)[1] else -1
    m = elipse(cx, cy, 3.4, 3.4); T.contorno(m, C[0]); T.pinta(m, cor); x, y = int(cx), int(cy)
    T.pinta({(x + i, y + s * j) for i, j in ((-2, 0), (-1, 1), (0, 1), (1, 1), (2, 0))}, K)

def base():
    T = Tela(W, H); crista(T, igual); corpo(T, igual); aberto(T); detalhes(T, igual); return T
_C = Tela(W, H); _M = corpo(_C, igual, pintas=False); PELE = {q: _C.p[q] for q in _M}
def dobra(T, fase, forca, cores=F, sobe=0.0, linha=K, luz=C[0]):
    d = lambda x: round(onda(x + .5, fase, forca))
    crista(T, lambda x, y: (x, y + onda(x, fase, forca)), cores, sobe, fase * (1 if forca > 2 else 0))
    m = alisa({(x, y + d(x)): c for (x, y), c in PELE.items()}); T.contorno(set(m), linha, luz)
    for (x, y), c in m.items(): T.por(x, y, c)
    for x, y, r in PINTAS:                                   # cada pinta anda inteira, para não se partir entre colunas
        y += d(x); T.pinta(elipse(x, y, r + 1, r + 1) & set(m), C[1]); T.pinta(elipse(x, y, r, r) & set(m), F[3])
    aberto(T); detalhes(T, igual); return d
def nado(i): T = Tela(W, H); dobra(T, VOLTA * i / 4, 6.0); return T

# ---- a mesma redução de cores em todos os quadros: a da pose aprovada
_b = base(); _antes = dict(_b.p); _b.une().reduz(); TROCA = {_antes[q]: c for q, c in _b.p.items()}; FINAIS = sorted(set(TROCA.values()))
def pronto(T):
    dist = lambda a, b: sum((i - j) ** 2 for i, j in zip(rgb(a), rgb(b)))
    v = lambda c: TROCA.get(c) or min(FINAIS, key=lambda d: dist(c, d))
    T.p = {q: v(c) for q, c in T.p.items()}; T.linhas = {v(c) for c in T.linhas}; return T.limpa()
BASE = pronto(base()); NADO = [pronto(nado(i)) for i in range(4)]

# ---- luz elétrica, desenhada por cima do quadro pronto
def troca(T, mapa): T.p = {q: mapa.get(c, c) for q, c in T.p.items()}; T.linhas = {mapa.get(c, c) for c in T.linhas}
def faisca(T, x, y, ang, comp, semente, claro, cor):
    """Raio curto em zigue-zague, que sai da pele: 2 px de largura na raiz e 1 px na ponta."""
    r = random.Random(semente); pts = [(x, y)]; c, s = math.cos(ang), math.sin(ang); n = max(2, round(comp / 3.2)); lado = r.choice((-1, 1))
    for k in range(1, n + 1):
        d = lado * 1.9 * (k < n); lado = -lado; pts.append((x + c * comp * k / n - s * d, y + s * comp * k / n + c * d))
    tr = [p for p in risco(pts, False) if p not in T.p and 12 <= p[1] < 52]
    if len(tr) < 4: return
    for k, (a, b) in enumerate(tr):
        T.p[a, b] = claro
        if k < len(tr) * .6 and (a + 1, b) not in T.p: T.p[a + 1, b] = cor
def estrela(T, x, y, claro, cor, r=2):
    if any((x + a, y + b) in T.p for a in range(-r, r + 1) for b in range(-r, r + 1)): return
    for k in range(1, r + 1):
        for a, b in V4: T.p[x + a * k, y + b * k] = cor
    T.p[x, y] = claro
def aura(T, cor, so=lambda x, y: True):
    """1 px de luz por fora do contorno. O contorno escuro fica, e a silhueta não se perde na água clara."""
    b = {(x + a, y + d) for x, y in T.p for a, d in V4} - set(T.p)
    for x, y in b:
        if so(x, y): T.p[x, y] = cor
def pinta_acesa(T, d, claro, cor, mais):
    for x, y, r in PINTAS:
        y += d(x); vivo = lambda m: {q for q in m if T.p.get(q) and T.p[q] not in (K, C[0])}
        T.pinta(vivo(elipse(x, y, r + 1 + mais, r + 1 + mais)), cor); T.pinta(vivo(elipse(x, y, r + .2 + mais * .5, r + .2 + mais * .5)), claro)

OURO, CREME, CIANO, GELO, BRANCO = "#ffd05c", "#fff6b8", "#7fdcff", "#d2f6ff", "#ffffff"
# de onde saem as faíscas: x, lado (-1 em cima) e abertura do raio. Um grupo por quadro, sem repetir o lugar
SAIDAS = [[(18, -1, .5), (40, -1, .1), (62, -1, .2), (90, 1, .1), (54, 1, -.2), (28, 1, .3)],
          [(28, -1, -.2), (52, -1, .3), (76, -1, 0), (70, 1, .2), (40, 1, -.1), (100, 1, -.2)],
          [(22, -1, .2), (46, -1, -.2), (68, -1, .1), (82, 1, -.2), (60, 1, .2), (32, 1, 0)],
          [(34, -1, 0), (57, -1, -.1), (84, -1, .2), (46, 1, .1), (76, 1, 0), (22, 1, .4)]]
def saidas(T, i, comp, claro, cor):
    for k, (x, lado, abre) in enumerate(SAIDAS[i]):
        ys = [y for a, y in T.p if a == x]; y = min(ys) - 1 if lado < 0 else max(ys) + 1
        faisca(T, x, y, lado * (math.pi / 2 + abre), comp + k % 3, 40 + i * 10 + k, claro, cor)

def aviso(i):
    """Parada, tremendo 1 px. A crista se arma, as pintas acendem e pulsam, e faíscas saem da pele."""
    T = Tela(W, H); d = dobra(T, (0, math.pi)[i % 2], 1.3, sobe=1.7); pronto(T); troca(T, {"#f2b63c": OURO, "#f7f3df": CREME, "#b8712c": "#c25a2c"})
    pinta_acesa(T, d, CREME, OURO, (.3, .9)[i % 2]); silhueta = set(T.p)
    aura(T, OURO, lambda x, y: (x + 13 * i) % 26 < (13 if i % 2 == 0 else 19)); saidas(T, i, 9, CREME, OURO)
    for x, y in ((12, 40), (112, 48), (106, 15), (20, 46)): estrela(T, (x + 7 * i) % 116 + 4, y - i % 2, CREME, OURO)
    return T
def choque(i):
    """Corpo eletrizado: pele um tom acima, crista e pintas brancas, contorno escuro com luz azul por fora, e arcos."""
    T = Tela(W, H); d = dobra(T, (0, math.pi, 0)[i], .9, sobe=2.2); pronto(T)
    troca(T, {"#c25a2c": "#2f94c8", "#f0953c": CIANO, "#ffd05c": BRANCO, "#f2b63c": GELO, "#b8712c": CIANO, "#f7f3df": BRANCO,
              "#1f6468": "#2f9480", "#2f9480": "#63c48c", "#63c48c": "#b9ec9f", "#b9ec9f": GELO, "#5f9a80": "#a9c884"})
    pinta_acesa(T, d, BRANCO, CIANO, (.6, 1.1, .8)[i]); aura(T, CIANO); saidas(T, (0, 1, 3)[i], 10, BRANCO, CIANO); return T

def tonto():
    """Crista baixa, rabo caído, olho fechado."""
    T = Tela(W, H); g = giro(CX, CY, -3); f = lambda x, y: g(x, y + 9 * (max(0, 58 - x) / 46) ** 1.6 - 2)
    crista(T, f, sobe=-1.4); corpo(T, f); fechado(T, f, C[2]); detalhes(T, f); return T
def virado():
    """De barriga para cima, rabo mole, com a luz refeita de cima."""
    T = Tela(W, H); g = giro(CX, CY, 2); f = lambda x, y: g(x, 63 - y - 7 * (max(0, 58 - x) / 46) ** 1.6)
    crista(T, f, sobe=-1.4, sinal=-1); corpo(T, f, -1, lambda x, y: -.35 if y < 32 else .1); fechado(T, f, C[2]); detalhes(T, f); return T
def clarao():
    T = pronto(base()); T.p = {q: K if c == K or (c == C[0] and q in T.traco) or any((q[0] + a, q[1] + b) not in T.p for a, b in V4) else BRANCO for q, c in T.p.items()}; T.linhas = {K}; return T
QUADROS = NADO + [aviso(i) for i in range(4)] + [choque(i) for i in range(3)] + [clarao(), pronto(tonto()), pronto(virado())]
