"""Placa da vida com mais de 3 corações (Sprint 10, Coração de Coral): até 3 inteiros; 4 e 5 sobrepostos, a cada 12 e
9 px; de 6 a 10, um coração e o número ("8/10"). Grava a barra de 10 px em pecas/barra-10px.png, as medidas em
pecas/coracoes.json e a prancha em design/amostras/coracoes-da-vida.png.
Uso: python -X utf8 -B coracoes.py
"""
import json
from base import *

PECAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pecas")
BARRA = [[p == "#" for p in l] for l in
         "....## ....## ...##. ...##. ..##.. ..##.. .##... .##... ##.... ##....".split()]
FONTE[10]["/"] = BARRA

ALTURA, CORACAO, BORDA = 18, 16, 1
PASSO = {1: 16, 2: 16, 3: 16, 4: 12, 5: 9}       # de um coração ao próximo, pela vida máxima
NUMERO_X, NUMERO_Y, ESPACO = 20, 4, 1           # como na placa dos peixes
SOBRA = 2                                       # depois do número, até a borda


def largura_da_placa(atual, maxima):
    if maxima in PASSO:
        return 2 * BORDA + CORACAO + PASSO[maxima] * (maxima - 1)
    return NUMERO_X + largura(f"{atual}/{maxima}", 10) + SOBRA


def placa_da_vida(T, x, y, atual, maxima):
    placa(T, x, y, largura_da_placa(atual, maxima), ALTURA)
    if maxima in PASSO:
        # Da esquerda para a direita: o da direita fica por cima do da esquerda.
        for i in range(maxima):
            por(T, ICONE["coracao-cheio" if i < atual else "coracao-vazio"], x + BORDA + PASSO[maxima] * i, y + BORDA)
    else:
        por(T, ICONE["coracao-cheio" if atual > 0 else "coracao-vazio"], x + BORDA, y + BORDA)
        numero(T, x + NUMERO_X, y + NUMERO_Y, f"{atual}/{maxima}", 10, "branco")


def prancha():
    casos = [(3, 3), (2, 3), (4, 4), (2, 4), (5, 5), (3, 5), (6, 6), (4, 6), (8, 10), (10, 10), (1, 10), (0, 10)]
    E, w, h = 6, 70, 26
    P = tela(4 * w * E + 24, 3 * (h * E + 50) + 24, hx(COR["fundo"]))
    for k, (a, m) in enumerate(casos):
        T = tela(w, h, hx("#4a8fc0")); ret(T, 60, 0, 10, h, "#2f6a9a")   # água e o começo do combo, em x 60
        placa_da_vida(T, 2, 2, a, m)
        x, y = 12 + (k % 4) * w * E, 12 + (k // 4) * (h * E + 50)
        texto(P, x, y, f"{a} DE {m}", COR["creme"], 5)
        por(P, amplia(T, E), x, y + 40)
    os.makedirs(AMOSTRAS, exist_ok=True)
    png(f"{AMOSTRAS}/coracoes-da-vida.png", P)


def conferir():
    maior = max(largura_da_placa(a, m) for m in range(1, 11) for a in range(m + 1))
    print(f"maior placa: {maior} px (o combo começa em x 60, a placa em x 2: cabe até {60 - 2 - 2})")
    assert maior <= 56, maior


if __name__ == "__main__":
    os.makedirs(PECAS, exist_ok=True)
    T = tela(6, 10); numero(T, 0, 0, "/", 10, "branco"); png(f"{PECAS}/barra-10px.png", T)
    with open(f"{PECAS}/coracoes.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"unidade": "px de arte", "altura": ALTURA, "coracao": CORACAO, "borda": BORDA,
                   "passo_pela_maxima": [PASSO[m] for m in range(1, 6)], "numero_xy": [NUMERO_X, NUMERO_Y],
                   "espaco_dos_algarismos": ESPACO, "sobra_depois_do_numero": SOBRA}, f, indent=1)
    prancha(); conferir()
