"""Alga que puxa A2: anêmona sem rosto, com a base parada e os tentáculos em poses."""
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "comum"))
from cores import *
W, H = 64, 80
C = ["#4a1a52", "#842f7c", "#bd4f9c", "#e98bb4", "#ffc6cf"]; E = ["#33154a", "#5f2370", "#8c3a8c"]; V = ["#b83a5c", "#ff8472", "#ffc48c"]; F = ["#14353d", "#1c5f5c", "#2f8f6e", "#6cc08a"]
RF, RT = (4, 3.8, 3.3, 2.8, 2.2, 1.5, .9), (3.4, 3, 2.5, 2, 1.5, 1)       # raio do pé à ponta: frente e trás
# repouso: é a A2. Ordem: trás (esquerda, direita), frente (esquerda longa, direita longa, esquerda alta, direita curta)
REPOUSO = [[(27, 60), (24, 48), (26, 37), (31, 30), (35, 32), (34, 36)], [(40, 60), (44, 50), (43, 42), (39.5, 37), (37, 39), (36, 42)],
           [(19, 62), (9, 57), (5.5, 47), (8, 38), (14, 34), (18, 38), (16, 42)], [(45, 62), (55, 56), (58.5, 45), (56, 34), (50, 29), (45, 33), (47, 37)],
           [(26, 64), (18, 54), (17, 42), (17, 31), (22, 25), (27, 27), (26, 31)], [(38, 64), (45, 60), (48, 53), (47, 46), (42, 45), (41, 48), (43, 51)]]
# bote: junta, dispara para cima aberto e fecha as pontas no alto
JUNTA = [[(27, 60), (24, 50), (25, 41), (28, 33), (31, 28), (33, 24)], [(40, 60), (42, 50), (41, 41), (39, 34), (37, 29), (36, 25)],
         [(19, 62), (12, 55), (11, 45), (13, 35), (16, 27), (20, 21), (24, 18)], [(45, 62), (52, 55), (53, 45), (51, 35), (48, 27), (44, 21), (40, 18)],
         [(26, 64), (20, 54), (20, 43), (22, 32), (25, 23), (28, 17), (31, 14)], [(38, 64), (44, 57), (45, 48), (44, 39), (42, 32), (39, 27), (36, 25)]]
ESTICA = [[(27, 60), (24, 47), (22, 35), (22, 24), (23, 16), (25, 10)], [(40, 60), (42, 47), (43, 36), (43, 26), (42, 18), (40, 12)],
          [(19, 62), (10, 53), (7, 41), (6, 29), (7, 18), (9, 11), (12, 6)], [(45, 62), (54, 53), (57, 41), (58, 29), (57, 18), (55, 11), (52, 6)],
          [(26, 64), (19, 52), (17, 39), (17, 26), (18, 15), (20, 8), (23, 4)], [(38, 64), (45, 54), (47, 42), (48, 30), (47, 19), (45, 11), (42, 6)]]
FECHA = [[(27, 60), (17, 50), (14, 40), (14, 29), (17, 20), (22, 15)], [(40, 60), (48, 50), (50, 40), (50, 29), (47, 21), (42, 16)],
         [(19, 62), (8, 54), (5, 41), (7, 26), (16, 14), (27, 9), (36, 10)], [(45, 62), (56, 54), (59, 41), (57, 26), (48, 15), (38, 11), (30, 12)],
         [(26, 64), (15, 58), (9, 50), (12, 42), (19, 42), (28, 46), (36, 49)], [(38, 64), (49, 58), (55, 50), (52, 42), (45, 43), (36, 49), (27, 52)]]
# segurando: os longos fecham por cima da cabeça e os curtos dão a volta no peito; o rosto do mergulhador fica à vista
SEGURA = [[(27, 60), (17, 51), (13, 42), (12, 33), (14, 26), (18, 21)], [(40, 60), (48, 51), (51, 42), (52, 33), (50, 26), (46, 22)],
          [(19, 62), (8, 55), (5, 43), (7, 29), (16, 18), (27, 14), (37, 16)], [(45, 62), (56, 55), (59, 43), (57, 30), (48, 20), (38, 17), (29, 19)],
          [(26, 64), (14, 60), (8, 53), (12, 47), (22, 49), (33, 52), (42, 52)], [(38, 64), (50, 61), (56, 54), (52, 48), (42, 50), (31, 55), (21, 57)]]
# derrota: perdem a força e caem para os lados
CAI = [[(27, 60), (22, 53), (18, 48), (13, 47), (10, 50), (9, 54)], [(40, 60), (44, 53), (48, 49), (52, 49), (54, 52), (55, 56)],
       [(19, 62), (12, 58), (7, 56), (5, 60), (5, 65), (6, 70), (8, 73)], [(45, 62), (52, 58), (57, 57), (59, 61), (59, 66), (58, 71), (56, 74)],
       [(26, 64), (22, 55), (18, 50), (13, 51), (11, 56), (11, 62), (13, 66)], [(38, 64), (43, 57), (48, 54), (52, 57), (53, 62), (52, 67), (50, 70)]]
CAIDA = [[(27, 64), (22, 60), (17, 58), (12, 60), (9, 64), (8, 69)], [(40, 64), (45, 60), (49, 59), (53, 62), (55, 66), (56, 71)],
         [(19, 66), (13, 64), (8, 65), (5, 69), (5, 73), (7, 76), (10, 77)], [(45, 66), (51, 64), (56, 65), (59, 69), (59, 73), (57, 76), (54, 77)],
         [(26, 68), (21, 63), (16, 63), (13, 67), (12, 72), (14, 76), (17, 77)], [(38, 68), (43, 64), (48, 64), (51, 68), (52, 72), (50, 76), (47, 77)]]


def braco(T, pts, raios, dentro, rampa=C, ventosas=True):
    P = [p + (r,) for p, r in zip(pts, raios)]; m, v, t, lado = tubo(P); inn = {p for p in m if lado[p] * dentro > .35 and t[p] > .1}
    T.parte(m, rampa, v=v, zonas=[(inn, V, .25)] if ventosas else (), luz=rampa[0])
    c = curva(pts, False, 14)
    if ventosas:
        for i in range(12, len(c) - 20, 8):
            k = min(len(P) - 2, i // 14); r = P[k][2]; a, b = c[i - 1], c[i + 1]; q = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            x, y = c[i][0] - (b[1] - a[1]) / q * r * .8 * dentro, c[i][1] + (b[0] - a[0]) / q * r * .8 * dentro; T.pinta({(int(x), int(y)), (int(x) + 1, int(y))} & m, V[2])


def desenha(pose, murcha=0, folha_x=0, vira=1):
    """pose: os seis tentáculos. murcha: quanto a coluna baixa. folha_x: balanço das folhas. vira: -1 põe as ventosas para baixo."""
    T = Tela(W, H)
    braco(T, pose[0], RT, 1, E, False); braco(T, pose[1], RT, -1, E, False)
    for a, b in (([(20, 80), (11, 75), (4 + folha_x, 65, 1), (3 + folha_x * .5, 74), (8, 80, 1)], [(14, 79), (8, 74), (5 + folha_x, 68)]), ([(44, 80), (53, 76), (60 + folha_x, 68, 1), (60 + folha_x * .5, 75), (55, 80, 1)], [(50, 79), (56, 75), (59 + folha_x, 71)])):
        m = forma(*a); T.parte(m, F, 5, luz=F[0]); T.linha(b, F[1], m)
    q = lambda y: 80 - (80 - y) * (1 - murcha)
    corpo = forma((12, 80, 1), (16, q(76)), (18, q(70)), (17, q(62)), (24, q(58)), (40, q(58)), (47, q(62)), (46, q(70)), (48, q(76)), (52, 80, 1)); T.parte(corpo, C, 13, soma=lambda x, y: -.1, luz=C[0])
    for x, d in ((24, -2), (32, 0), (40, 2)): T.linha([(x, q(66)), (x + d * .4, q(73)), (x + d * 1.6, 80)], C[1], corpo)
    disco = elipse(32, q(61), 17, 5.2); T.parte(disco, C, 5, luz=C[0]); T.pinta(elipse(32, q(61.5), 12, 3), C[1])
    for k in (2, 3, 4, 5): braco(T, pose[k], RF if k < 4 else [r * .9 for r in RF], vira if k in (2, 4) else -vira)
    return T


def balanco(i, forca=2.2):
    """Correnteza: cada tentáculo balança com atraso, nada no pé e tudo na ponta."""
    r = []
    for k, t in enumerate(REPOUSO):
        n = len(t) - 1; f = math.pi / 2 * i - (0, .9, .2, 1.1, .6, 1.5)[k]
        r.append([(min(60.5, max(3.5, x + forca * (j / n) ** 1.3 * math.sin(f - .8 * j / n))), y + .8 * (j / n) * math.cos(f - .8 * j / n)) for j, (x, y) in enumerate(t)])
    return r


def aperta(pose, q):
    """O abraço fecha e desce um pouco, sem mexer nos pés."""
    return [[(x + (32 - x) * q * min(1, j / 2), y + 12 * q * min(1, j / 2)) for j, (x, y) in enumerate(t)] for t in pose]


def quadros():
    q = [desenha(balanco(i), folha_x=round(1.2 * math.sin(math.pi / 2 * i))) for i in range(4)] + [desenha(JUNTA), desenha(ESTICA), desenha(FECHA)]
    q += [desenha(SEGURA), desenha(aperta(SEGURA, .07)), None, desenha(CAI, .06, vira=-1), desenha(CAIDA, .22, vira=-1)]
    acerta_cores([T for T in q if T]); q[9] = clarao(q[0]); return q
