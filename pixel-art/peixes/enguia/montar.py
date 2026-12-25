"""Gera os quadros em texto, as folhas e o animacoes.json da enguia e dos raios do choque. Uso: python -X utf8 -B montar.py

Só grava nesta pasta. O desenho fica em moreia.py, e os raios, em raios.py. Depois, rode o ferramentas/personagens.py.
"""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "comum")]
import moreia, raios
from montagem import gravar, salvar

salvar(AQUI, {
    **gravar(AQUI, "enguia", moreia.QUADROS, (moreia.W, moreia.H),
             [("nadando", 8, True, 4), ("aviso", 10, True, 4), ("choque", 12, True, 3), ("dano", 10, False, 3)], [20, 23, 88, 18]),
    **gravar(AQUI, "choque-da-enguia", raios.RAIOS, (raios.W, raios.H), [("choque", 12, True, 3)]),
})
