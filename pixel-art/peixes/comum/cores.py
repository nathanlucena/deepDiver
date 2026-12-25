"""Cores iguais em todos os quadros de um inimigo, e o clarão da derrota. Usado pelo baiacu, pelo tubarão e pela alga."""
from motor_a2 import *


def acerta_cores(telas, n=16):
    """Une as cores uma vez só, com todos os quadros juntos, para nenhum tom mudar de um quadro para o outro."""
    A = Tela(1, 1)
    for i, T in enumerate(telas):
        A.p.update({(i, q): c for q, c in T.p.items()}); A.linhas |= T.linhas
    antes = dict(A.p); A.une().reduz(n); mapa = {antes[q]: c for q, c in A.p.items()}
    for T in telas:
        T.p = {q: mapa[c] for q, c in T.p.items()}; T.linhas = {mapa.get(c, c) for c in T.linhas}; T.limpa()
    return telas


def clarao(T):
    """Primeiro quadro da derrota: o bicho todo branco, só com o contorno de fora."""
    R = Tela(T.w, T.h); m = set(T.p)
    for x, y in m: R.por(x, y, K if any((x + a, y + b) not in m and 0 <= y + b < T.h for a, b in V4) else "#ffffff")
    return R
