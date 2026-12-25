"""Direção A2: os bichos da A como animais no ambiente deles. Olho redondo e atento, boca em repouso, corpo da espécie.
O perigo fica na silhueta, na cor e no tamanho; a ameaça, na animação de aviso."""
from motor_a2 import *

DENTE, IRIS, IRIS_S, BOCA = "#f7f3df", "#f2b63c", "#b8712c", "#5a1838"


def olho(T, cx, cy, r, pupila=.62, aro=IRIS, aro_s=IRIS_S, brilho=1, linha=K):
    """Olho de peixe: íris em anel, pupila redonda e um brilho em cima, à esquerda."""
    m = elipse(cx, cy, r, r); T.contorno(m, linha); T.pinta(m, aro); T.pinta({(x, y) for x, y in m if y + .5 > cy + r * .45}, aro_s)
    q = elipse(cx, cy, r * pupila, r * pupila); T.pinta(q, K)
    x, y = int(cx - r * pupila * .45), int(cy - r * pupila * .55)
    for i in range(brilho):
        for j in range(brilho): T.ponto(x + i, y + j, "#ffffff")
