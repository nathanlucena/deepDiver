"""Agulhão da A2 em movimento: 6 quadros de nado e 3 de derrota. Quadro de 136x48, pivô no centro, 32 px por unidade.

O corpo é pintado uma vez, na pose aprovada, e no nado cada coluna dele sobe ou desce inteira. Da coluna 72 para a frente
(guelra, olho e bico) nada se mexe: o bico fica parado sobre a área de dano. Cauda, vela e ventral são redesenhadas na onda.
"""
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "comum"))
from motor_a2 import *
from direcao_a2 import olho
W, H = 136, 48; VOLTA = 2 * math.pi; CX, CY = 68, 24
C = ["#17275c", "#1f4590", "#2f74c4", "#58aee6", "#a4e2f4"]; P = ["#6f8fb8", "#a9c6dc", "#e2f0f0", "#ffffff"]; N = ["#17275c", "#2a3f96", "#4a63c8", "#7f8fe6"]
L = C[0]; igual = lambda x, y: (x, y)
def leva(f, pts): return [(*f(p[0], p[1]), *p[2:]) for p in pts]
def raios(f, rs): return [leva(f, r) for r in rs]
def giro(cx, cy, graus, sx=1.0, sy=1.0):
    c, s = math.cos(math.radians(graus)), math.sin(math.radians(graus))
    return lambda x, y: (cx + (x - cx) * sx * c - (y - cy) * sy * s, cy + (x - cx) * sx * s + (y - cy) * sy * c)

CABECA, PONTA = 72, 25
def onda(x, fase, forca=3.2):
    u = max(0.0, (CABECA - x) / (CABECA - PONTA)); return forca * u ** 1.6 * math.sin(fase - 2.0 * u)

# ---- peças, com os pontos da A2
VELA = [(49, 20, 1), (46, 14), (43, 8, 1), (54, 8), (64, 7), (74, 9), (82, 13), (88, 19, 1), (66, 22)]
R_VELA = [[(53 + i * 6, 19), (49 + i * 6.2, 12), (47 + i * 6.4, 8)] for i in range(6)]
CAUDA = [(44, 22), (37, 19), (30, 11), (25, 6, 1), (29, 16), (32, 24), (29, 32), (25, 42, 1), (31, 36), (38, 28), (44, 26)]
R_CAUDA = [[(41, 22), (34, 16), (29, 10)], [(41, 26), (34, 32), (29, 38)]]
VENTRAL = [(52, 28, 1), (48, 33), (46, 38, 1), (53, 35), (59, 31, 1)]
CORPO = [(40, 23), (48, 18.5), (60, 15), (76, 14), (87, 16), (94, 20), (98, 23), (95, 26), (86, 31), (72, 33), (56, 30), (46, 27), (40, 25)]
VENTRE = [(38, 25), (52, 25), (66, 25), (80, 25), (88, 26), (102, 24), (96, 38), (38, 38)]
PEITO = [(73, 28, 1), (65, 31), (59, 37, 1), (68, 36), (76, 31, 1)]

def vela(T, f):
    T.fina(forma(*leva(f, VELA)), N, raios(f, R_VELA), luz=L, base=f(68, 36), longe=1.05)
    for x, y in ((53, 12), (60, 11), (66, 11), (72, 12)):
        x, y = (math.floor(v) for v in f(x + .5, y + .5)); T.pinta({(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}, C[3])
def cauda(T, f): T.fina(forma(*leva(f, CAUDA)), N, raios(f, R_CAUDA), luz=L, base=f(44, 24))
def ventral(T, f): T.fina(forma(*leva(f, VENTRAL)), N, raios(f, [[(55, 31), (49, 36)]]), base=f(57, 28))
def bico(T, f):
    m = reto(*leva(f, [(90, 20.6), (131, 23.2), (131, 24.6), (90, 26.8)])); T.contorno(m, K)
    a, b = f(90, 24), f(131, 24)                              # metade de cima clara, metade de baixo na sombra
    for x, y in m: T.por(x, y, "#f3e2b8" if y + .5 < a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) else "#c39c70")
def corpo(T, f, soma=lambda x, y: -.28, guelra=((76, 18), (74, 24), (77, 30))):
    m = forma(*leva(f, CORPO)); v = forma(*leva(f, VENTRE))
    fx = set().union(*(reto(*leva(f, [(x, 10), (x + 2, 10), (x + 1, 25), (x - 1, 25)])) for x in (54, 61, 68)))
    T.parte(m, C, 10, zonas=[(v, P, .5), (fx - v, 1)], soma=soma, luz=L, rim=P[0])
    T.linha(leva(f, [(90, 26), (94, 26), (98, 25)]), K, m); T.linha(leva(f, guelra), C[0], m); return m
def aberto(T): olho(T, 86.5, 21.5, 3.4, .66)
def fechado(T, f, cor):
    cx, cy = (math.floor(v) + .5 for v in f(86.5, 21.5)); s = 1 if f(0, 1)[1] > f(0, 0)[1] else -1
    m = elipse(cx, cy, 3.4, 3.4); T.contorno(m, L); T.pinta(m, cor); x, y = int(cx), int(cy)
    T.pinta({(x + i, y + s * j) for i, j in ((-2, 0), (-1, 1), (0, 1), (1, 1), (2, 0))}, K)
def peito(T, f): T.fina(forma(*leva(f, PEITO)), N, raios(f, [[(72, 31), (63, 35)]]), linha=C[0], base=f(77, 28))

# ---- quadros
def base():
    T = Tela(W, H); vela(T, igual); cauda(T, igual); ventral(T, igual); bico(T, igual); corpo(T, igual); aberto(T); peito(T, igual); return T
_C = Tela(W, H); _M = corpo(_C, igual); PELE = {q: _C.p[q] for q in _M}

def nado(i):
    fase = VOLTA * i / 6; T = Tela(W, H); s = 1 - .13 * math.cos(fase - 2.0) ** 2
    def solta(pe, sinal, quanto):                            # a borda solta chega atrasada; presa no pé, junto do corpo
        def f(x, y):
            u = min(1, max(0, sinal * (y - pe) / 11)); tras = min(1, max(0, (86 - x) / 34))
            return x + quanto * u * tras * math.sin(fase - 1.6), y + onda(x, fase)
        return f
    vela(T, solta(19, -1, 1.7)); cauda(T, lambda x, y: (44 + (x - 44) * s, y + onda(x, fase))); ventral(T, solta(29, 1, 1.6)); bico(T, igual)
    m = {(x, y + round(onda(x + .5, fase))): c for (x, y), c in PELE.items()}
    T.contorno(set(m), K, L)
    for (x, y), c in m.items(): T.por(x, y, c)
    aberto(T); peito(T, giro(75, 29, 8 * math.sin(fase - .9))); return T

def tonto():
    """Bico um pouco para cima, vela baixando, cauda caída, olho fechado."""
    T = Tela(W, H); f = giro(CX, CY, -4); mole = lambda x, y: f(*giro(68, 19, 0, 1, .72)(x, y)) if y < 19 else f(x, y)
    vela(T, mole); cauda(T, lambda x, y: f(*giro(44, 24, -9, .9, .82)(x, y))); ventral(T, f); bico(T, f); corpo(T, f); fechado(T, f, C[2])
    peito(T, lambda x, y: f(*giro(75, 29, -14)(x, y))); return T
def virado():
    """De barriga para cima, vela recolhida pendendo, com a luz refeita de cima."""
    T = Tela(W, H); f = lambda x, y: giro(CX, CY, 3)(x, 48 - y); mole = lambda x, y: f(*giro(68, 19, 0, 1, .72)(x, y)) if y < 19 else f(x, y)
    vela(T, mole); cauda(T, lambda x, y: giro(*f(44, 24), -9, .92, .86)(*f(x, y))); ventral(T, f); bico(T, f)
    corpo(T, f, lambda x, y: -1 if x > 91 else -.5 if y < 24 else .12, ((76, 17), (74, 22), (74, 25))); fechado(T, f, C[2])
    peito(T, lambda x, y: f(*giro(75, 29, 12)(x, y))); return T

# ---- a mesma redução de cores em todos os quadros: a da pose aprovada
_b = base(); _antes = dict(_b.p); _b.une().reduz(); TROCA = {_antes[q]: c for q, c in _b.p.items()}; FINAIS = sorted(set(TROCA.values()))
def pronto(T):
    dist = lambda a, b: sum((i - j) ** 2 for i, j in zip(rgb(a), rgb(b)))
    v = lambda c: TROCA.get(c) or min(FINAIS, key=lambda d: dist(c, d))
    T.p = {q: v(c) for q, c in T.p.items()}; T.linhas = {v(c) for c in T.linhas}; return T.limpa()
BASE = pronto(base()); NADO = [pronto(nado(i)) for i in range(6)]
def clarao():
    T = pronto(base()); T.p = {q: K if c == K or (c == L and q in T.traco) or any((q[0] + a, q[1] + b) not in T.p for a, b in V4) else "#ffffff" for q, c in T.p.items()}; T.linhas = {K}; return T
QUADROS = NADO + [clarao(), pronto(tonto()), pronto(virado())]
