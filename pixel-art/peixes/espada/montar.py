"""Gera os quadros em texto, a folha e o animacoes.json do peixe-espada. Uso: python -X utf8 -B montar.py

Só grava nesta pasta. O desenho fica em agulhao.py. Depois, rode o ferramentas/personagens.py.
"""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "comum")]
from agulhao import QUADROS, W, H
from montagem import montar

# O colisor é o do corpo. O bico, que só dá dano, é outro, no prefab.
montar(AQUI, "peixe-espada", QUADROS, (W, H), [42, 15, 52, 18], [("nadando", 8, True, 6), ("dano", 10, False, 3)])
