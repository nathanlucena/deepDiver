"""P1 listrado em movimento: 6 quadros de nado e 3 de derrota. Quadro de 64x48, pivô no centro, 32 px por unidade.

O corpo é pintado uma vez só, na pose base, e no nado cada coluna dele sobe ou desce inteira: a área, a largura das
listras e as faixas de luz não mudam de um quadro para o outro. Cauda e nadadeiras são redesenhadas na curva da onda.
"""
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "comum"))
from motor_a2 import Tela, forma, cheio, curva, elipse, K
from direcao_a2 import olho
Y = ["#7a4420", "#d98f2e", "#f2ba38", "#ffdc56", "#fff3a4"]          # corpo
A = ["#22609e", "#3088cc", "#4fb4e0", "#8ed8f0"]                     # listras
N = ["#7a4420", "#d98f2e", "#f2ba38", "#ffdc56"]                     # nadadeiras
L = Y[0]; W, H = 64, 48; VOLTA = 2 * math.pi
igual = lambda x, y: (x, y)


def leva(f, pts): return [(*f(p[0], p[1]), *p[2:]) for p in pts]
def raios(f, rs): return [leva(f, r) for r in rs]


# ---------------------------------------------------------------- a onda
CABECA, PONTA = 38, 3                       # da coluna 38 para a frente nada se mexe
def onda(x, fase, atraso=0.0, forca=4.4):
    """Subida da coluna x: zero na cabeça, crescendo até a ponta da cauda, que chega por último."""
    u = max(0.0, (CABECA - x) / (CABECA - PONTA))
    return forca * u ** 1.7 * math.sin(fase - 1.9 * u - atraso)


# ---------------------------------------------------------------- peças (f leva os pontos da pose base ao lugar)
CAUDA = [(17, 23), (10, 17), (3, 12, 1), (6, 20), (7, 24), (6, 29), (3, 37, 1), (10, 32), (17, 27)]
R_CAUDA = [[(15, 23), (10, 20), (5, 15)], [(15, 25), (9, 25)], [(15, 26), (10, 30), (5, 34)]]
DORSAL = [(20, 19, 1), (18, 12), (22, 7), (31, 5), (39, 6), (47, 14, 1), (34, 18)]
ANAL = [(21, 32, 1), (20, 37), (24, 42), (31, 43), (38, 38, 1), (30, 32)]
CORPO = [(15, 25), (20, 17), (29, 10.5), (39, 10), (47, 14.5), (52, 21), (54, 25, 1), (52, 30), (46, 36), (37, 40), (28, 38.5), (20, 32)]
PEITO = [(37, 28, 1), (33, 27), (28, 30, 1), (30, 33), (34, 33.5), (37, 31, 1)]        # menor e mais baixa: a listra do meio aparece
LISTRAS = ((20, 3), (26.5, 4), (34, 4))                                              # a última recuou 1,5 px: sobra amarelo antes do olho


def cauda(T, f):
    T.fina(forma(*leva(f, CAUDA)), N, raios(f, R_CAUDA), luz=L, base=f(17, 25))

def velas(T, f, g, brilho=0):
    m = forma(*leva(f, DORSAL)); T.fina(m, N[:3], luz=L, base=f(33, 27)); T.linha(leva(f, [(x, y - brilho) for x, y in ((20, 13), (26, 9), (34, 8), (42, 11))]), N[3], m)
    T.fina(forma(*leva(g, ANAL)), N[:3], luz=L, base=g(32, 22))

def corpo(T, f):
    """Pinta o corpo com as listras e devolve a máscara."""
    m = forma(*leva(f, CORPO)); s = set()
    for x, w in LISTRAS:
        c = curva([(x, 6), (x + 3, 16), (x + 3.6, 25), (x + 2.6, 34), (x, 44)], False)
        s |= cheio(leva(f, c + [(a + w, b) for a, b in c[::-1]]))
    T.parte(m, Y, 13, zonas=[(s, A, -.12)], soma=lambda x, y: .14, luz=L, rim=Y[1])
    return m

def peito(T, f):
    m = forma(*leva(f, PEITO)); T.fina(m, N[:3], raios(f, [[(37, 29.5), (34, 30), (31, 31)]]), linha=L, base=f(38, 29), longe=1.2)

def boca(T, f, m): T.linha(leva(f, [(54, 26), (51, 27.5), (49, 27.5)]), L, m)

def palpebra(T, f):
    """Olho fechado: a pálpebra tem a cor do rosto e um arco embaixo, no lugar do X da folha atual."""
    cx, cy = f(47, 22); cx, cy = round(cx), round(cy); sinal = 1 if f(0, 1)[1] > f(0, 0)[1] else -1
    m = elipse(cx, cy, 3.2, 3.2); T.contorno(m, L); T.pinta(m, Y[2])
    T.pinta({(cx + i, cy + sinal * j) for i, j in ((-3, 0), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 0))}, K)


def giro(cx, cy, graus, sx=1.0, dx=0.0, dy=0.0):
    c, s = math.cos(math.radians(graus)), math.sin(math.radians(graus))
    return lambda x, y: (cx + dx + (x - cx) * sx * c - (y - cy) * s, cy + dy + (x - cx) * sx * s + (y - cy) * c)


# ---------------------------------------------------------------- quadros
def base():
    """A P1 aprovada, com a nadadeira do peito e as listras ajustadas."""
    T = Tela(W, H); cauda(T, igual); velas(T, igual, igual); m = corpo(T, igual)
    olho(T, 47, 22, 3.2, .7); boca(T, igual, m); peito(T, igual); return T


_C = Tela(W, H); _M = corpo(_C, igual); PELE = {q: _C.p[q] for q in _M}

def nado(i):
    fase = VOLTA * i / 6; T = Tela(W, H)
    # a cauda estreita quando está de lado para quem olha, no meio da batida
    s = 1 - .16 * math.cos(fase - 1.9) ** 2
    cauda(T, lambda x, y: (17 + (x - 17) * s, y + onda(x, fase)))
    # as nadadeiras seguem o corpo na base e chegam atrasadas na borda solta
    def solta(pe, sinal):
        def f(x, y):
            u = min(1, max(0, sinal * (y - pe) / 11)); tras = min(1, max(0, (44 - x) / 22))
            return x + 1.2 * u * tras * math.sin(fase - 2.3), y + onda(x, fase) + sinal * .4 * u * tras * math.cos(fase - 2.3)
        return f
    velas(T, solta(17, -1), solta(33, 1), .7)
    m = {}
    for (x, y), c in PELE.items(): m[x, y + round(onda(x + .5, fase))] = c
    T.contorno(set(m), K, L)
    for (x, y), c in m.items(): T.por(x, y, c)
    olho(T, 47, 22, 3.2, .7); boca(T, igual, _M)
    peito(T, giro(37, 29, 13 * math.sin(fase - .9), 1 - .12 * math.sin(fase - .9)))
    return T


def clarao():
    """Primeiro quadro da derrota: a pose base em branco, só com o contorno, como na folha atual."""
    T = base().une().reduz().limpa(); linha = {K, L}
    T.p = {q: K if c in linha and (q in T.traco or c == K) else "#ffffff" for q, c in T.p.items()}
    T.linhas = {K}; return T

def tonto():
    """Focinho um pouco para cima, cauda e nadadeiras caídas, olho fechado."""
    T = Tela(W, H); f = giro(32, 25, -9)
    cauda(T, lambda x, y: f(*giro(17, 25, -10, .82)(x, y)))
    velas(T, f, f); m = corpo(T, f); palpebra(T, f); boca(T, f, m); peito(T, lambda x, y: giro(37, 29, -18)(*f(x, y))); return T

def virado():
    """De barriga para cima, com a luz refeita de cima, e o corpo solto na água."""
    T = Tela(W, H); f = lambda x, y: giro(32, 24, 6)(x, 49 - y)
    cauda(T, lambda x, y: giro(*f(17, 25), -14)(*f(x, y)))
    velas(T, f, f); m = corpo(T, f); palpebra(T, f); boca(T, f, m); peito(T, lambda x, y: f(*giro(37, 29, 12)(x, y))); return T


def pronto(T): return T.une().reduz().limpa()
BASE = pronto(base())
NADO = [pronto(nado(i)) for i in range(6)]
DERROTA = [clarao(), pronto(tonto()), pronto(virado())]
QUADROS = NADO + DERROTA
