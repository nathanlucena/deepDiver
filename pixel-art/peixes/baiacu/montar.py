"""Gera os quadros em texto, a folha e o animacoes.json do baiacu. Uso: python -X utf8 -B montar.py

Só grava nesta pasta. O desenho fica em baiacu.py. Depois, rode o ferramentas/personagens.py.
"""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "comum")]
from baiacu import quadros, W, H
from montagem import montar

# O colisor é o do corpo pequeno. A área do grande é o raioGrande da ConfigBaiacu.
montar(AQUI, "baiacu", quadros(), (W, H), [68, 70, 24, 20],
       [("pequeno", 6, True, 4), ("aviso", 4, True, 4), ("inflar", 12, False, 3), ("grande", 4, True, 2), ("murchar", 10, False, 3),
        ("dano", 10, False, 3)])
