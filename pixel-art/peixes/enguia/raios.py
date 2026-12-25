"""Choque da enguia: 3 quadros de 64x112 que se emendam lado a lado. Toda conta em x é feita em módulo 64: a emenda é
exata por construção, inclusive nos galhos. O fundo fica transparente."""
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "comum"))
from motor_a2 import Tela, V4
W, H = 64, 112; BRANCO, CIANO, AZUL = "#ffffff", "#7fdcff", "#2f7fe0"
FIOS = [(18, 9, 1), (37, 4, 0), (56, 10, 1), (75, 4, 0), (94, 9, 1)]       # altura, balanço e se é raio forte

def caminho(y0, amp, r):
    """Altura em cada coluna: curva larga por deslocamento do ponto médio, em anel, e um tremido curto por cima."""
    q = [y0 + r.uniform(-1, 1) * amp * .5 for _ in range(2)]; f = amp * .9
    while len(q) < 16:
        q = [v for k, a in enumerate(q) for v in (a, (a + q[(k + 1) % len(q)]) / 2 + r.choice((-1, 1)) * r.uniform(.35, 1) * f)]; f *= .62
    xs = [0] + [4 * k + r.choice((-1, 0, 1)) for k in range(1, 16)] + [W]; q = [max(y0 - amp, min(y0 + amp, v)) for v in q]; q.append(q[0]); a = []
    for k in range(16): a += [round(q[k] + (q[k + 1] - q[k]) * (x - xs[k]) / (xs[k + 1] - xs[k])) for x in range(xs[k], xs[k + 1])]
    return a
def quadro(n):
    T = Tela(W, H); nucleo, luz = set(), set()
    def liga(m, x, ya, yb):                                  # tapa os degraus altos, meio em cada coluna
        meio = (ya + yb) // 2; s = 1 if yb > ya else -1
        for y in range(ya, meio, s): m.add((x % W, y))
        for y in range(yb, meio - s, -s): m.add(((x + 1) % W, y))
    for k, (y0, amp, forte) in enumerate(FIOS):
        r = random.Random(1000 * (k + 1) + n); a = caminho(y0, amp, r); m = nucleo if forte else luz
        for x in range(W):
            m.add((x, a[x])); liga(m, x, a[x], a[(x + 1) % W])
            if forte: m.add((x, a[x] + 1))
        if forte:                                            # dois galhos que saem do raio e morrem no caminho do vizinho
            for g in range(2):
                x = (r.randrange(26) + 32 * g) % W; y = a[x]; d = -1 if (g + k + n) % 2 else 1; ida = 1
                for trecho in range(r.randint(4, 6)):        # pernas curtas, ora inclinadas, ora quase em pé
                    ida = -ida if trecho and r.random() < .45 else ida
                    for passo in range(r.randint(3, 5)):
                        x += ida if trecho % 2 == 0 or passo % 3 == 0 else 0; y += d; luz.add((x % W, y))
    dentro = lambda m: {q for q in m if 0 <= q[1] < H}
    viz = lambda m: {((x + a) % W, y + b) for x, y in m for a, b in V4}
    borda = viz(nucleo) - nucleo; fora = viz(borda | luz | nucleo) - borda - luz - nucleo
    T.pinta(dentro(fora), AZUL); T.pinta(dentro(luz | borda), CIANO); T.pinta(dentro(nucleo), BRANCO); T.linhas = set(); return T
RAIOS = [quadro(i) for i in range(3)]
