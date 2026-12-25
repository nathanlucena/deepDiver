"""Piranha, a versão do jogo: nado e derrota com o canto da boca mais reto, e a animação "perseguindo" (quadros 9 a 14).

As peças, a onda e as cores vêm do piranha.py. Aqui ficam a boca nova e a pose de caça.
"""
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import piranha as P
from piranha import *

# ---------------------------------------------------------------- 1. canto da boca: termina reto, em vez de descer
def boca(T, f, m):
    T.linha(leva(f, [(62, 32), (57, 34), (53, 35.5), (49, 35.5)]), K, m)
    s = 1 if f(0, 1)[1] > f(0, 0)[1] else -1
    for x, y in ((55, 33), (59, 32)):
        x, y = (math.floor(v) for v in f(x + .5, y + .5)); T.pinta({(x, y), (x, y + s), (x + 1, y + s)} & m, DENTE)
    T.linha(leva(f, [(53, 40), (57, 40), (61, 38)]), B[0], m)
    x, y = (math.floor(v) for v in f(59.5, 27.5)); T.pinta({(x, y), (x, y + s)} & m, V[1])
P.boca = boca
_C = Tela(W, H); _M = corpo(_C, igual); boca(_C, igual, _M); guelra(_C, igual, _M); P.PELE = {q: _C.p[q] for q in _M}

# ---------------------------------------------------------------- 2. caça
_g = giro(40, 32, 6)
def MERGULHO(x, y): x, y = _g(x, y); return x, y + 1.5     # corpo um pouco inclinado para a frente e mais baixo
CRANIO = [(18, 30), (24, 21), (35, 14), (46, 14), (54, 19), (59, 25), (62, 29.5, 1), (61, 32, 1), (57, 33.5), (52, 35.5), (47, 39, 1), (46, 51, 1), (40, 52), (28, 46), (18, 36)]
QUEIXO = [(46, 39, 1), (52, 38), (57, 36.5), (62, 34.5, 1), (63, 38), (59, 45), (51, 50.5), (42, 52, 1), (40, 44, 1)]
LABIO_C = [(47, 39), (52, 35.5), (57, 33.5), (61, 32)]; LABIO_B = [(46, 39), (52, 38), (57, 36.5), (62, 34.5)]
# nadadeiras eriçadas: a dorsal sobe em espinhos e a anal abre
DORSAL_C = [(26, 23), (22, 9), (26.5, 11), (29, 7), (33, 10), (36, 6), (39, 9.5), (43, 6.5), (46, 13), (50, 20), (38, 24)]
R_DORSAL_C = [[(29, 20), (24, 11)], [(34, 18), (30, 8)], [(38, 17), (36, 8)], [(42, 16), (42, 10)]]
ANAL_C = [(26, 43, 1), (18, 46), (13, 51.5, 1), (21, 51.5), (24, 55.5, 1), (30, 53), (38, 52, 1), (36, 46)]
R_ANAL_C = [[(28, 45), (16, 50)], [(31, 47), (25, 54)]]
PEITO_C = [(37, 36, 1), (30, 36), (21, 42, 1), (24, 45), (23, 49, 1), (32, 46), (37, 42)]; R_PEITO_C = [[(35, 38), (25, 42)], [(35, 41), (26, 47)]]

def ponto_em(l, t):
    c = curva(l, False); return c[round(t * (len(c) - 1))]

def cabeca(graus):
    """Pele da pose de caça com a mandíbula aberta em graus: o corpo já inclinado, sem a onda."""
    T = Tela(W, H); f = MERGULHO; j = lambda x, y: f(*giro(46, 41, graus)(x, y))
    c = forma(*leva(f, CRANIO)); q = forma(*leva(j, QUEIXO)); m = c | q
    fim = {x: max(y for u, y in m if u == x) for x in {u for u, _ in m}}                      # tapa o dente na emenda da mandíbula
    for x in range(36, 54):
        y = min(max(fim[x - k] for k in range(1, 6)), max(fim[x + k] for k in range(1, 6)))
        novos = {(x, k) for k in range(fim[x] + 1, y + 1)}; m |= novos; q |= novos
    sup, inf = curva(leva(f, LABIO_C), False), curva(leva(j, LABIO_B), False)
    a, b = sup[-4], inf[-4]; fundo = ((a[0] + b[0]) / 2 - 4, (a[1] + b[1]) / 2)
    ventre = forma(*leva(f, VENTRE)) - {p for p in c if p[0] > 46} | q
    vao = cheio(sup[:-3] + curva([a, fundo, b], False) + inf[:-3][::-1]) - m
    T.parte(m, V, 15, v=domo(m | vao, 15), zonas=[(ventre, B, .36)], luz=L, rim="#d8693f")   # a luz ignora o vão da boca
    T.pinta(vao, V[0])                       # o vão cobre o contorno de dentro da boca
    # língua baixa, no fundo
    lx, ly = ponto_em(leva(j, LABIO_B), .42); T.pinta({p for p in elipse(lx, ly, 4.5, 2) if p in vao}, B[0])
    # dentes pequenos e iguais, a cada 4 px: 3 px na base e 1 na ponta, encostados no lábio
    for frente, s, total in ((a[0] - .5, 1, 3), (b[0] - 2.5, -1, 2)):
        for n in range(total):
            for i, alto in ((-1, 1), (0, 2), (1, 1)):
                x = math.floor(frente) - 4 * n + i; col = [k for u, k in vao if u == x]
                if col:
                    y = min(col) if s > 0 else max(col); T.pinta({(x, y + s * k) for k in range(alto) if (x, y + s * k) not in m}, DENTE)
    x, y = (math.floor(v) for v in f(59.5, 26.5)); T.pinta({(x, y), (x, y + 1)} & m, V[1])
    guelra(T, f, m)
    return {k: v for k, v in T.p.items() if k in m or k in vao or v == DENTE}, m

def cacando(i):
    fase = VOLTA * i / 6; T = Tela(W, H); f = MERGULHO; forca = 6.0
    s = 1.06 - .14 * math.cos(fase - 1.9) ** 2
    def rabo(x, y): x, y = f(21 + (x - 21) * s, 32 + (y - 33) * 1.02); return x, y + onda(x, fase, forca)
    cauda(T, rabo)
    def solta(pe, sinal):
        def g(x, y):
            u = min(1, max(0, sinal * (y - pe) / 12)); tras = min(1, max(0, (50 - x) / 24)); x, y = f(x, y)
            return x + 1.2 * u * tras * math.sin(fase - 2.3), y + onda(x, fase, forca)
        return g
    d, a = solta(21, -1), solta(45, 1)
    T.fina(reto(*leva(d, DORSAL_C)), N, raios(d, R_DORSAL_C), luz=L, base=d(40, 32))
    T.fina(forma(*leva(a, ANAL_C)), N, raios(a, R_ANAL_C), base=a(35, 40))
    pele, corpo_ = cabeca(26 + 5 * math.cos(fase)); passo = lambda x: round(onda(x + .5, fase, forca))
    T.contorno({(x, y + passo(x)) for x, y in corpo_}, K, L)
    for (x, y), c in pele.items(): T.por(x, y + passo(x), c)
    x, y = f(50.5, 24.5); olho(T, math.floor(x) + .5, math.floor(y) + .5, 4, .68)
    p = lambda x, y: f(*giro(36, 39, 9 * math.sin(fase - .9))(x, y))
    T.fina(forma(*leva(p, PEITO_C)), N, raios(p, R_PEITO_C), linha=V[0], base=p(38, 38)); return T

BASE = pronto(base()); NADO = [pronto(nado(i)) for i in range(6)]
def clarao():
    T = pronto(base()); T.p = {q: K if c == K or (c == L and q in T.traco) else "#ffffff" for q, c in T.p.items()}; T.linhas = {K}; return T
DERROTA = [clarao(), pronto(tonto()), pronto(virado())]
CACA = [pronto(cacando(i)) for i in range(6)]
for T in CACA: T.p = {q: B[2] if c == B[3] else c for q, c in T.p.items()}      # brilho do queixo que só aparecia em dois quadros
QUADROS = NADO + DERROTA + CACA
