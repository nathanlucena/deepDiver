"""Leva o mergulhador, a faca e os peixes para Assets/Sprites e junta os dados deles no animacoes.json.

O mergulhador vem de mergulhador/base/jogo/ (empacotar.py, a partir das imagens do usuário), os peixes
de peixes/ (montar_peixes.py) e a alga que puxa de alga/ (alga.py).
Aqui eles só são copiados.

Uso: python personagens.py
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixels import pasta, ARTE as R
SAIDA = pasta("Sprites", "Personagens")
PROTAGONISTA, PEIXES, ALGA = f"{R}/mergulhador/base/jogo", f"{R}/peixes", f"{R}/alga"

for origem, destino in ((f"{PROTAGONISTA}/mergulhador.png", "mergulhador"), (f"{PROTAGONISTA}/mergulhador-praia.png", "mergulhador-praia"), (f"{PROTAGONISTA}/faca.png", "faca"),
                        (f"{PEIXES}/peixe-passivo-folha.png", "peixe-passivo"), (f"{PEIXES}/peixe-agressivo-folha.png", "peixe-agressivo"),
                        (f"{PEIXES}/peixe-espada-folha.png", "peixe-espada"),
                        (f"{ALGA}/alga-que-puxa-folha.png", "alga-que-puxa")):
    shutil.copyfile(origem, f"{SAIDA}/{destino}.png")

dados = lambda p: json.load(open(f"{p}/animacoes.json", encoding="utf-8"))
peixes = dados(PEIXES)
info = {"mergulhador": dados(PROTAGONISTA)["mergulhador"], "peixe-passivo": peixes["peixe-passivo"], "peixe-agressivo": peixes["peixe-agressivo"], "peixe-espada": peixes["peixe-espada"],
        "alga-que-puxa": dados(ALGA)["alga-que-puxa"]}
json.dump(info, open(f"{R}/animacoes.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
