"""Monta o andar do navio (7, 11 ou 15) como no jogo, a 32 px por unidade. Usado pelo conferir.py e pelo pranchas.py.

Aproveita a fase de panoramas/previa.py, sem mexer naquela pasta: fundo, paredes, piso e véu. O navio e o baú ficam
debaixo do véu, e o mergulhador, por cima dele, como no jogo.
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI)
_e = importlib.util.spec_from_file_location("previa_dos_panoramas", f"{ARTE}/panoramas/previa.py")
P = importlib.util.module_from_spec(_e); _e.loader.exec_module(P)
from tela import abrir, recorte, tela, por, png, hx
from gerar import amplia, PAINEL, TINTA

VEU = {7: .12, 11: .24, 15: .36}                                      # o véu de cada andar, como na prancha descida.png
NX, BX, CHAO = 16, 260, P.BASE[3] - 16                                # x do navio e do baú na tela de 352 px, e a linha do piso
_fundo = {}


def quadros(img, w): return [recorte(img, x, 0, w, len(img)) for x in range(0, len(img[0]), w)]
def pecas(pasta, vezes):
    """navio, surgindo (8), baú e brilho (8) de uma pasta. vezes: 2 para a arte de 16 px por unidade."""
    n, s, b, r = (amplia(abrir(f"{pasta}/{k}.png"), vezes) for k in ("navio", "navio-surgindo-folha", "bau", "bau-brilho-folha"))
    return {"navio": n, "surgindo": quadros(s, 192), "bau": b, "brilho": quadros(r, 52)}


def fundo(k):
    if k not in _fundo: _fundo[k] = P.fase(k - 3, gente=False)
    return [list(l) for l in _fundo[k]]


def veu(T, q): return [[tuple(round(a + (b - a) * q) for a, b in zip(c[:3], P.VEU)) + (255,) for c in l] for l in T]


def andar(k, navio=None, bau=None, brilho=None, heroi=None, alga=True, com_veu=True):
    """A tela inteira. heroi: (animação, quadro, x do centro na fase, altura do centro acima do piso, lado), em px do jogo."""
    T = fundo(k)
    if navio: por(T, navio, NX, CHAO - len(navio))
    if alga: q = P.tinta(recorte(P.CENARIO["alga-balanco"], 0, 0, 16, 40), 3); por(T, q, 24, CHAO - 40)
    if bau: por(T, bau, BX, CHAO - len(bau))
    if brilho: por(T, brilho, BX - 6, CHAO - len(brilho))
    if com_veu: T = veu(T, VEU[k])
    if heroi: por_heroi(T, *heroi)
    return T


def por_heroi(T, anim, i, x, alt, lado=1):
    q, (ax, ay) = P.bicho("mergulhador", anim, i); w = len(q[0]); q, ax = (q, ax) if lado > 0 else (P.espelho(q), w - ax); por(T, q, 2 * x - ax, CHAO - 2 * alt - ay)


def corta(T, acima=112, abaixo=16): return T[CHAO - acima:CHAO + abaixo]
