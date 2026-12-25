"""Gera os quadros em texto, a folha e o animacoes.json do peixe agressivo. Uso: python -X utf8 -B montar.py

Só grava nesta pasta. O desenho fica em cacando.py. Depois, rode o ferramentas/personagens.py.
"""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "comum")]
from cacando import QUADROS, W, H
from montagem import montar

montar(AQUI, "peixe-agressivo", QUADROS, (W, H), [19, 16, 42, 32], [("nadando", 8, True, 6), ("dano", 10, False, 3),
                                                                   ("perseguindo", 8, True, 6)])
