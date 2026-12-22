"""Prancha de conferência. Uso: python -X utf8 -B ver.py saida.png nome[:quadro,...] ... (lê os PNG já gerados)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from recortar import AQUI, QW, QH, CX, CY, CW, CH
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "ferramentas")); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "icones"))
from pixels import png; from tela import abrir
saida, *nomes = sys.argv[1:]; linhas = []; FUNDO = (63, 159, 208, 255)
for n in nomes:
    n, _, qs = n.partition(":"); f = abrir(f"{AQUI}/{n}.png"); qs = [int(q) for q in qs.split(",")] if qs else range(len(f[0]) // QW)
    for l in f: linhas.append([c or FUNDO for q in qs for c in l[q * QW + 20:(q + 1) * QW - 20]])
w = max(map(len, linhas)); linhas = [l + [(27, 26, 51, 255)] * (w - len(l)) for l in linhas]
z = 2 if w < 1100 else 1
png(saida, [[c for c in l for _ in range(z)] for l in linhas for _ in range(z)])
