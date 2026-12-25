"""Leva o mergulhador, as armas e os peixes para Assets/Sprites e junta os dados deles no animacoes.json.

O mergulhador vem de mergulhador/base/jogo/ (empacotar.py, a partir das imagens do usuário), as armas de
armas/ (desenho.py), os peixes e os outros inimigos, com os raios do choque e o rosto do tubarão, de peixes/ (montar.py
de cada pasta), e a bolha do escudo de cartas/ (cartas.py). Os ícones das cartas, também de cartas/, vão para Sprites/Telas. Aqui eles só são copiados.

Uso: python personagens.py
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixels import pasta, ARTE as R
SAIDA = pasta("Sprites", "Personagens")
PROTAGONISTA = f"{R}/mergulhador/base/jogo"
# As folhas soltas em peixes/ (montar_peixes.py) e as de alga/, baiacu/, enguia/ e tubarao/ são as antigas, a 16 px por
# unidade, e não vão para o jogo.
PASSIVO, AGRESSIVO, ESPADA, ALGA, BAIACU, ENGUIA, TUBARAO = (
    f"{R}/peixes/{p}" for p in ("passivo", "agressivo", "espada", "alga-que-puxa", "baiacu", "enguia", "tubarao"))
CARTAS = f"{R}/cartas"
LOJA = f"{R}/loja"

for origem, destino in ((f"{PROTAGONISTA}/mergulhador.png", "mergulhador"), (f"{PROTAGONISTA}/mergulhador-praia.png", "mergulhador-praia"), (f"{R}/armas/arpao-de-madeira.png", "arpao-de-madeira"),
                        (f"{R}/armas/arpao-de-ferro.png", "arpao-de-ferro"), (f"{R}/armas/tridente-de-netuno.png", "tridente-de-netuno"),
                        (f"{PASSIVO}/peixe-passivo-folha.png", "peixe-passivo"), (f"{AGRESSIVO}/peixe-agressivo-folha.png", "peixe-agressivo"),
                        (f"{ESPADA}/peixe-espada-folha.png", "peixe-espada"),
                        (f"{ALGA}/alga-que-puxa-folha.png", "alga-que-puxa"),
                        (f"{BAIACU}/baiacu-folha.png", "baiacu"),
                        (f"{ENGUIA}/enguia-folha.png", "enguia"), (f"{ENGUIA}/choque-da-enguia-folha.png", "choque-da-enguia"),
                        (f"{TUBARAO}/tubarao-folha.png", "tubarao"), (f"{TUBARAO}/rosto-folha.png", "rosto-do-tubarao"),
                        (f"{CARTAS}/escudo-folha.png", "escudo-da-bolha")):
    shutil.copyfile(origem, f"{SAIDA}/{destino}.png")
shutil.copyfile(f"{CARTAS}/icones-folha.png", f"{pasta('Sprites', 'Telas')}/icones-das-cartas.png")
# Os itens da loja (DIVE-81): 6 linhas (roupa, respirador, máscara, lanterna, arpão, pés de pato) x 3 níveis.
shutil.copyfile(f"{LOJA}/itens-folha.png", f"{pasta('Sprites', 'Telas')}/itens-da-loja.png")

dados = lambda p: json.load(open(f"{p}/animacoes.json", encoding="utf-8"))
info = {"mergulhador": dados(PROTAGONISTA)["mergulhador"], "peixe-passivo": dados(PASSIVO)["peixe-passivo"],
        "peixe-agressivo": dados(AGRESSIVO)["peixe-agressivo"], "peixe-espada": dados(ESPADA)["peixe-espada"],
        "alga-que-puxa": dados(ALGA)["alga-que-puxa"], "baiacu": dados(BAIACU)["baiacu"],
        "enguia": dados(ENGUIA)["enguia"], "choque-da-enguia": dados(ENGUIA)["choque-da-enguia"],
        "tubarao": dados(TUBARAO)["tubarao"], "rosto-do-tubarao": dados(TUBARAO)["rosto-do-tubarao"],
        "escudo-da-bolha": dados(CARTAS)["escudo-da-bolha"]}
json.dump(info, open(f"{R}/animacoes.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
