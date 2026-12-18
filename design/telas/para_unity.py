"""Grava em Assets/Sprites/Telas as peças da opção A que o jogo usa nas telas de pausa, vitória e derrota.

Copia as peças de design/telas/pecas. O painel, o botão laranja e os números de 7 px são os do menu, e a pérola
é a do HUD: já estão no jogo. Rode antes o pecas.py, se o desenho mudou.
Uso: python -X utf8 -B design/telas/para_unity.py
"""
import os, shutil
TELAS = os.path.dirname(os.path.abspath(__file__)); PECAS = os.path.join(TELAS, "pecas")
DESTINO = os.path.join(os.path.dirname(os.path.dirname(TELAS)), "Assets", "Sprites", "Telas"); os.makedirs(DESTINO, exist_ok=True)
PAUSA = ("pausa-normal", "pausa-pressionado", "botao-azul-normal", "botao-azul-pressionado", "titulo-pausa",
         "aviso-1", "aviso-2", "aviso-3", "texto-continuar-escuro", "texto-recomecar-claro", "texto-menu-claro")
for nome in PAUSA:
    shutil.copyfile(f"{PECAS}/{nome}.png", f"{DESTINO}/{nome}.png")
print(f"{len([n for n in os.listdir(DESTINO) if n.endswith('.png')])} peças em {DESTINO}")
