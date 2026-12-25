"""Gera os quadros em texto, a folha e o animacoes.json do peixe passivo. Uso: python -X utf8 -B montar.py

Só grava nesta pasta. O desenho fica em passivo.py. Depois, rode o ferramentas/personagens.py.
"""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "comum")]
from passivo import QUADROS, W, H
from montagem import montar

montar(AQUI, "peixe-passivo", QUADROS, (W, H), [14, 11, 36, 26], [("nadando", 6, True, 6), ("dano", 10, False, 3)])
