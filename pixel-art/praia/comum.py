"""Medidas e apoio da praia (DIVE-111). As posições são em px do jogo (16 por unidade) e o desenho, em px da imagem (32).

Só lê panoramas/, cenario/, peixes/comum e ferramentas/: a água, os corais e a rocha são os da fase, por import.
"""
import os, sys
sys.dont_write_bytecode = True
_AQUI = os.path.dirname(os.path.abspath(__file__)); _ARTE = os.path.dirname(_AQUI)
sys.path[:0] = [os.path.join(_ARTE, p) for p in ("panoramas", "cenario", "icones", "ferramentas")]
from base import *                                           # tela Quadro, água Mar, ruído, pedra facetada e curvas
sys.path.insert(0, _AQUI)                                    # os módulos daqui vêm antes dos de mesmo nome
AQUI, ARTE, PECAS = _AQUI, _ARTE, os.path.join(_AQUI, "pecas")

L, A = 180, 400                                              # o cenário, em px do jogo
HORIZONTE, AGUA = 252, 318                                   # linha do horizonte e linha da água na frente
AREIA_Y = 310                                                # onde começa a peça da areia
E = 2                                                        # px da imagem por px do jogo
AREIA = ["#b87f4c", "#cf9c5a", "#e3b96c", "#f0d28a", "#f9e6a6"]        # a do piso da fase, da sombra à luz


def topo(x):
    """Linha de cima da areia, em px do jogo: platô, descida até a água e barranco. O mergulhador pisa e entra na água nela."""
    if x < 74: return 313 + (1 if x < 12 else 0)
    if x < 96: return 313 + round((x - 74) / 22 * 6)
    return 319 + round((x - 96) * .8 + ((x - 96) / 60) ** 2 * 38)


def topo_da_imagem(X):
    """A mesma linha em px da imagem, com os degraus que a escala nova permite. Fica a no máximo 1 px da antiga."""
    x = X / 2
    if x < 74: y = 314 - suave((x - 6) / 10)
    elif x < 96: y = 313 + (x - 74) / 22 * 6
    else: y = 319 + (x - 96) * .8 + ((x - 96) / 60) ** 2 * 38
    y = round(2 * y); antiga = 2 * topo(X // 2); return max(antiga - 1, min(antiga + 1, y))


def junta_manchas(n, minimo):
    """Mapa de tons {pixel: tom} sem mancha pequena: a que tem menos de minimo pixels passa para o tom que a cerca."""
    visto = set()
    for p in sorted(n):
        if p in visto: continue
        m, pilha, viz = {p}, [p], {}
        while pilha:
            x, y = pilha.pop()
            for a, b in V4:
                q = (x + a, y + b)
                if q not in n or q in m: continue
                if n[q] == n[p]: m.add(q); pilha.append(q)
                else: viz[n[q]] = viz.get(n[q], 0) + 1
        visto |= m
        if len(m) < minimo and viz:
            t = max(sorted(viz), key=viz.get)
            for q in m: n[q] = t
    return n
