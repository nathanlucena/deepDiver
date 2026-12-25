"""Piranha da A2 em movimento: 6 quadros de nado e 3 de derrota. Quadro de 80x64, pivô no centro, 32 px por unidade.

Mesmo método do peixe passivo P1: o corpo é pintado uma vez, na pose aprovada, e no nado cada coluna dele sobe ou desce
inteira. A área, a barriga e as faixas de luz não mudam. Cauda e nadadeiras são redesenhadas na curva da onda.
"""
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "comum"))
from motor_a2 import *
from direcao_a2 import olho, DENTE
W, H = 80, 64; VOLTA = 2 * math.pi
V = ["#571436", "#94203f", "#d1304a", "#ef5f4e", "#ff9a68"]; B = ["#a63c3a", "#d8693f", "#f39a4c", "#ffc56b"]; N = ["#571436", "#94203f", "#c22c49", "#ef5f4e"]
L = V[0]; igual = lambda x, y: (x, y)
def leva(f, pts): return [(*f(p[0], p[1]), *p[2:]) for p in pts]
def raios(f, rs): return [leva(f, r) for r in rs]

# ---------------------------------------------------------------- a onda
CABECA, PONTA = 44, 5                       # da coluna 44 para a frente (olho e boca) nada se mexe
def onda(x, fase, forca=5.0):
    """Subida da coluna x: zero na cabeça, crescendo até a ponta da cauda, que chega por último."""
    u = max(0.0, (CABECA - x) / (CABECA - PONTA))
    return forca * u ** 1.7 * math.sin(fase - 1.9 * u)

# ---------------------------------------------------------------- peças
CAUDA = [(21, 30), (13, 23), (5, 16, 1), (9, 26), (11, 32), (9, 39), (5, 48, 1), (14, 41), (21, 35)]
R_CAUDA = [[(19, 31), (12, 25), (7, 19)], [(19, 33), (12, 32)], [(19, 35), (12, 39), (7, 45)]]
DORSAL = [(27, 22), (27, 11), (31, 12), (34, 9), (38, 11), (41, 10), (44, 13), (47, 14), (50, 20), (38, 24)]
R_DORSAL = [[(31, 20), (29, 13)], [(36, 18), (34, 11)], [(41, 17), (40, 12)]]
ANAL = [(26, 44, 1), (22, 48), (21, 54, 1), (29, 52), (38, 52, 1), (36, 46)]; R_ANAL = [[(29, 45), (25, 51)], [(33, 47), (30, 51)]]
CORPO = [(18, 30), (24, 21), (35, 14), (46, 14), (54, 19), (59, 26), (61, 31, 1), (61, 32, 1), (63, 36), (60, 44), (52, 50), (40, 52), (28, 46), (18, 36)]
VENTRE = [(16, 37), (28, 40), (40, 43), (50, 42), (68, 34), (66, 58), (20, 58)]
PEITO = [(36, 36, 1), (30, 34), (23, 37, 1), (26, 42), (31, 44, 1), (35, 41)]; R_PEITO = [[(34, 38), (26, 38)], [(34, 40), (29, 42)]]

def cauda(T, f): T.fina(forma(*leva(f, CAUDA)), N, raios(f, R_CAUDA), luz=L, base=f(21, 33))
def velas(T, f, g):
    T.fina(reto(*leva(f, DORSAL)), N, raios(f, R_DORSAL), luz=L, base=f(40, 32))
    T.fina(forma(*leva(g, ANAL)), N, raios(g, R_ANAL), base=g(35, 40))
def corpo(T, f):
    m = forma(*leva(f, CORPO)); T.parte(m, V, 15, zonas=[(forma(*leva(f, VENTRE)), B, .36)], luz=L, rim="#d8693f"); return m
def guelra(T, f, m): T.linha(leva(f, [(40, 22), (37, 29), (39, 38)]), V[0], m)
def boca(T, f, m):
    """Boca fechada que sobe para a frente, com duas pontas de dente, e a narina."""
    T.linha(leva(f, [(62, 32), (57, 34), (52, 36), (49, 39)]), K, m)
    s = 1 if f(0, 1)[1] > f(0, 0)[1] else -1
    for x, y in ((55, 33), (59, 32)):
        x, y = (math.floor(v) for v in f(x + .5, y + .5)); T.pinta({(x, y), (x, y + s), (x + 1, y + s)} & m, DENTE)
    T.linha(leva(f, [(53, 40), (57, 40), (61, 38)]), B[0], m)
    x, y = (math.floor(v) for v in f(59.5, 27.5)); T.pinta({(x, y), (x, y + s)} & m, V[1])
def peito(T, f): T.fina(forma(*leva(f, PEITO)), N, raios(f, R_PEITO), linha=V[0], base=f(37, 38))
def aberto(T): olho(T, 50.5, 24.5, 4, .68)
def fechado(T, f, cor=V[3]):
    """Olho fechado: a pálpebra tem a cor do rosto e um arco, no lugar do X da folha atual."""
    cx, cy = f(50.5, 24.5); cx, cy = math.floor(cx) + .5, math.floor(cy) + .5; s = 1 if f(0, 1)[1] > f(0, 0)[1] else -1
    m = elipse(cx, cy, 4, 4); T.contorno(m, L); T.pinta(m, cor); x, y = int(cx), int(cy)
    T.pinta({(x + i, y + s * j) for i, j in ((-3, 0), (-2, 1), (-1, 2), (0, 2), (1, 2), (2, 1), (3, 0))}, K)
def giro(cx, cy, graus, sx=1.0):
    c, s = math.cos(math.radians(graus)), math.sin(math.radians(graus))
    return lambda x, y: (cx + (x - cx) * sx * c - (y - cy) * s, cy + (x - cx) * sx * s + (y - cy) * c)

# ---------------------------------------------------------------- quadros
def base():
    T = Tela(W, H); cauda(T, igual); velas(T, igual, igual); m = corpo(T, igual)
    boca(T, igual, m); aberto(T); guelra(T, igual, m); peito(T, igual); return T

_C = Tela(W, H); _M = corpo(_C, igual); boca(_C, igual, _M); guelra(_C, igual, _M); PELE = {q: _C.p[q] for q in _M}

def nado(i):
    fase = VOLTA * i / 6; T = Tela(W, H)
    s = 1 - .16 * math.cos(fase - 1.9) ** 2                  # a cauda estreita no meio da batida
    cauda(T, lambda x, y: (21 + (x - 21) * s, y + onda(x, fase)))
    def solta(pe, sinal):                                    # a borda solta das nadadeiras chega atrasada
        def f(x, y):
            u = min(1, max(0, sinal * (y - pe) / 10)); tras = min(1, max(0, (50 - x) / 24))
            return x + 1.3 * u * tras * math.sin(fase - 2.3), y + onda(x, fase)
        return f
    velas(T, solta(21, -1), solta(45, 1))
    m = {(x, y + round(onda(x + .5, fase))): c for (x, y), c in PELE.items()}
    T.contorno(set(m), K, L)
    for (x, y), c in m.items(): T.por(x, y, c)
    aberto(T); peito(T, giro(36, 38, 9 * math.sin(fase - .9))); return T

def tonto():
    """Focinho um pouco para cima, cauda e nadadeiras caídas, olho fechado."""
    T = Tela(W, H); f = giro(40, 32, -8); cauda(T, lambda x, y: f(*giro(21, 33, -11, .85)(x, y)))
    velas(T, f, f); m = corpo(T, f); boca(T, f, m); fechado(T, f); guelra(T, f, m); peito(T, lambda x, y: f(*giro(36, 38, -18)(x, y))); return T
def virado():
    """De barriga para cima, com a luz refeita de cima."""
    T = Tela(W, H); f = lambda x, y: giro(40, 32, 6)(x, 64 - y); cauda(T, lambda x, y: giro(*f(21, 33), -13)(*f(x, y)))
    velas(T, f, f); m = corpo(T, f); boca(T, f, m); fechado(T, f, V[2]); guelra(T, f, m); peito(T, lambda x, y: f(*giro(36, 38, 12)(x, y))); return T

# ---- a mesma redução de cores em todos os quadros: a da pose aprovada
_b = base(); _antes = dict(_b.p); _b.une().reduz(); TROCA = {_antes[q]: c for q, c in _b.p.items()}; FINAIS = set(TROCA.values())
def pronto(T):
    dist = lambda a, b: sum((i - j) ** 2 for i, j in zip(rgb(a), rgb(b)))
    def v(c):                                                # cor que a pose aprovada não usa só fica se for bem diferente
        if c in TROCA: return TROCA[c]
        d = min(sorted(FINAIS), key=lambda d: dist(c, d)); return d if dist(c, d) < 40 ** 2 else c
    T.p = {q: v(c) for q, c in T.p.items()}; T.linhas = {v(c) for c in T.linhas}; return T.limpa()
BASE = pronto(base()); NADO = [pronto(nado(i)) for i in range(6)]
def clarao():
    T = pronto(base()); T.p = {q: K if c == K or (c == L and q in T.traco) else "#ffffff" for q, c in T.p.items()}; T.linhas = {K}; return T
DERROTA = [clarao(), pronto(tonto()), pronto(virado())]; QUADROS = NADO + DERROTA
