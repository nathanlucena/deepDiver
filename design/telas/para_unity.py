"""Grava em Assets/Sprites/Telas as peças da opção A que o jogo usa nas telas de pausa, vitória e derrota, e as da
escolha das cartas do baú, da loja, do menu e da derrota.

Copia as peças de design/telas/pecas e grava os algarismos de 10 px do HUD em branco puro, porque a Unity
multiplica a cor do desenho pela cor do componente. O painel, o botão laranja e os números de 7 px são os do menu,
e a pérola é a do HUD: já estão no jogo. Rode antes o pecas.py, o cartas.py, o loja.py e o menu_e_derrota.py, se o desenho mudou.
Uso: python -X utf8 -B design/telas/para_unity.py
"""
import os, shutil, sys
TELAS = os.path.dirname(os.path.abspath(__file__)); PECAS = os.path.join(TELAS, "pecas"); RAIZ = os.path.dirname(os.path.dirname(TELAS))
sys.path.insert(0, os.path.join(RAIZ, "pixel-art", "ferramentas")); sys.path.insert(0, os.path.join(RAIZ, "pixel-art", "icones"))
from pixels import png
from tela import abrir
DESTINO = os.path.join(RAIZ, "Assets", "Sprites", "Telas"); os.makedirs(DESTINO, exist_ok=True)
PAUSA = ("pausa-normal", "pausa-pressionado", "botao-azul-normal", "botao-azul-pressionado", "titulo-pausa",
         "aviso-1", "aviso-2", "aviso-3", "texto-continuar-escuro", "texto-recomecar-claro", "texto-menu-claro")
VITORIA = ("titulo-parabens", "frase-vitoria-a", "rotulo-perolas-da-fase", "rotulo-total-guardado",
           "texto-jogar-de-novo-escuro", "mais-10px")
DERROTA = ("titulo-que-pena", "frase-derrota-a", "texto-recomecar-escuro")
for nome in PAUSA + VITORIA + DERROTA:
    shutil.copyfile(f"{PECAS}/{nome}.png", f"{DESTINO}/{nome}.png")
# A escolha das cartas do baú (DIVE-77): o título e as peças de pecas/cartas, com o nome começando por carta-.
# Os ícones ficam de fora: o jogo usa a folha icones-das-cartas.
shutil.copyfile(f"{PECAS}/titulo-tesouro.png", f"{DESTINO}/titulo-tesouro.png")
for nome in sorted(os.listdir(f"{PECAS}/cartas")):
    if nome.endswith(".png") and not nome.startswith("icone-"):
        shutil.copyfile(f"{PECAS}/cartas/{nome}", f"{DESTINO}/carta-{nome}")
# A loja (DIVE-82): as peças de pecas/loja, com o nome começando por loja-. Os ícones são da folha itens-da-loja.
for nome in sorted(os.listdir(f"{PECAS}/loja")):
    if nome.endswith(".png") and not nome.startswith("icone-"):
        shutil.copyfile(f"{PECAS}/loja/{nome}", f"{DESTINO}/loja-{nome}")
# O menu com a loja, o painel de som e a derrota (DIVE-86), com o nome começando por tela-.
for nome in sorted(os.listdir(f"{PECAS}/menu-s12")):
    if nome.endswith(".png"):
        shutil.copyfile(f"{PECAS}/menu-s12/{nome}", f"{DESTINO}/tela-{nome}")
NUMEROS = abrir(os.path.join(RAIZ, "design", "hud", "pecas", "numeros-10px.png"))
png(f"{DESTINO}/numeros-10px.png", [[c and (255, 255, 255, 255) for c in l] for l in NUMEROS])
print(f"{len([n for n in os.listdir(DESTINO) if n.endswith('.png')])} peças em {DESTINO}")
