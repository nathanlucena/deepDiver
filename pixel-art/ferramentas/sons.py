"""Gera os 8 efeitos e o ambiente em Assets/Audio: WAV de 44,1 kHz, 16 bits, mono. Só biblioteca padrão."""
import math, os, random, struct, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixels import pasta
SR = 44100
D = pasta("Audio")
random.seed(7)
def filtro(x, corte):
    """Passa-baixa; o corte pode variar no tempo (função de 0 a 1)."""
    y = z = 0.0; s = []; n = len(x)
    for i, v in enumerate(x):
        a = 1 - math.exp(-2 * math.pi * (corte(i / n) if callable(corte) else corte) / SR)
        y += a * (v - y); z += a * (y - z); s.append(z)
    return s
def ruido(t): return [random.uniform(-1, 1) for _ in range(int(SR * t))]
def tom(t, f, forma="sen"):
    fase = 0.0; s = []; n = int(SR * t)
    for i in range(n):
        fase += f(i / n) / SR; p = fase % 1
        s.append(math.sin(2 * math.pi * p) if forma == "sen" else 4 * abs(p - .5) - 1 if forma == "tri" else (1 if p < .5 else -1))
    return s
def env(x, ataque, queda=3.0):
    n = len(x); a = max(1, int(ataque * SR))
    return [v * min(1, i / a) * (1 - i / n) ** queda for i, v in enumerate(x)]
def soma(*ps):
    n = max(int(o * SR) + len(x) for x, o, _ in ps); s = [0.0] * n
    for x, o, g in ps:
        k = int(o * SR)
        for i, v in enumerate(x): s[k + i] += v * g
    return s
def norma(x, pico):
    m = max(map(abs, x)); return [v * pico / m for v in x]
def gravar(nome, x, pico):
    with wave.open(f"{D}/{nome}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", round(v * 32767)) for v in norma(x, pico)))
    print(f"{nome}: {len(x) / SR:.2f} s")
bolha = lambda f, t=.07: env(tom(t, lambda p: f * (1 + .9 * p)), .004, 2)
sino = lambda f, t: env([a + .35 * b for a, b in zip(tom(t, lambda p: f), tom(t, lambda p: f * 2.76))], .003, 4)
nota = lambda f, t: env(tom(t, lambda p: f, "tri"), .008, 2)

gravar("bracada", soma((norma(env(filtro(ruido(.38), lambda p: 500 + 1500 * math.sin(math.pi * p)), .06, 1.6), 1), 0, 1),
                       (bolha(420), .12, .35), (bolha(600), .19, .3), (bolha(520), .26, .25)), .7)
gravar("mergulho", soma((norma(env(filtro(ruido(.5), lambda p: 1500 * (1 - p) ** 2 + 180), .02, 1.6), 1), 0, 1),
                        (env(tom(.4, lambda p: 260 - 170 * p), .01, 2), 0, .5)), .7)
gravar("ataque", env(filtro(ruido(.13), lambda p: 2500 + 5000 * p), .02, 2), .55)
gravar("acerto", soma((env(tom(.16, lambda p: 320 - 230 * p), .002, 3), 0, 1), (env(filtro(ruido(.06), 5000), .001, 3), 0, 1.2),
                      (bolha(700, .06), .07, .4)), .8)
gravar("dano", soma((env(tom(.32, lambda p: 230 - 130 * p, "quad"), .004, 2), 0, .5), (env(filtro(ruido(.2), 900), .002, 2), 0, 1)), .75)
gravar("perola", soma((sino(1318.5, .3), 0, .8), (sino(1975.5, .45), .07, 1)), .6)
gravar("vitoria", soma(*[(nota(f, .5 if i == 4 else .2), i * .12, 1) for i, f in enumerate((523.25, 659.25, 783.99, 659.25, 1046.5))],
                       (nota(783.99, .5), .48, .6)), .7)
gravar("derrota", soma(*[(nota(f, .7 if i == 3 else .3), i * .2, 1) for i, f in enumerate((392, 349.23, 311.13, 196))]), .7)

# Ambiente: 12 s de ruído grave; o fim se mistura com o começo, então o loop não tem corte.
T, X = 12, 2
n, x = T * SR, X * SR
g = filtro(ruido(T + X), 260); m = filtro(ruido(T + X), 700)
g, m = norma(g, 1), norma(m, 1)
base = [a + .25 * b for a, b in zip(g, m)]
loop = [base[i] * math.sqrt(i / x) + base[n + i] * math.sqrt(1 - i / x) if i < x else base[i] for i in range(n)]
loop = [v * (.8 + .2 * math.sin(2 * math.pi * 2 * i / n)) for i, v in enumerate(loop)]
for o in (1.1, 3.4, 5.9, 8.2, 10.4):      # grupos de bolhas ao longe, longe da emenda
    for k in range(3):
        for i, v in enumerate(bolha(random.uniform(260, 480), .09)): loop[int((o + k * .1) * SR) + i] += v * .12
gravar("ambiente", loop, .5)
print("salto na emenda:", round(abs(loop[0] - loop[-1]), 4), "maior salto normal:", round(max(abs(a - b) for a, b in zip(loop, loop[1:])), 4))
