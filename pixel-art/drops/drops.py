"""Desenha as seis folhas de itens e efeitos, a 32 px por unidade (DIVE-109). Uso: python -X utf8 -B drops.py

Grava aqui as folhas e o drops.json, e as grades de texto em quadros/. Não grava em Assets/: quem leva as peças para lá
é o ferramentas/cenario.py. A arte antiga, a 16, fica em antes/. No fim roda o conferir.py.
"""
import json, math, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "icones")]
from tela import gravar_grade, png, folha, ler, cores
FPS, FPS_ESTOURO = 6, 12

# Símbolos do guia de estilo. Os dois do fim são tons novos, cada um entre dois da paleta (ENTRE).
PALETA = {"k": "#1b1a33 contorno", "c": "#3fa9c9 vidro", "b": "#7cc4e0 bolha sombra", "i": "#a5ecec vidro luz", "B": "#c8f0f5 bolha",
          "W": "#ffffff brilho", "w": "#e8f4f2 borda clara", "R": "#7d1f4a vermelho sombra", "r": "#d9304a vermelho", "L": "#ff7a5c vermelho luz",
          "v": "#b9a9d6 pérola sombra", "V": "#f3e6f0 pérola", "9": "#ffe1dc concha",
          "q": "#ab284a vermelho entre sombra e base", "n": "#d6c8e3 pérola entre sombra e base"}
ENTRE = {"q": "Rr", "n": "vV"}


# ---- apoio
def vazia(n): return [["."] * n for _ in range(n)]
def linhas(g): return ["".join(l) for l in g]
def polar(n):
    """Os pontos da célula n x n, com a distância do centro e o quanto olham para a luz: 1 em cima à esquerda, -1 no lado oposto."""
    c = (n - 1) / 2
    for y in range(n):
        for x in range(n): r = math.hypot(x - c, y - c); yield x, y, r, -(x - c + y - c) / (r * 2 ** .5)
def carimba(g, desenho, x, y):
    for j, l in enumerate(desenho.split()):
        for i, s in enumerate(l):
            if s != ".": g[y + j][x + i] = s


# ---- pérola: corpo cheio com contorno escuro. A sombra fria não encosta no contorno: sobra um reflexo na beirada, como em
# nácar, e um tom quente na passagem.
PEROLA = """
.....kkkkkk.....
...kkVVVVVVkk...
..kVVVVVVVVVVk..
.kVVWWWVVVVVVnk.
.kVWWWWVVVVVVnk.
kVVWWWWVVVVV9nnk
kVVWWWVVVVVV9vnk
kVVVVVVVVVVV9vnk
kVVVVVVVVVV99vnk
kVVVVVVVVVV9vvnk
kVVVVVVVVV99vvnk
.kVVVVVVV99vvnk.
.k9VVVV999vvvnk.
..k999999vvvnk..
...kknnvvnnkk...
.....kkkkkk....."""

# ---- coração de drop: a família do HUD, com a borda clara de 2 px em volta do contorno
CORACAO = """
..kkkkk....kkkkk..
.kLLLLLk..krrrrrk.
kLLLLLLrkkrLLLrrrk
kLLwwwLrrrLLLrrrqk
kLwwwwLrrrLLrrrrqk
kLwwwLLrrrrrrrrqqk
kLLLLLrrrrrrrrrqqk
.kLLLrrrrrrrrrqqk.
.kLLrrrrrrrrrqqRk.
..krrrrrrrrrqqRk..
...krrrrrrrqqRk...
....krrrrrqqRk....
.....krrrqqRk.....
......krqqRk......
.......kRRk.......
........kk........"""
def com_borda(g, voltas=2):
    """Separa o coração do peixe vermelho e segura a silhueta na água escura, onde o contorno some."""
    for _ in range(voltas):
        w, h = len(g[0]) + 2, len(g) + 2; q = ["." * w] + ["." + l + "." for l in g] + ["." * w]
        perto = lambda x, y: any(0 <= x + a < w and 0 <= y + b < h and q[y + b][x + a] != "." for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        g = ["".join("w" if q[y][x] == "." and perto(x, y) else q[y][x] for x in range(w)) for y in range(h)]
    return g


# ---- bolhas do nado: anéis vazios. O furo é uma elipse: a borda é mais grossa na diagonal da luz e tem 1 px na outra.
def anel(g, d, x0, y0):
    c = (d - 1) / 2
    for x, y, r, luz in polar(d):
        u, v = r * luz, (x - y) / 2 ** .5
        if r <= d / 2 and (u / (.42 * d - 1)) ** 2 + (v / (d / 2 - .9)) ** 2 > 1: g[y0 + y][x0 + x] = "W" if luz > .7 else "B" if luz > -.25 else "b"
def bolhas():
    r = []
    for d in (8, 12, 16): g = vazia(16); anel(g, d, 8 - d // 2, 8 - d // 2); r.append(g)
    carimba(r[2], ".WWW WW.. W...", 4, 4); return [linhas(g) for g in r]


# ---- falta de ar: três bolhinhas cheias, encostadas embaixo à esquerda da célula, como as de antes
FALTA_DE_AR = ["""
...WWWW...
.WWWWWWWB.
.WWWWWWWB.
WWWWWWWWBB
WWWWWWWWBB
WWWWWWWBBb
WWWWWWBBBb
.BWWWBBBb.
.BBBBBBbb.
...bbbb...""", """
..WWWW..
.WWWWWB.
WWWWWWBB
WWWWWWBB
WWWWWBBb
BWWWBBBb
.BBBBbb.
..bbbb..""", """
.WW.
WWWB
WWBb
.Bb."""]
def bolhinha(desenho): g = vazia(12); carimba(g, desenho, 0, 12 - len(desenho.split())); return linhas(g)


# ---- bolha grande
def bolinha(g, d, x, y, cheia=True):
    """Uma das bolhinhas de ar de dentro: anel claro, corpo mais claro que o vidro e, na maior, a luz que a atravessa. Solta na
    água, depois do estouro, ela é um anel vazio, como as bolhas do nado."""
    for a, b, r, luz in polar(d):
        if r <= d / 2 and (cheia or r > d / 2 - 1.1): g[y + b][x + a] = ("W" if luz > .3 else "B") if r > d / 2 - 1.1 else "i" if d > 8 and r > 2.6 and luz < -.4 else "b"
    if d > 8: carimba(g, "WW W.", x + 3, y + 3)
def bolha(f):
    """40x40, sem contorno escuro: anel branco, vidro que clareia embaixo à direita, onde se junta a luz que atravessa, uma janela
    curta de brilho, a faísca e três bolhinhas de ar. O laço vai e volta: nada anda mais de 2 px entre dois quadros."""
    c = 19.5; g = vazia(40); vai = (0, 1, 2, 1)[f]
    for x, y, r, luz in polar(40):
        if r > 20: continue
        fora = math.hypot(x - c + 4, y - c + 4) + vai * .4         # círculo puxado para a luz: o que sobra dele é a meia-lua clara
        g[y][x] = ("W" if luz > (-.5 if r > 19 else -.15) else "B") if r > 18 else "B" if r > 16.9 else "i" if fora > 18.6 else "b" if fora > 15 else "c"
    carimba(g, "....WWWW ..WWWWW. .WWWWW.. WWWW.... WWW..... WWW..... .W......", 8, 7); carimba(g, ".WW WWW WW.", 6, 15)
    bolinha(g, 10, 20, 20 - (0, 2, 3, 1)[f]); bolinha(g, 6, 12, 25 - (1, 0, 1, 2)[f]); bolinha(g, 4, 18, 32 - (1, 2, 1, 0)[f])
    if vai == 1: carimba(g, "..W.. ..W.. WWWWW ..W.. ..W..", 27, 8)
    if vai == 2: carimba(g, "....W.... ....W.... ....W.... ...WWW... WWWWWWWWW ...WWW... ....W.... ....W.... ....W....", 25, 6)
    return linhas(g)


# ---- estouro, no centro da bolha grande: ela incha e clareia, o anel se parte, e as bolhinhas de dentro sobem livres
PEDACOS = ((-88, 17, 4.4), (-46, 15, 4.8), (-3, 17, 4.4), (43, 15, 4.8), (88, 17, 4.4), (134, 15, 4.8), (177, 17, 4.4), (-133, 15, 4.8))      # ângulo, meia abertura e grossura
GOTA_DE_PE, GOTA_DEITADA = ".WW. WWWW WWWW WWWW .WW. .WW. .WW.", ".WW... WWWW.. WWWWW. .WWWW. ..WWWW ....WW"               # a cabeça aponta para fora
PINGO = ".WW. WWWW WWWW .WW."
def tom(x, y): return "W" if x + y < 77 else "B"              # no estouro inteiro: branco do lado da luz, mais escuro no da sombra
def pingos(g, desenho, lugares):
    """Desenhos centrados em cada lugar, cada um de um tom só."""
    d = desenho.split()
    for x, y in lugares: carimba(g, desenho.replace("W", tom(x, y)), round(x - len(d[0]) / 2 + .5), round(y - len(d) / 2 + .5))
def em_volta(g, desenho, x, y):
    """O desenho, dado para cima ou para o canto de cima à esquerda, girado para os quatro lados."""
    d = desenho.split(); a, b = x + (len(d[0]) - 1) / 2, y + (len(d) - 1) / 2
    for _ in range(4):
        carimba(g, " ".join(d).replace("W", tom(a, b)), round(a - (len(d[0]) - 1) / 2), round(b - (len(d) - 1) / 2))
        d = ["".join(l) for l in zip(*d[::-1])]; a, b = len(g) - 1 - b, a
def estouro(f):
    c = 31.5; g = vazia(64)
    if f == 0:
        for x, y, r, luz in polar(64):
            if r <= 22: g[y][x] = tom(x, y) if r > 18.6 else "B" if math.hypot(x - c + 5, y - c + 5) > 17 else "i"
        carimba(g, "....WWWWW ..WWWWWW. .WWWWWW.. WWWWW.... WWWW..... WWW...... WWW...... .W.......", 18, 18); carimba(g, ".WW WWW WW.", 16, 28)
        bolinha(g, 10, 32, 28); bolinha(g, 6, 24, 34); bolinha(g, 4, 30, 42)
    if f == 1:
        em = lambda a, r: (c + r * math.cos(math.radians(a)), c + r * math.sin(math.radians(a)))
        for x, y, r, luz in polar(64):
            for meio, abre, grossa in PEDACOS:
                longe = abs((math.degrees(math.atan2(y - c, x - c)) - meio + 180) % 360 - 180) / abre      # 0 no meio do pedaço, 1 na ponta
                if r <= 26 and longe < 1 and r > 26 - max(1.6, grossa * (1 - longe ** 2) ** .5): g[y][x] = tom(*em(meio, 24))
        pingos(g, "WW WW", [em(a, r) for a, r in ((-68, 21), (-25, 20), (20, 21), (110, 21), (156, 20), (-160, 21))])      # nas falhas do anel
        bolinha(g, 10, 33, 24, False); bolinha(g, 6, 22, 31, False); bolinha(g, 4, 31, 40, False)
    if f == 2:
        em_volta(g, GOTA_DE_PE, 30, 2); em_volta(g, GOTA_DEITADA, 9, 9)
        pingos(g, PINGO, ((21.5, 5.5), (44.5, 7.5), (6.5, 23.5), (56.5, 42.5), (22.5, 56.5), (42.5, 56.5)))
        bolinha(g, 10, 34, 20, False); bolinha(g, 6, 21, 27, False); bolinha(g, 4, 30, 36, False)
    if f == 3:
        em_volta(g, PINGO, 30, 0); em_volta(g, ".WW WWW WW.", 7, 7); bolinha(g, 6, 36, 18, False); bolinha(g, 4, 21, 24, False)
    return linhas(g)


# ---- folhas: nome, título de cada quadro e o que vai para o drops.json
PECAS = {"perola": (lambda: [PEROLA.split()], "pérola"), "coracao-drop": (lambda: [com_borda(CORACAO.split())], "coração de drop"),
         "bolhas": (bolhas, "bolha do nado"), "falta-de-ar-folha": (lambda: [bolhinha(d) for d in FALTA_DE_AR], "bolhinha de falta de ar"),
         "bolha-grande-folha": (lambda: [bolha(f) for f in range(4)], "bolha grande"),
         "bolha-estouro-folha": (lambda: [estouro(f) for f in range(4)], "bolha grande estourando")}


def montar():
    os.makedirs(f"{AQUI}/quadros", exist_ok=True); dados = {"pixels_por_unidade": 32}
    for nome, (desenha, titulo) in PECAS.items():
        quadros, curto, img = desenha(), nome.replace("-folha", ""), []; n, w, h = len(quadros), len(quadros[0][0]), len(quadros[0])
        for i, q in enumerate(quadros):
            usa = {s for l in q for s in l}; cam = f"{AQUI}/quadros/{curto}{f'-{i}' if n > 1 else ''}.txt"
            gravar_grade(cam, f"{titulo}{f', {i + 1} de {n}' if n > 1 else ''}, {w}x{h}, luz de cima à esquerda, 32 px por unidade", [(s, v) for s, v in PALETA.items() if s in usa], q)
            img.append(cores(*ler(cam)))
        png(f"{AQUI}/{nome}.png", folha(img)); fps = {"bolha-grande": FPS, "bolha-estouro": FPS_ESTOURO}.get(curto)
        dados[curto] = {"quadro": [w, h], "fps": fps, "repete": curto == "bolha-grande", "quadros": list(range(n))} if fps else {"quadro": [w, h], "desenhos": list(range(n))} if n > 1 else {"tamanho": [w, h]}
    with open(f"{AQUI}/drops.json", "w", encoding="utf-8", newline="\n") as a: json.dump(dados, a, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    montar()
    import conferir
    sys.exit(conferir.conferir())
