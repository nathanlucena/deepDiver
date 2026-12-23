"""Grava em Assets/Sprites/Hud as peças da opção A que o jogo usa.

Copia as placas, a barra do combo e a barra de oxigênio de design/hud/pecas, grava os ícones de
pixel-art/icones e desenha os algarismos do combo em branco puro, porque a Unity multiplica a cor do desenho pela cor do componente. Só precisa do base.py: roda sem as telas do hud.py.
Uso: python -X utf8 -B design/hud/para_unity.py
"""
import shutil
from base import *
DESTINO = os.path.join(RAIZ, "Assets", "Sprites", "Hud"); os.makedirs(DESTINO, exist_ok=True)
for nome in ("combo-nivel-1", "combo-nivel-2", "combo-nivel-3-a", "combo-acerto", "combo-fim", "combo-aro",
             "barra-a-trilho", "barra-a-cheia-laranja", "barra-a-cheia-creme", "placa", "numeros-10px",
             "oxigenio-bolha-cheia", "oxigenio-bolha-vazia", "oxigenio-trilho", "oxigenio-trilho-alerta", "oxigenio-cheia",
             "oxigenio-cheia-alerta-1", "oxigenio-cheia-alerta-2", "oxigenio-risco", "barra-10px"):
    shutil.copyfile(f"{AQUI}/pecas/{nome}.png", f"{DESTINO}/{nome}.png")
for nome in ("coracao-cheio", "coracao-vazio", "peixe", "perola"): png(f"{DESTINO}/{nome}.png", ICONE[nome])
COR["puro"] = "#ffffff"
T = tela(14 * 10, 20)
for i in range(10): numero(T, i * 14, 0, str(i), 20, "puro")
png(f"{DESTINO}/numeros-20px.png", T)
T = tela(6, 10); numero(T, 0, 0, "x", 10, "puro"); png(f"{DESTINO}/vezes-10px.png", T)
print(f"{len(os.listdir(DESTINO))} arquivos em {DESTINO}")
