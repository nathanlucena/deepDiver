"""Apoio da amostra do HUD (DIVE-58): leitor de PNG, fonte, cores, medidas e desenho em camadas.

Só lê pixel-art/. Nada aqui grava fora de design/.
"""
import os, sys, struct, zlib
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
ARTE = os.path.join(RAIZ, "pixel-art")
AMOSTRAS = os.path.join(RAIZ, "design", "amostras")
sys.path.insert(0, os.path.join(ARTE, "ferramentas"))
from pixels import ler, cores, png, hx

# ---- cores, todas da paleta do guia de estilo
COR = {"k": "#1b1a33", "fundo": "#34345c", "branco": "#e8f4f2", "apagado": "#8fa3b8", "creme": "#f9e6a6",
       "ouro": "#ffb84d", "laranja": "#ee7a32", "ferrugem": "#b8432f", "luz": "#fff0a0", "ouroSombra": "#d98a3a",
       "azul": "#205599", "azulLuz": "#3f9fd0", "azulSombra": "#102654"}

# ---- medidas em px de arte (1 px = 2 dp). x, y, largura, altura; a origem é o canto de cima da área segura
MED = {
    "largura": 180, "altura": 40, "alerta": 0.25, "minimo": 2, "nivel2": 5, "nivel3": 10,
    "A": {"vida": [2, 2], "peixes": [2, 21], "perolasDireita": 178, "perolasY": 21, "pausa": [158, 2, 20, 18],
          "combo": [60, 2, 61, 37], "barra": [64, 28, 53, 8]},
    "B": {"vida": [2, 1], "peixes": [55, 1], "perolasDireita": 155, "perolasY": 1, "pausa": [158, 1, 20, 18],
          "combo": [68, 20, 44, 19], "barraEsq": [4, 25, 65, 10], "barraDir": [111, 25, 65, 10]},
    "toque": [152, 0, 28, 26]}

# ---- algarismos de 10 px, traço de 2 px. 0, 2, 4, 5 e 7 foram lidos das amostras da Sprint 5 (Jersey 10);
# 1, 3, 6, 8, 9 e x foram desenhados aqui no mesmo traço, porque a fonte não está no computador.
DIG = {
"0": ".####. ###### ##..## ##..## ##..## ##..## ##..## ##..## ###### .####.",
"1": "..## .### #### #### ..## ..## ..## ..## ..## ..##",
"2": ".#####. ####### ##...## ....### ...###. ..###.. .###... ###.... ####### #######",
"3": ".####. ###### ##..## ....## ..###. ..###. ....## ##..## ###### .####.",
"4": "....## ...### ..#### .##.## ##..## ##..## ###### ###### ....## ....##",
"5": "###### ###### ##.... ##.... #####. .##### ....## ##..## ###### .####.",
"6": ".####. ###### ##.... ##.... #####. ###### ##..## ##..## ###### .####.",
"7": "###### ###### ....## ....## ...### ..###. ..###. ..##.. ..##.. ..##..",
"8": ".####. ###### ##..## ##..## .####. ###### ##..## ##..## ###### .####.",
"9": ".####. ###### ##..## ##..## ###### .##### ....## ....## ###### .####.",
"x": "...... ...... ...... ##..## ###### .####. ..##.. .####. ###### ##..##"}
DIG = {c: [[p == "#" for p in l] for l in t.split()] for c, t in DIG.items()}
def dobro(g): return [[p for p in l for _ in (0, 1)] for l in g for _ in (0, 1)]
def meio(g):
    """10 px para 15 px sem sair da grade: cada par de linhas ou colunas vira 2 + 1, e o traço de 2 vira 3."""
    alarga = lambda l: [p for i, p in enumerate(l) for _ in range(2 - i % 2)]
    return [alarga(l) for i, l in enumerate(g) for _ in range(2 - i % 2)]
FONTE = {10: DIG, 15: {c: meio(g) for c, g in DIG.items()}, 20: {c: dobro(g) for c, g in DIG.items()}}

ICONE = {n: cores(*ler(f"{ARTE}/icones/{n}.txt")) for n in ("coracao-cheio", "coracao-vazio", "peixe", "perola", "pausa")}

def tela(w, h, cor=None): return [[cor] * w for _ in range(h)]
def ret(T, x, y, w, h, c):
    c = hx(COR.get(c, c)) if c else None
    for j in range(max(0, y), min(len(T), y + h)):
        for i in range(max(0, x), min(len(T[0]), x + w)): T[j][i] = c
def por(T, img, x, y):
    for j, l in enumerate(img):
        for i, c in enumerate(l):
            if c and 0 <= y + j < len(T) and 0 <= x + i < len(T[0]): T[y + j][x + i] = c
def largura(txt, tam): return sum(len(FONTE[tam][c][0]) for c in txt) + (len(txt) - 1) * (tam // 10)
def numero(T, x, y, txt, tam, cor):
    cor = hx(COR[cor])
    for c in txt:
        g = FONTE[tam][c]
        por(T, [[cor if p else None for p in l] for l in g], x, y); x += len(g[0]) + tam // 10
    return x

def placa(T, x, y, w, h, miolo="k", luz=None, sombra=None, borda="k"):
    """Retângulo com os quatro cantos cortados em 1 px. É o desenho das peças de 9-slice."""
    ret(T, x + 1, y, w - 2, h, borda); ret(T, x, y + 1, w, h - 2, borda)
    ret(T, x + 1, y + 1, w - 2, h - 2, miolo)
    if luz: ret(T, x + 1, y + 1, w - 2, 1, luz)
    if sombra: ret(T, x + 1, y + h - 2, w - 2, 1, sombra)

def aro(T, x, y, w, h, cor):
    """Aro de 1 px por fora da placa."""
    ret(T, x + 1, y - 1, w - 2, 1, cor); ret(T, x + 1, y + h, w - 2, 1, cor)
    ret(T, x - 1, y + 1, 1, h - 2, cor); ret(T, x + w, y + 1, 1, h - 2, cor)
    for i, j in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)): ret(T, i, j, 1, 1, cor)

def estilo(combo, fase):
    if fase == "acerto": return dict(miolo="creme", luz="branco", sombra="ouro", num="k", cheia="laranja")
    if fase == "fim": return dict(miolo="k", luz=None, sombra=None, num="apagado", cheia="laranja")
    if combo >= MED["nivel3"]: return dict(miolo="ouro", luz="luz", sombra="ouroSombra", num="k", cheia="creme")
    if combo >= MED["nivel2"]: return dict(miolo="laranja", luz="ouro", sombra="ferrugem", num="k", cheia="creme")
    return dict(miolo="k", luz=None, sombra=None, num="ouro", cheia="laranja")

def barra(T, x, y, w, h, resto, cheia, lado):
    """Trilho com 4 casas de 0,5 s. lado: de que ponta a barra fica presa ('e' ou 'd')."""
    ret(T, x, y, w, h, "k"); seg = (w - 2 - 3) // 4
    for s in range(4): ret(T, x + 1 + s * (seg + 1), y + 1, seg, h - 2, "fundo")
    cheios = -int(-resto * seg * 4 // 1)                     # px acesos, arredondados para cima
    for s in range(4):
        n = max(0, min(seg, cheios - s * seg))
        if n: ret(T, x + 1 + s * (seg + 1) if lado == "e" else x + w - 1 - s * (seg + 1) - n, y + 1, n, h - 2, cheia)

def hud(op, vidas=3, peixes=20, perolas=0, combo=0, resto=1.0, fase="normal", pausa="normal"):
    """Camada do HUD em px de arte. A linha 0 é o começo da área segura."""
    m = MED[op]; T = tela(MED["largura"], MED["altura"] + 4)
    x, y = m["vida"]; placa(T, x, y, 50, 18)
    for i in range(3): por(T, ICONE["coracao-cheio" if i < vidas else "coracao-vazio"], x + 1 + 16 * i, y + 1)
    x, y = m["peixes"]; placa(T, x, y, 37, 18); por(T, ICONE["peixe"], x + 2, y + 1); numero(T, x + 20, y + 4, str(peixes), 10, "branco")
    t = str(perolas); w = largura(t, 10) + 22; x, y = m["perolasDireita"] - w, m["perolasY"]
    placa(T, x, y, w, 18); por(T, ICONE["perola"], x + 1, y + 1); numero(T, x + 19, y + 4, t, 10, "branco")
    x, y, w, h = m["pausa"]
    if pausa == "normal": placa(T, x, y, w, h, "azul", "azulLuz", "azulSombra")
    else: placa(T, x, y, w, h, "azulSombra", "k")
    por(T, ICONE["pausa"], x + 2, y + 1 + (pausa != "normal"))
    if combo >= MED["minimo"]: desenhar_combo(T, op, combo, resto, fase)
    return T

def desenhar_combo(T, op, combo, resto, fase):
    m, e, t = MED[op], estilo(combo, fase), str(combo)
    if fase == "fim": resto = 0
    x, y, w, h = m["combo"]; c = 1 if fase == "acerto" else 0
    if op == "B":
        barra(T, *m["barraEsq"], resto, e["cheia"], "d"); barra(T, *m["barraDir"], resto, e["cheia"], "e")
    X, Y, W, H = x - 2 * c, y - c, w + 4 * c, h + 2 * c           # no acerto a placa cresce 2 px para cada lado e 1 em cima e embaixo
    placa(T, X, Y, W, H, e["miolo"], e["luz"], e["sombra"])
    if combo >= MED["nivel3"] and fase == "normal":          # segundo aro, por dentro: o nível 3 muda também a forma
        if op == "A": placa(T, X, Y, W, H, "creme"); placa(T, X + 2, Y + 2, W - 4, H - 4, e["miolo"], e["luz"], e["sombra"])
        else:                                                # na B não sobra altura para o aro: duas faixas nas pontas
            for i, cor in ((1, "creme"), (2, "creme"), (3, "k")): ret(T, X + i, Y + 1, 1, H - 2, cor); ret(T, X + W - 1 - i, Y + 1, 1, H - 2, cor)
    if fase == "normal" and resto <= MED["alerta"]: aro(T, X, Y, W, H, "branco")
    if op == "A":
        lx = largura("x", 10) + 3; n = largura(t, 20); i = x + (w - lx - n) // 2
        numero(T, i, y + 14, "x", 10, e["num"]); numero(T, i + lx, y + 4, t, 20, e["num"])
        barra(T, *m["barra"], resto, e["cheia"], "e")
    else:
        lx = largura("x", 10) + 2; n = largura(t, 15); i = x + (w - lx - n) // 2
        numero(T, i, y + 7, "x", 10, e["num"]); numero(T, i + lx, y + 2, t, 15, e["num"])

# ---- PNG de qualquer origem (as telas da Unity usam filtros que o leitor de pixel-art/ não lê)
def abrir(caminho):
    d = open(caminho, "rb").read(); p, z = 8, b""
    while p < len(d):
        n, t = struct.unpack(">I", d[p:p + 4])[0], d[p + 4:p + 8]; c = d[p + 8:p + 8 + n]; p += 12 + n
        if t == b"IHDR": w, h, _, tipo = struct.unpack(">IIBB", c[:10])
        if t == b"IDAT": z += c
    r = zlib.decompress(z); b = {2: 3, 6: 4}[tipo]; s = w * b; ant = bytearray(s); out = []
    for y in range(h):
        f = r[y * (s + 1)]; l = bytearray(r[y * (s + 1) + 1:(y + 1) * (s + 1)])
        for i in range(s if f else 0):
            e, u, q = l[i - b] if i >= b else 0, ant[i], ant[i - b] if i >= b else 0
            if f == 1: v = e
            elif f == 2: v = u
            elif f == 3: v = (e + u) // 2
            else:
                k = e + u - q; pa, pb, pc = abs(k - e), abs(k - u), abs(k - q)
                v = e if pa <= pb and pa <= pc else u if pb <= pc else q
            l[i] = (l[i] + v) & 255
        out.append([tuple(l[i:i + 3]) + (255,) for i in range(0, s, b)]); ant = l
    return out
def amplia(img, e): return [l for l in ([c for c in l for _ in range(e)] for l in img) for _ in range(e)]

# ---- letra 3x5 das pranchas (a mesma de pixel-art/protagonista/gerar.py), com acentos
LETRA = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ",
    "25755 65656 34443 65556 74647 74644 34553 55755 72227 11152 55655 44447 57755 65555 25552 65644 25563 65655 34216 72222 55557 55552 55775 55255 55222 71247 "
    "25552 26227 61247 61216 55711 74616 34652 71222 25252 25316 00000".split()))
LETRA.update({",": "00024", ".": "00002", ":": "02020", "-": "00700", "+": "02720", "Ç": "34432"})
ACENTO = {"Á": "A12", "É": "E12", "Ó": "O12", "Ú": "U12", "Í": "I12", "Ã": "A36", "Õ": "O36", "Ê": "E25", "Â": "A25"}
def texto(T, x, y, t, cor, e=1):
    cor = hx(cor)
    def lin(d, yy):
        for i in range(3):
            if d >> (2 - i) & 1:
                for a in range(e): T[yy + a][x + i * e:x + i * e + e] = [cor] * e
    for c in t:
        a = ACENTO.get(c, c)
        for j, d in enumerate(LETRA[a[0]]): lin(int(d), y + j * e)
        if len(a) > 1: lin(int(a[2]), y - 2 * e)
        x += 4 * e
    return x

def contraste(a, b):
    def lum(h):
        v = [c / 255 for c in (hx(COR.get(h, h)) if isinstance(h, str) else h)[:3]]
        v = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    a, b = sorted((lum(a), lum(b)), reverse=True); return (a + .05) / (b + .05)
