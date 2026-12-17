"""Desenha as peças do menu (DIVE-39), em 1x da arte, e as medidas em pecas/menu.json. Só lê design/hud e pixel-art."""
import json, os, sys
sys.dont_write_bytecode = True
MENU = os.path.dirname(os.path.abspath(__file__)); PECAS = os.path.join(MENU, "pecas")
sys.path.insert(0, os.path.join(os.path.dirname(MENU), "hud"))
from base import ARTE, AMOSTRAS, COR, hx, png, ler, cores, tela, ret, por, placa, aro, amplia, texto, contraste, LETRA
LETRA["%"] = "51245"
COR.update({"painel": "#173875", "painelLuz": "#2873b5", "fundoTrilho": "#102654", "ciano": "#a5ecec", "puro": "#ffffff", "bolha": "#3fa9c9",
            "vermelhoLuz": "#ff7a5c"})
g = lambda t: [[c == "#" for c in l] for l in t.split()]

# ---- letras grandes: Jersey 10 lida das amostras da Sprint 5, numa grade de 10 linhas (a 11 e a 12 descem da linha)
VAZIA = "....... ....... "
GRANDE = {c: g(t) for c, t in {
 "D": "######. ####### ##..### ##...## ##...## ##...## ##...## ##..### ####### ######.",
 "e": VAZIA + ".#####. ####### ##...## ####### ####### ##..... ####### .#####.",
 "p": VAZIA + "######. ####### ##...## ##...## ##...## ##...## ####### ######. ##..... ##.....",
 "i": "## ## .. ## ## ## ## ## ## ##",
 "v": VAZIA + "##...## ##...## ##...## ##...## ###.### .#####. ..###.. ..###..",
 "r": "...... ...... ##.##. ###### ###.#. ##.... ##.... ##.... ##.... ##....",
 "J": "....## ....## ....## ....## ....## ....## ....## ##.### ###### .####.",
 "o": VAZIA + ".#####. ####### ##...## ##...## ##...## ##...## ####### .#####.",
 "g": VAZIA + ".###### ####### ##...## ##...## ##...## ####### ####### .###.## .....## ####### .#####.",
 "a": VAZIA + ".#####. ####### .....## .###### ####### ##...## ####### .###.##"}.items()}
# ---- letras pequenas, 7 px de altura e traço de 1 px, desenhadas na grade (a Jersey 10 nesse tamanho cai entre os pixels)
PEQUENA = {c: g(t) for c, t in {
 "A": ".##. #..# #..# #### #..# #..# #..#", "E": "#### #... #... ###. #... #... ####", "m": "..... ..... ####. #.#.# #.#.# #.#.# #.#.#",
 "b": "#... #... ###. #..# #..# #..# ###.", "i": "# . # # # # #", "e": ".... .... .##. #..# #### #... .###", "n": ".... .... ###. #..# #..# #..# #..#",
 "t": ".#. .#. ### .#. .#. .#. .##", "f": ".## .#. ### .#. .#. .#. .#.", "o": ".... .... .##. #..# #..# #..# .##.", "s": ".... .... .### #... .##. ...# ###.",
 "0": ".##. #..# #..# #..# #..# #..# .##.", "1": "..#. .##. ..#. ..#. ..#. ..#. .###", "2": ".##. #..# ...# ..#. .#.. #... ####", "3": ".##. #..# ...# .##. ...# #..# .##.",
 "4": "..## .#.# #..# #..# #### ...# ...#", "5": "#### #... ###. ...# ...# #..# .##.", "6": ".##. #... #... ###. #..# #..# .##.", "7": "#### ...# ...# ..#. ..#. .#.. .#..",
 "8": ".##. #..# #..# .##. #..# #..# .##.", "9": ".##. #..# #..# .### ...# ...# .##.", "%": "##..# ##.#. ...#. ..#.. .#... .#.## #..##"}.items()}
def largura(F, t): return sum(len(F[c][0]) for c in t) + len(t) - 1
def escrever(F, t, cor, e=1):
    """Palavra numa imagem própria. e: px de arte por quadradinho da letra."""
    T = tela(largura(F, t) * e, max(len(F[c]) for c in t) * e); x = 0
    for c in t:
        for j, l in enumerate(F[c]):
            for i, p in enumerate(l):
                if p: ret(T, (x + i) * e, j * e, e, e, cor)
        x += len(F[c][0]) + 1
    return T

# ---- título
def volume(cheio, tons, e):
    """Luz em cima e sombra embaixo de cada traço. cheio: conjunto de px da letra."""
    luz, base, sombra = tons
    return {(x, y): luz if (x, y - 1) not in cheio else sombra if any((x, y + d) not in cheio for d in range(1, e)) else base for x, y in cheio}
def pixels(t, x0, y0, e):
    s = set(); x = x0
    for c in t:
        for j, l in enumerate(GRANDE[c]):
            for i, p in enumerate(l):
                if p: s |= {(x + i * e + a, y0 + j * e + b) for a in range(e) for b in range(e)}
        x += (len(l) + 1) * e
    return s
CLARO, QUENTE = ("puro", "branco", "apagado"), ("ouro", "laranja", "ferrugem")
def contornado(pintados, w, h, grosso=2, queda=2):
    """Contorno de 2 px em volta e mais 2 px de queda, numa massa só."""
    T = tela(w, h)
    for x, y in pintados:
        for a in range(-grosso, grosso + 1):
            for b in range(-grosso, grosso + queda + 1):
                if abs(a) + abs(min(b, 0)) < grosso * 2 and abs(a) + max(0, b - queda) < grosso * 2: ret(T, x + a, y + b, 1, 1, "k")
    fora, fila = set(), [(0, 0)]                                  # o miolo das letras fecha em escuro, sem retalhos de céu
    while fila:
        x, y = fila.pop()
        if (x, y) in fora or not (-1 <= x <= w and -1 <= y <= h) or (0 <= x < w and 0 <= y < h and T[y][x]): continue
        fora.add((x, y)); fila += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    for y in range(h):
        for x in range(w):
            if not T[y][x] and (x, y) not in fora: ret(T, x, y, 1, 1, "k")
    for (x, y), c in pintados.items(): ret(T, x, y, 1, 1, c)
    return T
BOLHAS = {6: (".cccc.", "cwccic", "cwcccc", "cccccc", "cicccs", ".csss."), 4: (".cc.", "cwcc", "cccs", ".cs."),
          9: ("..ccccc..", ".cwwcccc.", "cwwcccccc", "cwccccccc", "ccccccccc", "ccccccccs", "cccccciss", ".cccciss.", "..cssss..")}
def bolha(P, x, y, d):
    for j, l in enumerate(BOLHAS[d]):
        for i, c in enumerate(l):
            if c != ".": P[x + i, y + j] = {"c": "ciano", "w": "puro", "i": "branco", "s": "bolha"}[c]
def logo_a():
    """Duas linhas, 3 px por quadradinho. O pingo do i virou bolha, e outras sobem do r."""
    e, desvio, m = 3, 4, 3; P = {}
    P.update(volume(pixels("Deep", m, m, e), CLARO, e))
    s = pixels("Diver", m + desvio * e, m + 11 * e, e); bx, by = m + (desvio + 8) * e, m + 11 * e
    s = {(x, y) for x, y in s if not (bx <= x < bx + 2 * e and by <= y < by + 2 * e)}
    P.update(volume(s, QUENTE, e))
    bolha(P, bx, by - 1, 6); bolha(P, m + 33 * e + 1, m + 8 * e, 9); bolha(P, m + 35 * e + 3, m + 4 * e, 6); bolha(P, m + 33 * e + 4, m + 2 * e - 1, 4)
    return contornado(P, max(x for x, _ in P) + 1 + m - 1, m + 21 * e + 4)
def logo_b():
    """Uma linha, como na amostra antiga: 2 px por quadradinho."""
    e, m = 2, 2; P = volume(pixels("Deep", m, m, e), CLARO, e); P.update(volume(pixels("Diver", m + 32 * e, m, e), QUENTE, e))
    return contornado(P, m * 2 + 65 * e, m + 12 * e + 4)

# ---- peças
P9 = {}                                                          # nome: borda do 9-slice
PECA = {}
def guardar(nome, T, borda=None): PECA[nome] = T; borda and P9.__setitem__(nome, borda); png(f"{PECAS}/{nome}.png", T)
def feita(w, h, f): T = tela(w, h); f(T); return T
def desenhar():
    guardar("logo-a", logo_a()); guardar("logo-b", logo_b()); guardar("titulo-texto", escrever(GRANDE, "DeepDiver", "k", 2))
    guardar("botao-normal", feita(12, 12, lambda T: placa(T, 0, 0, 12, 12, "laranja", "ouro", "ferrugem")), 3)
    guardar("botao-pressionado", feita(12, 12, lambda T: (placa(T, 0, 0, 12, 12, "ferrugem", "k"), ret(T, 2, 3, 8, 8, "laranja"), ret(T, 1, 3, 10, 8, "laranja"))), 4)
    guardar("jogar", escrever(GRANDE, "Jogar", "k"))
    guardar("painel", feita(8, 8, lambda T: placa(T, 0, 0, 8, 8, "painel", "painelLuz", "fundoTrilho")), 2)
    guardar("divisa", feita(1, 1, lambda T: ret(T, 0, 0, 1, 1, "painelLuz")))
    guardar("trilho", feita(5, 8, lambda T: placa(T, 0, 0, 5, 8, "fundoTrilho")), 2)
    guardar("cheia", feita(3, 6, lambda T: (ret(T, 0, 0, 3, 6, "laranja"), ret(T, 0, 0, 3, 1, "ouro"), ret(T, 0, 5, 3, 1, "ferrugem"))), 1)
    def punho(T, w, h, miolo, luz, sombra): placa(T, 0, 0, w, h, miolo, luz, sombra); ret(T, w // 2 - 1, 4, 2, h - 8, sombra)
    guardar("punho-normal", feita(8, 14, lambda T: punho(T, 8, 14, "branco", "puro", "apagado")))
    guardar("punho-arrastado", feita(10, 18, lambda T: punho(T, 10, 18, "creme", "puro", "laranja")))
    guardar("efeitos", escrever(PEQUENA, "Efeitos", "branco")); guardar("ambiente", escrever(PEQUENA, "Ambiente", "branco"))
    T = tela(55, 7)
    for i, c in enumerate("0123456789%"): por(T, escrever(PEQUENA, c, "puro"), i * 5, 0)
    guardar("numeros-7px", T)
    for n in ("efeitos", "ambiente"):
        I = cores(*ler(f"{ARTE}/icones/som-{n}.txt")); guardar(f"som-{n}", I)
        # no 0% o ícone fica cinza, perde a onda amarela e ganha um X: não depende só da cor
        cinza = {"#1b1a33": "k", "#e8f4f2": "apagado", "#8fa3b8": "#6f7aa3", "#f5c945": None, "#4fb4e0": "#6f7aa3", "#2873b5": "#4b4f7d"}
        X = [[c and (lambda v: v and hx(COR.get(v, v)))(cinza["#%02x%02x%02x" % c[:3]]) for c in l] for l in I]
        if n == "efeitos": X = [l[:8] + [None] * 8 for l in X]
        xis = {(9 + i + a, 5 + i) for i in range(5) for a in (0, 1)} | {(13 - i + a, 5 + i) for i in range(5) for a in (0, 1)}
        for x, y in xis:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): ret(X, x + a, y + b, 1, 1, "k")
        for x, y in xis: ret(X, x, y, 1, 1, "vermelhoLuz")
        guardar(f"som-{n}-mudo", X)

# ---- medidas em px de arte (1 px = 2 dp). x e y contam do canto de cima do bloco, que tem 180 px de largura
def medidas():
    tam = lambda n: [len(PECA[n][0]), len(PECA[n])]
    centro = lambda n, y: [(180 - tam(n)[0]) // 2, y, *tam(n)]
    def bloco(op):
        if op == "A":
            lg = centro("logo-a", 0); jy = lg[3] + 8; py = jy + 32 + 12; px, pw, ph = 8, 164, 38
            vols = {}
            for n, x in (("efeitos", px + 6), ("ambiente", px + 6 + 81)):
                vols[n] = {"trilho": [x + 19, py + 21, 52, 8], "icone": [x, py + 17, 16, 16], "rotulo": [x, py + 6, *tam(n)],
                           "numero_direita": [x + 71, py + 6], "toque": [x + 15, py + 11, 60, 27]}
            extra = {"divisa": [px + 82, py + 6, 1, 26]}
        else:
            lg = centro("logo-b", 0); jy = lg[3] + 14; py = jy + 32 + 12; px, pw, ph = 16, 148, 72; vols = {}; extra = {}
            for n, y in (("efeitos", py + 9), ("ambiente", py + 41)):
                vols[n] = {"trilho": [50, y + 12, 102, 8], "icone": [28, y + 3, 16, 16], "rotulo": [50, y, *tam(n)], "numero_direita": [152, y], "toque": [46, y - 3, 110, 27]}
        j = tam("jogar"); bx, by, bw, bh = 28, jy, 124, 32
        return {"titulo": {"peca": f"logo-{op.lower()}", "xywh": lg}, "jogar": {"botao": [bx, by, bw, bh], "texto": [bx + (bw - j[0]) // 2, by + 10, *j], "toque": [bx, by, bw, bh]},
                "painel": [px, py, pw, ph], **extra, "volumes": vols, "altura": py + ph}
    return {"unidade": "px de arte; 1 px = 2 dp = 2 unidades do Canvas de 360x640, Match 0", "largura": 180,
            "base_do_bloco_abaixo_do_centro_da_tela": 32, "nove_fatias": P9,
            "numeros": {"peca": "numeros-7px", "celula": [5, 7], "ordem": "0123456789%", "cor": COR["ciano"], "cor_arrastando": COR["creme"]},
            "volume": {"passo": 5, "cheia_dentro_do_trilho": 1, "punho_normal": tam("punho-normal"), "punho_arrastado": tam("punho-arrastado"),
                       "curso": "centro do punho de trilho.x + 4 até trilho.x + largura - 4"},
            "jogar_pressionado_desce": 1, "sumir": {"segundos": 0.25, "sobe": 12, "curva": "t*t", "opacidade": "1 - t"},
            "padrao": {"efeitos": 80, "ambiente": 35}, "opcoes": {"A": bloco("A"), "B": bloco("B")}}
def gravar():
    desenhar(); m = medidas()
    with open(f"{PECAS}/menu.json", "w", encoding="utf-8", newline="\n") as f: json.dump(m, f, indent=1, ensure_ascii=False)
    return m
if __name__ == "__main__":
    m = gravar(); print(len(PECA), "peças;", {o: (m["opcoes"][o]["altura"], m["opcoes"][o]["titulo"]["xywh"]) for o in "AB"})
