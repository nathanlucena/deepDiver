"""Gera os quadros em texto, a folha e o animacoes.json da alga que puxa. Uso: python -X utf8 -B montar.py

Só grava nesta pasta. O desenho fica em alga.py. Depois, rode o ferramentas/personagens.py.
"""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "comum")]
from alga import quadros, W, H
from montagem import montar

# A âncora é o meio da base: a alga fica presa ao piso.
montar(AQUI, "alga-que-puxa", quadros(), (W, H), [18, 56, 28, 24],
       [("repouso", 4, True, 4), ("bote", 12, False, 3), ("segurando", 6, True, 2), ("dano", 10, False, 3)], ancora=[W // 2, H])
