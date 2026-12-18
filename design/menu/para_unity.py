"""Grava em Assets/Sprites/Menu as peças da opção A que o jogo usa.

Copia as peças de design/menu/pecas e desenha os números em branco puro, porque a Unity multiplica a cor do
desenho pela cor do componente. Rode antes o menu.py, se o desenho mudou.
Uso: python -X utf8 -B design/menu/para_unity.py
"""
import shutil
from pecas import *
DESTINO = os.path.join(os.path.dirname(ARTE), "Assets", "Sprites", "Menu"); os.makedirs(DESTINO, exist_ok=True)
for nome in ("logo-a", "botao-normal", "botao-pressionado", "jogar", "painel", "divisa", "efeitos", "ambiente", "som-efeitos",
             "som-efeitos-mudo", "som-ambiente", "som-ambiente-mudo", "trilho", "cheia", "punho-normal", "punho-arrastado"):
    shutil.copyfile(f"{PECAS}/{nome}.png", f"{DESTINO}/{nome}.png")
desenhar()
png(f"{DESTINO}/numeros-7px.png", [[c and (255, 255, 255, 255) for c in l] for l in PECA["numeros-7px"]])
print(f"{len([n for n in os.listdir(DESTINO) if n.endswith('.png')])} peças em {DESTINO}")
