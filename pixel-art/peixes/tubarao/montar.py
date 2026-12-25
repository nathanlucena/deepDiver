"""Gera os quadros em texto, as folhas e o animacoes.json do tubarão e do rosto do aviso. Uso: python -X utf8 -B montar.py

Só grava nesta pasta. O desenho fica em tubarao.py. Depois, rode o ferramentas/personagens.py.
"""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "comum")]
from tubarao import quadros, W, H
from montagem import gravar, salvar

corpo, rosto = quadros()
salvar(AQUI, {
    **gravar(AQUI, "tubarao", corpo, (W, H), [("nadando", 12, True, 4)], [16, 24, 160, 32]),
    # A âncora do rosto é o meio da borda esquerda: ele encosta na parede.
    **gravar(AQUI, "rosto-do-tubarao", rosto, (64, H), [("aviso", 6, True, 6)], ancora=[0, H // 2], arquivo="rosto"),
})
