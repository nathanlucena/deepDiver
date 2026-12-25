"""Baiacu A2 em qualquer tamanho: o mesmo bicho do pequeno ao inflado, com o centro parado em (81, 80)."""
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "comum"))
from cores import *
from direcao_a2 import IRIS, IRIS_S, DENTE
BAI = ["#4f2430", "#87403a", "#b9623f", "#dc8f55", "#f4bd7e"]; BAR = ["#b39a92", "#dccab2", "#f8efda"]; BNA = ["#4f2430", "#b06a2a", "#e39a38", "#ffc862"]
PINTA = "#f8dca4"
W = H = 160; CX, CY = 81, 80.5
P0 = [(69, 80), (73, 74), (80, 71), (87, 72), (91, 76), (93, 80), (91, 85), (85, 90), (77, 90), (71, 85)]   # pequeno da A2
V0 = [(-1.25, .2), (-.75, .32), (-.29, .41), (.22, .39), (.63, .31), (1.25, .16), (1.1, 1.6), (-1.1, 1.6)]   # linha da barriga
PINTAS = [(-.59, -.58, 5.5), (-.29, -.81, 5), (-.25, -.44, 6), (-.8, -.27, 5), (.08, -.68, 5.5), (-.53, -.1, 6), (.05, -.92, 3.6), (-.86, .03, 4), (-.15, -.03, 5), (.37, -.78, 4), (.19, -.34, 4)]
NOCORPO = [(-.42, -.61), (-.08, -.54), (-.69, -.41), (-.41, -.25), (-.69, -.1), (-.05, -.24), (-.12, -.78), (.22, -.58), (-.63, .47), (-.29, .58), (.12, .66), (.46, .54)]


def espinho(T, x, y, ang, comp, larg, linha=K):
    """Cone claro, inteiro até a ponta: a linha do meio liga os pixels que o cone fino deixaria soltos."""
    c, s = math.cos(ang), math.sin(ang); m = cheio([(x - s * larg, y + c * larg), (x + c * comp, y + s * comp), (x + s * larg, y - c * larg)])
    u = m | set(risco([(x, y), (x + c * (comp - .5), y + s * (comp - .5))], False))
    T.contorno(u, linha)
    for q in u: T.por(*q, BAR[2] if larg < 1.5 or ((q[0] + .5 - x) * -s + (q[1] + .5 - y) * c) * (-s * LUZ[0] + c * LUZ[1]) > -.2 else BAR[0])


def desenha(rx, ry, esp=0, olho="normal", cauda=0, peito=0, dorso=0, sopro=1, vira=None):
    """rx, ry: raios do corpo. esp: comprimento dos espinhos. cauda, peito, dorso: giros em graus. vira: (graus, de barriga para cima)."""
    T = Tela(W, H); e = max(0, min(1, (rx - 12) / 47)); grande = e > .2; f = rx / 59
    ang, inv = vira or (0, False); ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def P(x, y):
        x, y = x - CX, (y - CY) * (-1 if inv else 1); return CX + x * ca - y * sa, CY + x * sa + y * ca
    def F(pts): return forma(*[P(p[0], p[1]) + tuple(p[2:]) for p in pts])
    def giro(pts, cx, cy, g):
        c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return [(cx + (p[0] - cx) * c - (p[1] - cy) * s, cy + (p[0] - cx) * s + (p[1] - cy) * c) + tuple(p[2:]) for p in pts]
    n = lambda u, v: (CX + u * rx, CY + v * ry)

    # cauda e, no pequeno, nadadeira de cima
    if grande:
        q = .37 + .63 * e; x0 = CX - rx + 2; leva = lambda pts: giro([(x0 + (p[0] - 24) * q, CY + 1 + (p[1] - 81) * q) + tuple(p[2:]) for p in pts], x0, CY, cauda)
        raios = [[(21, 78), (15, 72), (10, 66)], [(21, 81), (13, 81)], [(21, 84), (15, 90), (10, 95)]]
        T.fina(F(leva([(26, 76), (15, 67), (7, 62, 1), (11, 72), (12, 81), (10, 90), (6, 99, 1), (15, 95), (26, 86)])), BNA, [leva(r) for r in raios] if e > .5 else [], luz=BNA[0], base=(x0 + 3 * q, CY + 1))
    else:
        k = 1 + (rx - 12) * .04; d = CX - rx - 69; leva = lambda pts: giro([(69 + (p[0] - 69) * k + d, 80 + (p[1] - 80) * k) + tuple(p[2:]) for p in pts], 69 + d, 80, cauda)
        T.fina(F(leva([(71, 78), (66, 75), (62, 73, 1), (64, 80), (62, 88, 1), (67, 85), (71, 82)])), BNA, [[P(*p) for p in leva([(69, 80), (65, 80)])]], luz=BNA[0], base=P(71 + d, 80))
        y0 = CY - ry; T.fina(F(giro([(74, y0 + 4, 1), (72.5, y0 - 2, 1), (78, y0 - 2), (83, y0 + 3, 1)], 81, y0 + 2, dorso)), BNA, luz=BNA[0], base=P(80, y0 + 9))

    # espinhos da borda, atrás do corpo
    if esp:
        for i in range(28):
            a = -math.pi / 2 + (i + .5) * 2 * math.pi / 28; g = math.degrees(a) % 360
            if abs(g - 180) < (14 if e > .4 else 24) or g < 19 or g > 348 or (not grande and (i % 2 or 150 < g < 210 or 232 < g < 262)): continue
            c, s = math.cos(a), math.sin(a); L = esp * (1 if i % 2 == 0 else .84) + 2
            espinho(T, CX + (rx - 2) * c, CY + (ry - 2) * s, a, L, 1.25 + 1.95 * e if grande else 1.3)

    # corpo: a forma da A2 pequena abre até virar esfera; o focinho é uma saliência do próprio corpo
    c0 = curva(P0); pol = []
    for x, y in c0:
        u, v = (x - 81) / 12, (y - 80.5) / 9.7; r = math.hypot(u, v); k = r * (1 - e) + e if grande else r
        a = math.atan2(v, u); b = 1 + e * .15 * math.exp(-((a - .07) / .15) ** 2) if grande else 1
        pol.append(n(math.cos(a) * k * b, math.sin(a) * k * b))
    corpo = cheio([P(*p) for p in pol]); ventre = F([n(*p) for p in V0])
    if grande:
        v = esfera(corpo, CX, CY, rx, ry); mx, my = CX + rx * 1.0, CY + ry * .07; R = 15 * f
        for (x, y) in corpo:                                          # volume do focinho somado ao da esfera
            d = math.hypot(x + .5 - mx, y + .5 - my) / R
            if d < 1: v[x, y] += (1 - d * d) * (.52 - .02 * (y - my) / f)
        for q in corpo - ventre:                                      # o rosto não cai no tom mais escuro
            if q[0] > CX and q[1] > CY - .3 * ry: v[q] = max(v[q], .04)
        T.parte(corpo, BAI, v=v, zonas=[(ventre, BAR, .62)], soma=lambda x, y: -.14, luz=BAI[0], rim=BAR[0])
    else:
        v = T.parte(corpo, BAI, 9 + (rx - 12) * .5, zonas=[(ventre, BAR, .7)], soma=lambda x, y: -.3 + (rx - 12) * .02, luz=BAI[0], rim=BAR[0])

    # pintas creme
    if grande:
        for a, b, r in PINTAS:
            x, y = n(a, b)
            for p in (elipse(x, y, r * f, r * f * .88) & corpo) - ventre: T.por(*p, PINTA if v[p] > .25 else BAI[4] if v[p] > 0 else BAI[3])
    else:
        for a, b in ((-.62, -.31), (-.29, -.72), (-.2, -.2), (.12, -.52)):
            x, y = P(*n(a, b)); x, y = round(x - .6), round(y - .6); T.pinta({(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)} & corpo, PINTA)
    if e > .55:
        for a, b in NOCORPO:
            x, y = n(a, b); g = math.atan2(b, a - .07)
            espinho(T, x, y, g, (7 + 6 * math.hypot(a, b)) * f * min(1, esp / 16), 2.6 * f, linha=BAI[0] if b < .3 else BAI[1])

    # olho: íris dourada; no susto aparece o branco em volta; fechado é um arco
    ox, oy = P(*n(.52, -.28)); r = 3 + 8 * e
    if olho == "fechado":
        m = elipse(ox, oy, r + .6, r + .6) & corpo; T.pinta(m, BAI[2])
        x, y = int(ox), int(oy); s = -1 if inv else 1
        T.pinta({(x - 2, y), (x - 1, y + s), (x, y + s), (x + 1, y + s), (x + 2, y)}, K)
    elif olho == "largo":
        r = r if grande else 4.4; o = elipse(ox, oy, r, r); T.contorno(o); T.pinta(o, BAR[2]); T.pinta({(x, y) for x, y in o if y > oy + r * .64}, BAR[1])
        q = elipse(ox + .07 * r, oy, r * .8, r * .8); T.pinta(q, IRIS); T.pinta({(x, y) for x, y in q if y > oy + r * .2}, IRIS_S)
        T.pinta(elipse(ox + .1 * r, oy, r * .46, r * .46), K); b = 2 if e > .5 else 1; x, y = int(ox - r * .2), int(oy - r * .3)
        for i in range(b):
            for j in range(b): T.ponto(x + i, y + j, "#ffffff")
    else:
        from direcao_a2 import olho as olho_a2
        olho_a2(T, round(ox * 2) / 2, round(oy * 2) / 2, r, .7)

    # boca
    if grande:
        bx, by = CX + rx * 1.15, CY + ry * .07; s = f * sopro
        lab1, lab2 = elipse(bx - 5 * f, by - 3.6 * s, 6.4 * f, 3.7 * f) & corpo, elipse(bx - 5.4 * f, by + 4 * s, 5.4 * f, 3.3 * f) & corpo
        # vinco macio atrás dos lábios, sem linha escura: a boca nasce do focinho
        T.pinta((alarga(lab1 | lab2) & corpo) - {p for p in corpo if p[0] > bx - 3 * f}, BAI[1])
        T.pinta(lab2, BAI[2]); T.pinta({(x, y) for x, y in lab2 if (x, y - 1) not in lab2 or (x, y - 2) not in lab2 and f > .7}, BAI[3])
        T.pinta(lab1, BAI[3]); T.pinta({(x, y) for x, y in lab1 if (x, y - 1) not in lab1 or (x, y - 2) not in lab1 and f > .7}, BAI[4])
        y0, y1 = round(by - .9 * s), round(by + 1.6 * s)
        fresta = {(x, y) for x, y in corpo if y0 <= y < max(y1, y0 + 1) and x > bx - 9 * f}; T.pinta(fresta, K)
        if f > .6: T.pinta({(x, y) for x, y in fresta if x > bx - 4.5 * f and y < y0 + (2 if f > .8 else 1)}, DENTE)
        if e > .55: T.linha([n(.63, .0), n(.7, .1), n(.65, .2)], BAI[1], corpo)
    else:
        bx, by = round(CX + rx * .97), round(CY + ry * .16)
        q = [(-1, 0), (-2, 0), (-3, 1)]; c = [(-1, -1), (-2, -1)]
        for d, cor in ((q, K), (c, BAI[3])):
            for a, b in d:
                x, y = P(bx + a + .5, by + b + .5); x, y = int(x), int(y)
                if (x, y) in corpo: T.por(x, y, cor)

    # nadadeira do peito
    if grande:
        q = .33 + .67 * e; rx0, ry0 = CX + 1, CY + 3.5 + 7.5 * e
        leva = lambda pts: [P(*p[:2]) + tuple(p[2:]) for p in giro([(rx0 + (p[0] - 82) * q, ry0 + (p[1] - 91.5) * q) + tuple(p[2:]) for p in pts], rx0, ry0, peito)]
        T.fina(forma(*leva([(82, 86, 1), (73, 82), (62, 84, 1), (64, 91), (61, 98, 1), (72, 100), (82, 97, 1)])), BNA, [leva(r) for r in ([(80, 89), (66, 86)], [(80, 92), (67, 92)], [(80, 95), (66, 97)])] if e > .5 else [], linha=BAI[0], base=(rx0 + 2, ry0))
    else:
        k = 1 + (rx - 12) * .04; pts = giro([(82 + (p[0] - 82) * k, 84 + (p[1] - 84) * k) + tuple(p[2:]) for p in [(82, 82, 1), (78, 81), (75.5, 84), (78, 87, 1), (82, 86)]], 82, 84, peito)
        T.fina(F(pts), BNA, linha=BAI[0], base=P(83, 84))
    return T


def quadros():
    q = []
    # pequeno: corpo parado; cauda, peito e dorso remam
    for c, p, d in ((12, -16, 0), (0, 6, 8), (-12, 24, 0), (0, 6, -8)): q.append(desenha(12, 9.7, 0, "normal", c, p, d))
    # aviso: pulsa e volta, cada vez maior, com os espinhos furando a pele
    for rx, ry, s, p in ((13.5, 11, 3.6, 10), (17, 14.5, 5.5, -14), (15, 12.5, 4.6, 10), (20, 17, 7.5, -14)): q.append(desenha(rx, ry, s, "largo", 0, p))
    # inflar, grande e murchar
    for rx, ry, s in ((28, 25, 9), (43, 40, 13), (55, 53, 16)): q.append(desenha(rx, ry, s, "largo"))
    q += [desenha(59, 59, 17, "largo", 5, -7, sopro=1), desenha(60, 58, 17, "largo", -5, 7, sopro=1.25)]
    for rx, ry, s, o in ((41, 38, 11, "largo"), (24.5, 21.5, 6, "largo"), (14, 11.3, 0, "normal")): q.append(desenha(rx, ry, s, o, sopro=1.5))
    # derrota: sempre a partir do pequeno
    q += [None, desenha(12, 9.7, 0, "fechado", 14, 30, 6, vira=(-14, False)), desenha(12, 9.7, 0, "fechado", -8, 40, 0, vira=(12, True))]
    acerta_cores([T for T in q if T]); q[16] = clarao(q[0]); return q
