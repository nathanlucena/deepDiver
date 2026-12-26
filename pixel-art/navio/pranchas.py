"""Gera as pranchas em previa/: antes-e-depois, andares, surgindo e brilho. Uso: python -X utf8 -B pranchas.py

Lê pecas/ (rode o montar.py antes) e antes/. Tudo é montado a 32 px por unidade; a arte de 16 entra dobrada.
"""
import os
from cena import *
SAIDA = f"{AQUI}/previa"; OURO = P.OURO; legenda = P.legenda
ANTES, DEPOIS = pecas(f"{AQUI}/antes", 2), pecas(f"{AQUI}/pecas", 1)
AGUA = hx("#1c3d7f")


def solto(q, w, h, cor=AGUA):
    T = tela(w, h, cor); por(T, q, (w - len(q[0])) // 2, h - len(q)); return T


def antes_e_depois():
    """As peças sem escurecer, e o andar 11 com o véu, na mesma escala."""
    E, m = 4, 24; w = 352; X = w * E + 2 * m; T = tela(2 * w * E + 3 * m, 1168, PAINEL)
    for i, (D, t) in enumerate(((ANTES, "Antes  16 px por unidade"), (DEPOIS, "Depois  32 px por unidade"))):
        x = m + i * (w * E + m); legenda(T, x, 34, t, OURO, 6)
        c = tela(w, 104, AGUA); por(c, D["navio"], 20, 104 - 92 - 4); por(c, D["bau"], 256, 104 - 34 - 4); por(T, amplia(c, E), x, 80)
        legenda(T, x, 520, "No andar 11, escurecido e com o véu de 24 por cento", TINTA, 4)
        por(T, amplia(corta(andar(11, D["surgindo"][7], D["bau"], heroi=("nadando", 1, 104, 40, 1)), 122, 24), E), x, 556)
    png(f"{SAIDA}/antes-e-depois.png", T)


def andares():
    E, m = 4, 24; T = tela(352 * E + 2 * m, 3 * (146 * E + 56) + m, PAINEL)
    for i, (k, h) in enumerate(((7, ("nadando", 1, 58, 26, 1)), (11, ("nadando", 3, 92, 16, 1)), (15, ("parado", 0, 116, 10, 1)))):
        y = 34 + i * (146 * E + 56); legenda(T, m, y, f"Andar {k}  véu de {round(VEU[k] * 100)} por cento", OURO, 5)
        por(T, amplia(corta(andar(k, DEPOIS["surgindo"][7], brilho=DEPOIS["brilho"][5 if k == 11 else 0], heroi=h), 122, 24), E), m, y + 32)
    png(f"{SAIDA}/andares.png", T)


def surgindo():
    """Os 8 quadros nos três andares, com o véu."""
    E, m = 2, 16; w, h = 200, 112; T = tela(3 * (w * E + m) + m, 8 * (h * E + 30) + 56, PAINEL)
    for j, k in enumerate((7, 11, 15)):
        x = m + j * (w * E + m); legenda(T, x, 24, f"Andar {k}", OURO, 5)
        for i, q in enumerate(DEPOIS["surgindo"]):
            y = 60 + i * (h * E + 30); legenda(T, x, y, f"Quadro {i + 1}", TINTA, 3)
            por(T, amplia([l[12:12 + w] for l in corta(andar(k, q), 104, 8)], E), x, y + 20)
    png(f"{SAIDA}/surgindo.png", T)


def brilho():
    E, m = 6, 20; w, h = 60, 54; T = tela(4 * (w * E + m) + m, 2 * (h * E + 50) + 390, PAINEL)
    for i, q in enumerate(DEPOIS["brilho"]):
        x, y = m + i % 4 * (w * E + m), 24 + i // 4 * (h * E + 50); legenda(T, x, y, f"Quadro {i}", OURO, 4)
        c = [l[BX - 10:BX - 10 + w] for l in corta(andar(11, brilho=q), 48, 6)]; por(T, amplia(c, E), x, y + 26)
    y = 24 + 2 * (h * E + 50); legenda(T, m, y, "De longe  andares 7, 11 e 15, com o véu", OURO, 4)
    for j, k in enumerate((7, 11, 15)): por(T, amplia([l[150:340] for l in corta(andar(k, DEPOIS["surgindo"][7], brilho=DEPOIS["brilho"][5]), 104, 16)], 2), m + j * (380 + m), y + 26)
    png(f"{SAIDA}/brilho.png", T)


if __name__ == "__main__":
    os.makedirs(SAIDA, exist_ok=True); antes_e_depois(); andares(); surgindo(); brilho()
