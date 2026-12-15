"""Monta os quadros do mergulhador, da faca e dos peixes em Assets/Sprites, e o animacoes.json.

Uso: python personagens.py [previa.png]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixels import ler, cores, png, folha, pasta, ARTE as R
SAIDA = pasta("Sprites", "Personagens")

pal, _ = ler(f"{R}/sprites/mergulhador.txt")
pal.update({"a": (143, 45, 48, 255), "A": (110, 33, 48, 255), "q": (185, 138, 46, 255), "Q": (140, 98, 40, 255)})
L, A, CX, CY = 32, 24, 4, 4      # quadro, e onde entra a grade de 24x16 (centro do corpo em 16,12)

TRONCO = """
..............kkkkk.....
.....kkkkkkk.kollook....
....kwggggggkolloookk...
....kgggggGGkolkkkkkkk..
.....kkkkkkkkookiiicckk.
....koolllllkookiwiccck.
....kooolllooookiiccckk.
....koooolloookkkkkkkk..
....kooooooooOkpppGGk...
....kkOOooooOOkkkkkk....
......kkkkkkkk..........""".strip("\n").split("\n")
PERNAS = {   # x, y do canto na grade de 24x16
"cima": (-2, 3, """
.kkk.....
kfffk....
kFfffkk..
.kFffook.
..kkkoook
....kOOok
.....kkk."""),
"meio": (-3, 7, """
.kkkk.kkkk
kffffkoook
kFfffooook
.kFFFkOOOk
..kkkkkkk."""),
"baixo": (-2, 8, """
.....kkk.
....kook.
...koook.
..kfkOk..
.kfffk...
kffffk...
kFFFk....
.kkk....."""),
}
BRACO = {
"faca": (10, 9, ["kkkkkkkkk.", "kollloopkk", "kOoooOpppk", ".kkkkkkkk."]),
"estocada": (11, 9, ["kkkkkkkkkkk.", "kolllloopkk.", "kOoooooOpppk", ".kkkkkkkkkk."]),
"solto": (9, 9, ["kkkkk...", "kolook..", ".koOok..", "..kOppk.", "..kkppk.", "....kk.."]),
}
LONGE = {   # o outro braço, atrás do corpo
"frente": (17, 7, ["kkkkkkk", "kaaappk", "kkkkkkk"]),
"alto": (19, -2, ["...kkk", "..kppk", ".kaapk", "kaaak.", "kaak..", "kak..."]),
"atras": (2, 9, ["...kkkkk", ".kkaaaak", "kppaakk.", ".kkkk..."]),
None: None}

def quadro(perto, longe, braco, outro=None, tilt=0, dy=0, rosto=None, faca=(20, 8)):
    """tilt > 0 levanta a cabeça: cada coluna sobe em degraus iguais, sem girar os pixels."""
    g = [["."] * L for _ in range(A)]
    def por(x0, y0, linhas, troca=None):
        for j, l in enumerate(linhas):
            for i, c in enumerate(l):
                x, y = x0 + i + CX, y0 + j + CY
                if c != ".":
                    assert 0 <= x < L and 0 <= y < A, (x, y)
                    g[y][x] = (troca or {}).get(c, c)
    partes = lambda n: (PERNAS[n][0], PERNAS[n][1], PERNAS[n][2].strip("\n").split("\n"))
    if LONGE[outro]: por(*LONGE[outro])
    x, y, l = partes(longe); por(x + 1, y, l, {"o": "a", "l": "a", "O": "A", "f": "q", "F": "Q"})
    por(*partes(perto))
    por(0, 0, TRONCO)
    if rosto == "dor":
        por(16, 4, ["ikick", "iikic", "ikick"][:3])
    por(*BRACO[braco])
    desvio = lambda cx: dy - (round((cx - 16) / 16 * tilt) if tilt else 0)
    s = [["."] * L for _ in range(A)]
    for x in range(L):
        for y in range(A):
            if g[y][x] != ".":
                ny = y + desvio(x)
                if 0 <= ny < A: s[ny][x] = g[y][x]
    for y in range(A - 1):      # a inclinação deixa pontas de um pixel: rebaixa cada uma
        for x in range(1, L - 1):
            if s[y][x] == "k" and s[y][x - 1] == s[y][x + 1] == "." and (y == 0 or s[y - 1][x] == ".") and s[y + 1][x] != ".":
                s[y][x], s[y + 1][x] = ".", "k"
    fx, fy = faca
    return s, (fx + CX + 6 - 16, 12 - (fy + CY + 3 + desvio(min(L, fx + CX))))   # centro da faca, em px, y para cima

def morto():
    s, _ = quadro("meio", "baixo", "solto", rosto="dor")
    return s[::-1], None

ANIM = {
"parado":  (4, True, [quadro("baixo", "meio", "faca"), quadro("baixo", "baixo", "faca", dy=-1, faca=(20, 8)),
                      quadro("meio", "baixo", "faca", dy=-1), quadro("baixo", "baixo", "faca")]),
"nadando": (8, True, [quadro("baixo", "cima", "faca"), quadro("meio", "meio", "faca"),
                      quadro("cima", "baixo", "faca"), quadro("meio", "meio", "faca", dy=-1)]),
"bracada": (10, False, [quadro("meio", "cima", "faca", "alto", 3), quadro("baixo", "meio", "faca", "frente", 4),
                        quadro("baixo", "baixo", "faca", "atras", 4)]),
"mergulho": (8, True, [quadro("cima", "meio", "faca", "atras", -4), quadro("meio", "cima", "faca", "atras", -4)]),
"ataque":  (12, False, [quadro("meio", "baixo", "estocada", faca=(23, 8)), quadro("baixo", "meio", "estocada", "atras", faca=(23, 8)),
                        quadro("baixo", "cima", "faca", faca=(20, 8))]),
"dano":    (8, False, [quadro("cima", "baixo", "solto", "alto", 4, rosto="dor", faca=(16, 14)),
                       quadro("meio", "baixo", "solto", "frente", 2, rosto="dor", faca=(16, 14))]),
"morto":   (1, False, [morto()]),
}
info = {"mergulhador": {"quadro": [L, A], "animacoes": {}}}
todos, n = [], 0
for nome, (fps, loop, qs) in ANIM.items():
    info["mergulhador"]["animacoes"][nome] = {"fps": fps, "repete": loop, "quadros": list(range(n, n + len(qs))),
                                              "faca_px": [q[1] for q in qs]}
    n += len(qs); todos += [cores(pal, q[0]) for q in qs]
png(f"{SAIDA}/mergulhador.png", folha(todos))

# ---- peixes
def cauda(g, col, quanto):
    """Encurta a cauda tirando colunas, como se ela virasse para o fundo."""
    fora = {col - 1 - i for i in range(quanto)}
    return ["." * quanto + "".join(c for x, c in enumerate(l) if x not in fora) for l in g]
def boca_aberta(g, col, lin):
    s = [l for l in g[:lin]] + [g[lin - 1][:0] + "." * col + g[lin][col:].replace("w", "k")] + [None]
    alto = len(g) + 1
    sai = [["."] * len(g[0]) for _ in range(alto)]
    for y, l in enumerate(g):
        for x, c in enumerate(l):
            if c == ".": continue
            sai[y + (1 if y >= lin and x >= col else 0)][x] = c
    for x in range(col, len(g[0])):
        if sai[lin][x] == "." and g[lin][x] != ".": sai[lin][x] = "k"
    return ["".join(l) for l in sai]
def peixe(nome, quadro_wh, quadros, dano, fps):
    p, g = ler(f"{R}/sprites/{nome}.txt")
    p["W"] = (255, 255, 255, 255)
    w, h = quadro_wh
    def enq(x):
        ox, oy = (w - len(x[0])) // 2, (h - len(g)) // 2
        s = [["."] * w for _ in range(h)]
        for j, l in enumerate(x):
            for i, c in enumerate(l): s[j + oy][i + ox] = c
        return cores(p, s)
    qs = [enq(q) for q in quadros(g)] + [enq(q) for q in dano(g)]
    n = len(quadros(g)); m = len(dano(g))
    info[nome] = {"quadro": [w, h], "animacoes": {
        "nadando": {"fps": fps, "repete": True, "quadros": list(range(n))},
        "dano": {"fps": 10, "repete": False, "quadros": list(range(n, n + m))}}}
    png(f"{SAIDA}/{nome}.png", folha(qs)); return qs
branco = lambda g: ["".join(c if c in ".k" else "W" for c in l) for l in g]
def olho_x(g, x, y):
    s = [list(l) for l in g]
    for dx, dy in ((0, 0), (2, 0), (1, 1), (0, 2), (2, 2)): s[y + dy][x + dx] = "k"
    for dx, dy in ((1, 0), (0, 1), (2, 1), (1, 2)): s[y + dy][x + dx] = "w"
    return ["".join(l) for l in s]
P = peixe("peixe-passivo", (20, 16), lambda g: [g, cauda(g, 3, 1), cauda(g, 3, 2), cauda(g, 3, 1)],
          lambda g: [branco(g), olho_x(g, 10, 4), olho_x(g, 10, 4)[::-1]], 6)
G = peixe("peixe-agressivo", (20, 16), lambda g: [g, cauda(g, 4, 1), boca_aberta(cauda(g, 4, 2), 8, 9), boca_aberta(cauda(g, 4, 1), 8, 9)],
          lambda g: [branco(g), olho_x(g, 12, 4), olho_x(g, 12, 4)[::-1]], 8)
json.dump(info, open(f"{R}/animacoes.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# ---- prévia com a faca no lugar
pf, gf = ler(f"{R}/sprites/faca.txt"); faca = cores(pf, gf)
png(f"{SAIDA}/faca.png", faca)
linhas, larg = [], 4 * 44
for nome, (_, _, qs) in ANIM.items():
    faixa = [[None] * larg for _ in range(26)]
    for i, (s, f) in enumerate(qs):
        if f:
            for j, l in enumerate(faca):
                for k, c in enumerate(l):
                    if c: faixa[12 - f[1] - 3 + j][i * 44 + 16 + f[0] - 6 + k] = c
        for y, l in enumerate(cores(pal, s)):
            for x, c in enumerate(l):
                if c: faixa[y][i * 44 + x] = c
    linhas += faixa
for qs in (P, G):
    faixa = [[None] * larg for _ in range(18)]
    for i, q in enumerate(qs):
        for y, l in enumerate(q):
            for x, c in enumerate(l):
                if c: faixa[y][i * 24 + x] = c
    linhas += faixa
if len(sys.argv) > 1: png(sys.argv[1], linhas, 5, (40, 115, 181, 255))
