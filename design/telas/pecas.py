"""Peças das telas de vitória (DIVE-37), derrota (DIVE-38) e pausa (DIVE-40), em 1x da arte, e as medidas em pecas/telas.json.

Só lê design/hud, design/menu e pixel-art. Painel e botão laranja são os do menu, que já estão no jogo; aqui saem
o botão azul, as palavras, o sinal de mais e o botão de pausa. Uso: python -X utf8 -B pecas.py
"""
import json, os, sys
sys.dont_write_bytecode = True
TELAS = os.path.dirname(os.path.abspath(__file__)); PECAS = os.path.join(TELAS, "pecas"); DESIGN = os.path.dirname(TELAS)
sys.path.insert(0, os.path.join(DESIGN, "hud"))
from base import ARTE, AMOSTRAS, COR, hx, png, ler, cores, tela, ret, por, placa, amplia, texto, contraste, LETRA, ICONE, DIG, meio
COR.update({"painel": "#173875", "painelLuz": "#2873b5", "fundoTrilho": "#102654", "ciano": "#a5ecec", "puro": "#ffffff", "veu": "#102654"})
g = lambda t: [[c == "#" for c in l] for l in t.split()]

# ---- letra dos botões: Jersey 10 lida das amostras antigas (DIVE-37 e DIVE-40), 10 linhas e traço de 2 px.
# As linhas 11 a 14 são a parte que desce (g, ç, p).
BOTAO = {c: g(t) for c, t in {
 "C": ".#####. ####### ###..## ##..... ##..... ##..... ##..... ###..## ####### .#####.",
 "J": "....## ....## ....## ....## ....## ....## ....## ##.### ###### .####.",
 "M": "##.....## ###...### ####.#### ######### ##.###.## ##..#..## ##.....## ##.....## ##.....## ##.....##",
 "R": "######. ####### ##...## ##...## ##...## ######. ####### ##...## ##...## ##...##",
 "a": "....... ....... .#####. ####### .....## .###### ####### ##...## ####### .###.##",
 "c": "....... ....... .#####. ####### ##...## ##..... ##..... ##...## ####### .#####.",
 "ç": "....... ....... .#####. ####### ##...## ##..... ##..... ##...## ####### .#####. ...##.. ....##. ...##.. .......",
 "d": ".....## .....## .###### ####### ##...## ##...## ##...## ##...## ####### .###.##",
 "e": "....... ....... .#####. ####### ##...## ####### ####### ##..... ####### .#####.",
 "g": "....... ....... .###### ####### ##...## ##...## ##...## ####### .###.## .....## ####### .#####.",
 "i": "## ## .. ## ## ## ## ## ## ##",
 "m": ".......... .......... ##.##..##. ########## ##..##..## ##..##..## ##..##..## ##..##..## ##..##..## ##..##..##",
 "n": "....... ....... ##.###. ####### ##...## ##...## ##...## ##...## ##...## ##...##",
 "o": "....... ....... .#####. ####### ##...## ##...## ##...## ##...## ####### .#####.",
 "r": "...... ...... ##.##. ###### ###.#. ##.... ##.... ##.... ##.... ##....",
 "t": "..#.. .##.. .##.. ##### ##### .##.. .##.. .##.. .#### ..###",
 "u": "....... ....... ##...## ##...## ##...## ##...## ##...## ##...## ####### .###.##",
 "v": "....... ....... ##...## ##...## ##...## ##...## ###.### .#####. ..###.. ...#...",
}.items()}
# ---- letra dos títulos: o mesmo desenho com traço de 3 px (cada par de linhas e colunas vira 2 + 1, como os números de 15 px do HUD).
# Uma linha vazia em cima, para o acento. As que faltavam foram desenhadas aqui no mesmo traço.
NOVAS = {
 "P": "######. ####### ##...## ##...## ####### ######. ##..... ##..... ##..... ##.....",
 "Q": ".#####. ####### ##...## ##...## ##...## ##...## ##.#.## ##..### ####### .######",
 "T": "###### ###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ..##..",
 "O": ".#####. ####### ##...## ##...## ##...## ##...## ##...## ##...## ####### .#####.",
 "b": "##..... ##..... ######. ####### ##...## ##...## ##...## ##...## ####### ######.",
 "é": "....##. ...##.. .#####. ####### ##...## ####### ####### ##..... ####### .#####.",
 "p": "....... ....... ######. ####### ##...## ##...## ##...## ##...## ####### ######. ##..... ##.....",
 "s": "....... ....... .###### ####### ##..... ######. .###### .....## ####### ######.",
 "!": "## ## ## ## ## ## ## .. ## ##",
}
GROSSA = {**BOTAO, **{c: g(t) for c, t in NOVAS.items()}}
TITULO = {c: meio([[False] * len(l[0])] + l) for c, l in GROSSA.items()}
# ---- letra pequena: 7 px de altura, traço de 1 px (a do menu, completa). Linha 0 para o acento, 1 a 7 para o corpo,
# 8 e 9 para a parte que desce. A Jersey 10 de 18,67 dp cai entre os pixels da arte.
def pq(t, desce=""):
    l = t.split(); assert len(l) == 8, t; return g(" ".join(l + (desce.split() or ["." * len(l[0])] * 2)))
PEQ = {c: pq(*v) if isinstance(v, tuple) else pq(v) for c, v in {
 "A": ".... .##. #..# #..# #### #..# #..# #..#", "B": ".... ###. #..# #..# ###. #..# #..# ###.", "E": ".... #### #... #... ###. #... #... ####", "O": ".... .##. #..# #..# #..# #..# #..# .##.",
 "P": ".... ###. #..# #..# ###. #... #... #...", "T": "..... ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..", "V": "..... #...# #...# #...# #...# .#.#. .#.#. ..#..",
 "S": ".... .### #... #... .##. ...# ...# ###.", "R": ".... ###. #..# #..# ###. #.#. #..# #..#", "M": "..... #...# ##.## #.#.# #...# #...# #...# #...#",
 "N": ".... #..# ##.# #.## #..# #..# #..# #..#", "C": ".... .### #... #... #... #... #... .###", "Q": ".... .##. #..# #..# #..# #..# #.## .###",
 "a": ".... .... .... .##. ...# .### #..# .###", "b": ".... #... #... ###. #..# #..# #..# ###.", "c": ".... .... .... .### #... #... #... .###",
 "d": ".... ...# ...# .### #..# #..# #..# .###", "e": ".... .... .... .##. #..# #### #... .###", "f": "... .## #.. ### #.. #.. #.. #..",
 "g": (".... .... .... .### #..# #..# #..# .###", "...# ###."), "h": ".... #... #... ###. #..# #..# #..# #..#", "i": ". # . # # # # #",
 "j": (".. .# .. .# .# .# .# .#", ".# #."), "l": ". # # # # # # #", "m": "..... ..... ..... ####. #.#.# #.#.# #.#.# #.#.#",
 "n": ".... .... .... ###. #..# #..# #..# #..#", "o": ".... .... .... .##. #..# #..# #..# .##.", "p": (".... .... .... ###. #..# #..# #..# ###.", "#... #..."),
 "q": (".... .... .... .### #..# #..# #..# .###", "...# ...#"), "r": ".... .... .... #.## ##.. #... #... #...", "s": ".... .... .... .### #... .##. ...# ###.",
 "t": "... .#. .#. ### .#. .#. .#. .##", "u": ".... .... .... #..# #..# #..# #..# .###", "v": "..... ..... ..... #...# #...# .#.#. .#.#. ..#..",
 "x": ".... .... .... #..# #..# .##. #..# #..#", "z": ".... .... .... #### ...# .##. #... ####", "y": (".... .... .... #..# #..# #..# #..# .###", "...# .##."),
 "á": "..#. .#.. .... .##. ...# .### #..# .###", "ã": ".#.# #.#. .... .##. ...# .### #..# .###", "é": "..#. .#.. .... .##. #..# #### #... .###",
 "ê": ".##. #..# .... .##. #..# #### #... .###", "ó": "..#. .#.. .... .##. #..# #..# #..# .##.", "ô": ".##. #..# .... .##. #..# #..# #..# .##.",
 "ú": "..#. .#.. .... #..# #..# #..# #..# .###", "ç": (".... .... .... .### #... #... #... .###", "..#. .##."),
 "0": ".... .##. #..# #..# #..# #..# #..# .##.", "1": ".... ..#. .##. ..#. ..#. ..#. ..#. .###", "2": ".... .##. #..# ...# ..#. .#.. #... ####",
 "3": ".... .##. #..# ...# .##. ...# #..# .##.", "4": ".... ..## .#.# #..# #..# #### ...# ...#", "5": ".... #### #... ###. ...# ...# #..# .##.",
 "6": ".... .##. #... #... ###. #..# #..# .##.", "7": ".... #### ...# ...# ..#. ..#. .#.. .#..", "8": ".... .##. #..# #..# .##. #..# #..# .##.",
 "9": ".... .##. #..# #..# .### ...# ...# .##.",
 "!": ". # # # # # . #", ".": ". . . . . . . #", ",": (".. .. .. .. .. .. .. .#", "#. .."), ":": ". . . . # . . #", "?": ".... .##. #..# ...# ..#. .#.. .... .#..",
}.items()}
ESPACO = {"botao": 4, "titulo": 6, "pequena": 2}
FONTES = {"botao": (BOTAO, 1, 14), "titulo": (TITULO, 2, 20), "pequena": (PEQ, 1, 10)}      # letras, espaço entre elas, altura da peça
def escrever(fonte, t, cor):
    """Palavra numa imagem própria, sempre da altura da fonte: o topo da peça é sempre o mesmo ponto da letra."""
    F, gap, alt = FONTES[fonte]; larg = [len(F[c][0]) if c != " " else ESPACO[fonte] for c in t]
    T = tela(sum(larg) + gap * (len(t) - 1), alt); x = 0
    for c, w in zip(t, larg):
        for j, l in enumerate(F.get(c, [])):
            for i, p in enumerate(l):
                if p: ret(T, x + i, j, 1, 1, cor)
        x += w + gap
    return T

# ---- números: os algarismos de 10 px do HUD (já no jogo) e um sinal de mais no mesmo traço
MAIS = g("...... ...... ..##.. ..##.. ###### ###### ..##.. ..##.. ...... ......")
def numero(t, cor):
    gl = [MAIS if c == "+" else DIG[c] for c in t]; T = tela(sum(len(l[0]) for l in gl) + len(gl) - 1, 10); x = 0
    for l in gl:
        for j, r in enumerate(l):
            for i, p in enumerate(r):
                if p: ret(T, x + i, j, 1, 1, cor)
        x += len(l[0]) + 1
    return T

# ---- textos. Duas opções para a vitória e para a derrota; a A é a recomendada.
TEXTOS = {
    "vitoria": {"A": ("Parabéns!", "Você achou o baú do navio!"), "B": ("Tesouro!", "O baú do navio é seu.")},
    "derrota": {"A": ("Que pena!", "Os peixes venceram desta vez."), "B": ("Ops!", "Bora mergulhar de novo?")},
    "pausa": {"A": ("Pausa", None)},
}
BOTOES = {"vitoria": ("Jogar de novo", "Menu"), "derrota": ("Recomeçar", "Menu"), "pausa": ("Continuar", "Recomeçar", "Menu")}
AVISO = ("Sair agora perde", "pérolas da fase.", "pérola da fase.")       # a segunda linha começa pelo número
nome = lambda t: "".join({"é": "e", "ç": "c", "ê": "e", "ú": "u", "á": "a", "ó": "o", "ã": "a"}.get(c, c) for c in t.lower() if c.isalnum() or c in "éçêúáóã ").strip().replace(" ", "-")

P9, PECA = {}, {}
def guardar(n, T, borda=None): PECA[n] = T; borda and P9.__setitem__(n, borda); png(f"{PECAS}/{n}.png", T)
def feita(w, h, f): T = tela(w, h); f(T); return T
def desenhar():
    os.makedirs(PECAS, exist_ok=True)
    # do menu, só para a prévia e as pranchas: não são copiadas de novo para a Unity
    sys.path.insert(0, os.path.join(ARTE, "icones")); from tela import abrir
    for n in ("painel", "botao-normal", "botao-pressionado", "numeros-7px"): PECA[n] = abrir(f"{DESIGN}/menu/pecas/{n}.png")
    P9.update({"botao-normal": 3, "botao-pressionado": 4, "painel": 2})
    guardar("botao-azul-normal", feita(12, 12, lambda T: placa(T, 0, 0, 12, 12, "azul", "azulLuz", "azulSombra")), 3)
    guardar("botao-azul-pressionado", feita(12, 12, lambda T: (placa(T, 0, 0, 12, 12, "azulSombra", "k"), ret(T, 1, 3, 10, 8, "azul"))), 4)
    for tela_, ops in TEXTOS.items():
        for op, (titulo, frase) in ops.items():
            guardar(f"titulo-{nome(titulo)}", escrever("titulo", titulo, "creme"))
            if frase: guardar(f"frase-{tela_}-{op.lower()}", escrever("pequena", frase, "branco"))
    for b in {b for v in BOTOES.values() for b in v}:
        guardar(f"texto-{nome(b)}-escuro", escrever("botao", b, "k")); guardar(f"texto-{nome(b)}-claro", escrever("botao", b, "branco"))
    guardar("rotulo-perolas-da-fase", escrever("pequena", "Pérolas da fase", "ciano")); guardar("rotulo-total-guardado", escrever("pequena", "Total guardado", "ciano"))
    for i, t in enumerate(AVISO): guardar(f"aviso-{i + 1}", escrever("pequena", t, "ciano"))
    guardar("mais-10px", [[p and hx("#ffffff") for p in l] for l in numero("+", "puro")])
    guardar("perola", ICONE["perola"])
    # botão de pausa: o mesmo desenho reservado no HUD (20x18 px), com o ícone de pixel-art/icones/pausa.txt
    guardar("pausa-normal", feita(20, 18, lambda T: (placa(T, 0, 0, 20, 18, "azul", "azulLuz", "azulSombra"), por(T, ICONE["pausa"], 2, 1))))
    guardar("pausa-pressionado", feita(20, 18, lambda T: (placa(T, 0, 0, 20, 18, "azulSombra", "k"), ret(T, 1, 3, 18, 13, "azul"), por(T, ICONE["pausa"], 2, 2))))

# ---- medidas em px de arte (1 px = 2 dp). x e y contam do canto de cima, à esquerda, do painel
L, PAD, GAP = 148, 8, 6
def tam(n): return [len(PECA[n][0]), len(PECA[n])]
def centrado(n, y): w, h = tam(n); return [(L - w) // 2, y, w, h]
def botao(principal, texto_, y):
    h = 32 if principal else 28; t = f"texto-{nome(texto_)}-{'escuro' if principal else 'claro'}"; w, th = tam(t)
    return {"peca": "botao" if principal else "botao-azul", "xywh": [PAD, y, L - 2 * PAD, h], "texto": t,
            "texto_xy": [(L - w) // 2, y + (10 if principal else 8)], "toque": [PAD, y, L - 2 * PAD, h]}
def contas(y):
    """Duas linhas de pérolas: rótulo à esquerda, pérola e número presos à direita."""
    linha = lambda r, y, cor: {"rotulo": [PAD, y + 3, *tam(r)], "rotulo_peca": r, "perola_y": y, "perola_wh": [16, 16], "numero_direita": L - PAD, "numero_y": y + 3,
                               "numero_cor": COR[cor], "perola_ate_o_numero": 3}
    return {"fase": {**linha("rotulo-perolas-da-fase", y, "branco"), "sinal": "+ antes do número, só acima de 0"}, "divisa": [PAD, y + 20, L - 2 * PAD, 1],
            "total": linha("rotulo-total-guardado", y + 24, "creme")}
def medidas():
    m = {"unidade": "px de arte; 1 px = 2 dp = 2 unidades do Canvas de 360x640, Match 0", "largura_do_painel": L,
         "painel": "peça painel do menu (9 fatias, borda 2), centrado na tela inteira, na horizontal e na vertical",
         "veu": {"cor": COR["veu"], "opacidade": 0.72, "cobre": "a tela inteira, por cima da fase e do HUD"},
         "nove_fatias": P9, "do_menu": ["painel", "botao-normal", "botao-pressionado"],
         "numeros": {"pecas": "numeros-10px do HUD (já no jogo) e mais-10px", "espaco": 1, "limite_fase": 999, "limite_total": 99999},
         "pressionado_desce": 1,
         "entrar": {"segundos": 0.2, "veu_segundos": 0.15, "sobe": 6, "curva": "1 - (1 - t)^2", "opacidade": "t", "toque_so_depois": True},
         "sair": {"segundos": 0.15, "desce": 0, "opacidade": "1 - t", "so_em": "Continuar; Menu e Recomeçar usam a cortina de água"},
         "pausa_no_hud": {"peca_normal": "pausa-normal", "peca_pressionado": "pausa-pressionado", "xywh_na_area_segura": [158, 2, 20, 18], "toque": [152, 0, 28, 26]},
         "telas": {}}
    for t in ("vitoria", "derrota"):
        for op, (titulo, frase) in TEXTOS[t].items():
            c = contas(48); b1 = botao(True, BOTOES[t][0], 98); b2 = botao(False, BOTOES[t][1], 98 + 32 + GAP)
            m["telas"][f"{t}-{op}"] = {"titulo": {"peca": f"titulo-{nome(titulo)}", "xywh": centrado(f"titulo-{nome(titulo)}", 6)},
                                       "frase": {"peca": (f := f"frase-{t}-{op.lower()}"), "xywh": centrado(f, 30)},
                                       "contas": c, "botoes": [b1, b2], "altura": b2["xywh"][1] + 28 + PAD}
    for aviso in (True, False):
        y = 30; b1 = botao(True, "Continuar", y); y += 32 + GAP; extra = {}
        if aviso:
            extra = {"aviso": {"perola": [PAD, y + 2, 16, 16], "linha1": [PAD + 20, y, *tam("aviso-1")], "numero_x": PAD + 20, "numero_y": y + 11, "linha2_y": y + 10,
                               "numero": "numeros-7px do menu, em creme", "linha2_depois_do_numero": 3, "linha2_plural": "aviso-2", "linha2_singular": "aviso-3",
                               "so_com_perolas": True}}
            y += 20 + GAP
        b2 = botao(False, "Recomeçar", y); y += 28 + GAP; b3 = botao(False, "Menu", y)
        m["telas"]["pausa" + ("-com-aviso" if aviso else "-sem-perolas")] = {"titulo": {"peca": "titulo-pausa", "xywh": centrado("titulo-pausa", 6)}, **extra,
                                                                            "botoes": [b1, b2, b3], "altura": y + 28 + PAD}
    return m
def gravar():
    desenhar(); m = medidas()
    with open(f"{PECAS}/telas.json", "w", encoding="utf-8", newline="\n") as f: json.dump(m, f, indent=1, ensure_ascii=False)
    return m
if __name__ == "__main__":
    m = gravar(); print(len(PECA), "peças;", {t: v["altura"] for t, v in m["telas"].items()})
