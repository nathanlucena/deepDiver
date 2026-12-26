"""Tela da loja permanente (DIVE-82): peças em pecas/loja/, medidas em pecas/loja/loja.json e pranchas em design/amostras.

Usa o sistema das outras telas (telas.py e cartas.py): o painel e o botão laranja do menu, o véu, a letra pequena de 7 px,
os algarismos de 10 px do HUD e o quadro claro do ícone. Os ícones são os do DIVE-81 (pixel-art/loja). Só lê pixel-art.
Duas abas no mesmo painel. Itens: cada linha mostra o que a compra dá (nome e ícone do próximo nível, e o valor de agora
ao lado do valor depois da compra). Armas: um cartão por arma, que o jogador compra e escolhe qual usar.
Uso: python -X utf8 -B loja.py
"""
from cartas import *                                  # grava as peças das outras telas de novo, iguais

PJ = os.path.join(PECAS, "loja")

# ---- letras que faltavam: F, Á, k e õ na letra pequena, L e j na letra dos títulos (mesmo traço)
PEQ.update({"k": pq(".... #... #... #..# #.#. ##.. #.#. #..#"), "õ": pq(".#.# #.#. .... .##. #..# #..# #..# .##."), "F": pq(".... #### #... #... ###. #... #... #..."), "Á": pq("..#. .##. #..# #..# #### #..# #..# #..#")})
TITULO.update({c: meio([[False] * len(l[0])] + l) for c, l in {
    "L": g("##.... ##.... ##.... ##.... ##.... ##.... ##.... ##.... ###### ######"),
    "j": g("...## ...## ..... ...## ...## ...## ...## ...## ...## ...## ##.## ##### .###."),
}.items()})
# e, na letra dos botões, A, E, I, U e s (abas, Usar)
BOTAO.update({"s": g(NOVAS["s"]), **{c: g(l) for c, l in {
    "A": ".#####. ####### ##...## ##...## ##...## ####### ####### ##...## ##...## ##...##",
    "I": "###### ###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. ###### ######",
    "U": "##...## ##...## ##...## ##...## ##...## ##...## ##...## ##...## ####### .#####.",
}.items()}})

# ---- itens. Valores: sem nível, 1, 2 e 3
ITENS = [
    ("roupa", ["Roupa de Lona", "Neoprene", "Traje Abissal"], "Corações", [None, "3", "4", "5"]),
    ("respirador", ["Snorkel", "Cilindro de Ar", "Pulmão de Coral"], "Oxigênio", ["100", "120", "140", "160"]),
    ("mascara", ["Máscara Embaçada", "Máscara de Vidro", "Máscara de Cristal"], "Água turva", ["normal", "-25%", "-50%", "-75%"]),
    ("lanterna", ["Vela no Pote", "Lanterna de Mão", "Farol Abissal"], "Escuridão", ["normal", "-25%", "-50%", "-75%"]),
    ("pes-de-pato", ["Pé de Pato Remendado", "Nadadeira de Competição", "Nadadeira de Arraia"], "Velocidade", ["normal", "+6%", "+12%", "+18%"]),
]
CHAVES = [c for c, *_ in ITENS]; ITEM = {c: (n, r, v) for c, n, r, v in ITENS}
MINIMO = {c: 1 if v[0] is None else 0 for c, _, _, v in ITENS}          # a roupa começa no nível 1
FILEIRA = {"roupa": 0, "respirador": 1, "mascara": 2, "lanterna": 3, "pes-de-pato": 5}      # linha na folha de ícones; a 4 é a das armas
# ---- armas: chave, nome, preço (0: o jogador já começa com ela), barras de 1 a 5 e lugar do ícone na folha (linha, coluna).
# Preços e barras aprovados em 23/12/2026; no jogo vêm da ConfigLoja. Sem a barra Dano enquanto todo inimigo morre com 1 golpe:
# para ela voltar, ponha ("dano", "Dano") em BARRAS, um valor a mais em cada arma e A_ROTULO, A_BARRA e A_PASSO_Y em [6, 24], [57, 26] e 9.
# Arma nova é mais uma linha aqui.
ARMAS = [("arpao-de-madeira", "Arpão de Madeira", 0, (2, 2), (4, 0)), ("arpao-de-ferro", "Arpão de Ferro", 300, (4, 2), (4, 1)),
         ("tridente-de-netuno", "Tridente de Netuno", 800, (2, 4), (4, 2))]
ARMA = {a[0]: a for a in ARMAS}; BARRAS = [("rapidez", "Rapidez"), ("alcance", "Alcance")]
PRECO = [100, 300, 800]                                                 # aprovados em 23/12/2026; no jogo vêm da ConfigLoja
FOLHA = abrir_com_alfa(f"{ARTE}/loja/itens-folha.png")
ICONE_DO = {(c, n): recorte(FOLHA, (n - 1) * 16, FILEIRA[c] * 16, 16, 16) for c in CHAVES for n in (1, 2, 3)}
ICONE_DA_ARMA = {a[0]: recorte(FOLHA, a[4][1] * 16, a[4][0] * 16, 16, 16) for a in ARMAS}

# ---- medidas em px de arte (1 px = 2 dp). As do cabeçalho contam do canto do painel; as da linha, do canto da linha
LL, BORDA = 164, 6                                                      # largura do painel (a do painel de volumes do menu) e margem
VOLTAR, VOLTAR_TOQUE, TITULO_XY = [6, 6, 24, 24], [0, 0, 34, 33], [37, 8]
TOTAL = {"direita": LL - BORDA - 1, "perola_y": 10, "numero_y": 13, "perola_ate_o_numero": 3}
ALTURA_LOJA = 290                                                       # a mesma nas duas abas
ABAS = [[6, 34, 75, 24], [83, 34, 75, 24]]; ABAS_TOQUE = [[5, 34, 77, 26], [82, 34, 77, 26]]; FAIXA = [6, 58, 152, 2]     # a parada é 2 px mais baixa
NOMES_DAS_ABAS = [("itens", "Itens"), ("armas", "Armas")]
Y_LINHAS, LW, LH, LGAP = 63, LL - 2 * BORDA, 40, 3
QUADRO, PINOS, PINO_PASSO = [5, 4, 20, 20], [5, 28], 7
NOME_XY, ROTULO_XY, VALOR_XY, PARTES = [31, 2], [31, 15], [31, 26], 3
COMPRA = [LW - 4 - 54, 13, 54, 24]; COMPRA_TOQUE = [COMPRA[0] - 2, COMPRA[1] - 2, COMPRA[2] + 4, COMPRA[3] + 4]
PERTO, PRECO_DESCE = 2, 7                                               # entre a pérola e o preço; topo do número, do topo do botão
# cartão da arma, do canto do cartão. A lista vai de Y_LINHAS até LISTA_FIM; passando disso, rola
AH, LISTA_FIM = 53, 284; CABEM = (LISTA_FIM - Y_LINHAS + LGAP) // (AH + LGAP)
A_QUADRO, A_NOME, A_ROTULO, A_BARRA, A_PASSO_Y, A_PASSO_X = [5, 3, 20, 20], [31, 8], [6, 26], [57, 28], 12, 7    # a barra tem 6 px de altura
A_BOTAO = [LW - 4 - 54, 25, 54, 24]; A_TOQUE = [A_BOTAO[0] - 2, A_BOTAO[1] - 2, A_BOTAO[2] + 4, A_BOTAO[3] + 4]
ROLAGEM = [160, Y_LINHAS, 2, LISTA_FIM - Y_LINHAS]; FUNDO_DA_ARMA = "painelLuz"
BASE = {"9x16": 0, "9x20": 12}                                          # barra de gestos
APAGADO, SOMBRA_APAGADA = "apagado", "#6f7aa3"

def pino(cor, borda):
    T = tela(6, 6); ret(T, 0, 0, 6, 6, borda); ret(T, 1, 1, 4, 4, cor); return T
def seta_voltar(T, desce=0):
    for j in range(12):                                                 # traço de 3 px, ponta para a esquerda
        ret(T, 8 + (5 - j if j < 6 else j - 6), 6 + j + desce, 3, 1, "branco")
def pecas_da_loja():
    os.makedirs(PJ, exist_ok=True)
    guardar("loja/titulo-loja", escrever("titulo", "Loja", "creme"))
    V = tela(24, 24); placa(V, 0, 0, 24, 24, "azul", "azulLuz", "azulSombra"); seta_voltar(V); guardar("loja/voltar-normal", V)
    V = tela(24, 24); placa(V, 0, 0, 24, 24, "azulSombra", "k"); ret(V, 1, 3, 22, 19, "azul"); seta_voltar(V, 1); guardar("loja/voltar-pressionado", V)
    guardar("loja/linha", feita(8, 8, lambda T: placa(T, 0, 0, 8, 8, "fundoTrilho")), 2)
    guardar("loja/compra-desabilitada", feita(12, 12, lambda T: placa(T, 0, 0, 12, 12, "fundo")), 3)
    clara = lambda c: sum(c[:3]) > 600
    guardar("loja/perola-apagada", [[c and (c if c == hx(COR["k"]) else hx(COR[APAGADO] if clara(c) else SOMBRA_APAGADA)) for c in l] for l in PECA["perola"]])
    guardar("loja/pino-tem", pino("ouro", "ouro")); guardar("loja/pino-compra", pino("fundoTrilho", "ouro")); guardar("loja/pino-falta", pino("fundoTrilho", SOMBRA_APAGADA))
    guardar("loja/seta", escrever("pequena", "›", "branco")); guardar("loja/maximo", escrever("pequena", "Máximo", "ouro"))
    for c, nomes, rotulo, valores in ITENS:
        guardar(f"loja/rotulo-{c}", escrever("pequena", rotulo, "branco"))
        for n, t in enumerate(nomes, 1): guardar(f"loja/nome-{c}-{n}", escrever("pequena", t, "creme"))
        for n, t in enumerate(valores):
            if t is None: continue
            if n < 3: guardar(f"loja/agora-{c}-{n}", escrever("pequena", t, "ciano"))
            if n > MINIMO[c]: guardar(f"loja/depois-{c}-{n}", escrever("pequena", t, "ouro"))
        for n in (1, 2, 3): guardar(f"loja/icone-{c}-{n}", ICONE_DO[c, n])

    # ---- abas
    guardar("loja/aba-ativa", feita(12, 12, lambda T: (placa(T, 0, 0, 12, 14, "creme", "puro"))), 3)       # sem borda embaixo: emenda na faixa
    guardar("loja/aba-parada", feita(12, 12, lambda T: placa(T, 0, 0, 12, 14, "azul", "azulLuz")), 3)
    guardar("loja/aba-pressionada", feita(12, 12, lambda T: (placa(T, 0, 0, 12, 14, "azulSombra", "k"), ret(T, 1, 3, 10, 9, "azul"))), 4)
    guardar("loja/aba-faixa", feita(1, 2, lambda T: ret(T, 0, 0, 1, 2, "creme")))
    for c, t in NOMES_DAS_ABAS: guardar(f"loja/aba-{c}-escuro", escrever("botao", t, "k")); guardar(f"loja/aba-{c}-claro", escrever("botao", t, "branco"))
    # ---- armas
    guardar("loja/cartao-em-uso", feita(8, 8, lambda T: placa(T, 0, 0, 8, 8, "fundoTrilho", borda="creme")), 2)
    guardar("loja/quadro-da-arma", feita(20, 20, lambda T: placa(T, 0, 0, 20, 20, FUNDO_DA_ARMA)))
    guardar("loja/barra-cheia", feita(6, 5, lambda T: ret(T, 0, 0, 6, 5, "ciano")))
    guardar("loja/barra-vazia", feita(6, 5, lambda T: (ret(T, 0, 0, 6, 5, SOMBRA_APAGADA), ret(T, 1, 1, 4, 3, "fundoTrilho"))))
    guardar("loja/texto-usar", escrever("botao", "Usar", "branco")); guardar("loja/em-uso", escrever("pequena", "Em uso", "creme"))
    guardar("loja/certo", [[p and hx(COR["creme"]) or None for p in l] for l in g(".......## ......### ##...###. ###.###.. .#####... ..###.... ...#.....")])
    guardar("loja/rolagem-trilho", feita(2, 2, lambda T: ret(T, 0, 0, 2, 2, "fundoTrilho"))); guardar("loja/rolagem-punho", feita(2, 2, lambda T: ret(T, 0, 0, 2, 2, "ciano")))
    for c, t in BARRAS: guardar(f"loja/rotulo-{c}", escrever("pequena", t, "branco"))
    for c, t, *_ in ARMAS: guardar(f"loja/nome-{c}", escrever("pequena", t, "creme")); guardar(f"loja/icone-{c}", ICONE_DA_ARMA[c])

def estado(n, perolas, preco): return "maximo" if n == 3 else "compravel" if perolas >= preco else "insuficiente"
def valor(c, n):
    """Linha do valor: o de agora, a seta e o de depois; no nível máximo, só o valor que o jogador tem."""
    p = [PECA[f"loja/depois-{c}-3"]] if n == 3 else [PECA[f"loja/agora-{c}-{n}"], PECA["loja/seta"], PECA[f"loja/depois-{c}-{n + 1}"]]
    T = tela(sum(len(i[0]) for i in p) + PARTES * (len(p) - 1), 10); x = 0
    for i in p: por(T, i, x, 0); x += len(i[0]) + PARTES
    return T
def compra(est, preco, apertado=False):
    w, h = COMPRA[2:]; T = tela(w, h); d = 1 if apertado else 0
    if est == "maximo": I = PECA["loja/maximo"]; por(T, I, (w - len(I[0])) // 2, 8); return T
    fatias(T, "loja/compra-desabilitada" if est == "insuficiente" else f"botao-{'pressionado' if apertado else 'normal'}", 0, 0, w, h)
    N = numero(str(preco), APAGADO if est == "insuficiente" else "k"); x = (w - 16 - PERTO - len(N[0])) // 2
    por(T, PECA["loja/perola-apagada" if est == "insuficiente" else "perola"], x, 4 + d); por(T, N, x + 16 + PERTO, PRECO_DESCE + d)
    return T
def linha(c, n, perolas, preco=None, apertado=False):
    """Uma linha. n: nível que o jogador tem. Mostra o item do nível seguinte, ou o do 3 quando já é o máximo."""
    T = tela(LW, LH); fatias(T, "loja/linha", 0, 0, LW, LH); mostra = min(3, n + 1); preco = PRECO[mostra - 1] if preco is None else preco
    x, y, *_ = QUADRO; por(T, PECA["cartas/quadro-do-icone"], x, y); por(T, ICONE_DO[c, mostra], x + 2, y + 2)
    for i in range(3): por(T, PECA["loja/pino-" + ("tem" if i < n else "compra" if i == n else "falta")], PINOS[0] + i * PINO_PASSO, PINOS[1])
    por(T, PECA[f"loja/nome-{c}-{mostra}"], *NOME_XY); por(T, PECA[f"loja/rotulo-{c}"], *ROTULO_XY); por(T, valor(c, n), *VALOR_XY)
    por(T, compra(estado(n, perolas, preco), preco, apertado), *COMPRA[:2]); return T
def cabecalho(P, total, voltar=False):
    por(P, PECA["loja/voltar-" + ("pressionado" if voltar else "normal")], *VOLTAR[:2]); por(P, PECA["loja/titulo-loja"], *TITULO_XY)
    N = numero(str(min(total, 99999)), "creme"); x = TOTAL["direita"] - len(N[0]); por(P, N, x, TOTAL["numero_y"])
    por(P, PECA["perola"], x - TOTAL["perola_ate_o_numero"] - 16, TOTAL["perola_y"])
def abas(P, ativa, apertada=False):
    """ativa: 0 (Itens) ou 1 (Armas). apertada: o dedo em cima da outra aba."""
    for i, (c, _) in enumerate(NOMES_DAS_ABAS):
        x, y, w, h = ABAS[i]; a = i == ativa; dy = 0 if a else 2; d = 1 if apertada and not a else 0
        fatias(P, "loja/aba-" + ("ativa" if a else "pressionada" if apertada else "parada"), x, y + dy, w, h - dy)
        I = PECA[f"loja/aba-{c}-{'escuro' if a else 'claro'}"]; por(P, I, x + (w - len(I[0])) // 2, y + 7 + dy // 2 + d)
    x, y, w, h = FAIXA; ret(P, x, y, w, h, "creme")
def base_loja(total, aba, voltar=False, outra=False):
    P = tela(LL, ALTURA_LOJA); fatias(P, "painel", 0, 0, LL, ALTURA_LOJA); cabecalho(P, total, voltar); abas(P, aba, outra); return P
def painel_loja(niveis, total, apertado=None, voltar=False, outra=False):
    P = base_loja(total, 0, voltar, outra)
    for i, c in enumerate(CHAVES): por(P, linha(c, niveis[i], total, None, apertado == i), BORDA, Y_LINHAS + i * (LH + LGAP))
    return P
def estado_da_arma(c, tem, usa, perolas, preco): return "em-uso" if c == usa else "comprada" if c in tem else "compravel" if perolas >= preco else "insuficiente"
def botao_da_arma(est, preco, apertado=False):
    w, h = A_BOTAO[2:]; d = 1 if apertado else 0
    if est in ("compravel", "insuficiente"): return compra(est, preco, apertado)
    T = tela(w, h)
    if est == "em-uso":
        I = PECA["loja/em-uso"]; V = PECA["loja/certo"]; x = (w - len(V[0]) - 4 - len(I[0])) // 2; por(T, V, x, 8); por(T, I, x + len(V[0]) + 4, 7); return T
    fatias(T, f"botao-azul-{'pressionado' if apertado else 'normal'}", 0, 0, w, h); I = PECA["loja/texto-usar"]; por(T, I, (w - len(I[0])) // 2, 7 + d); return T
def cartao(c, est, apertado=False, preco=None, barras=None):
    T = tela(LW, AH); fatias(T, "loja/cartao-em-uso" if est == "em-uso" else "loja/linha", 0, 0, LW, AH); _, _, pr, bs, _ = ARMA[c]
    x, y, *_ = A_QUADRO; por(T, PECA["loja/quadro-da-arma"], x, y); por(T, ICONE_DA_ARMA[c], x + 2, y + 2); por(T, PECA[f"loja/nome-{c}"], *A_NOME)
    for j, (b, _) in enumerate(BARRAS):
        por(T, PECA[f"loja/rotulo-{b}"], A_ROTULO[0], A_ROTULO[1] + j * A_PASSO_Y)
        for i in range(5): por(T, PECA["loja/barra-" + ("cheia" if i < (barras or bs)[j] else "vazia")], A_BARRA[0] + i * A_PASSO_X, A_BARRA[1] + j * A_PASSO_Y)
    por(T, botao_da_arma(est, pr if preco is None else preco, apertado), *A_BOTAO[:2]); return T
def painel_armas(tem, usa, total, apertado=None, voltar=False, outra=False, lista=None, rolou=0):
    """lista: chaves das armas, para mostrar mais do que cabe. rolou: px que a lista subiu."""
    P = base_loja(total, 1, voltar, outra); lista = lista or [a[0] for a in ARMAS]; inteira = len(lista) * (AH + LGAP) - LGAP; ve = LISTA_FIM - Y_LINHAS
    F = tela(LW, inteira)
    for i, c in enumerate(lista): por(F, cartao(c, estado_da_arma(c, tem, usa if i < len(ARMAS) else None, total, ARMA[c][2]), apertado == i), 0, i * (AH + LGAP))
    por(P, F[rolou:rolou + ve], BORDA, Y_LINHAS)
    if inteira > ve:
        x, y, w, h = ROLAGEM; ret(P, x, y, w, h, "fundoTrilho"); t = h * ve // inteira; ret(P, x, y + (h - t) * rolou // (inteira - ve), w, t, "ciano")
    return P
def topo_da_loja(p): return SEGURO + (ALTURA[p] - SEGURO - BASE[p] - ALTURA_LOJA) // 2

# ---- a Praia, das peças do DIVE-44, a 16 px por unidade (só leitura), com a mesma conta do menu.py, que grava arquivos ao abrir
PR = f"{ARTE}/praia/antes"; PRAIA = json.load(open(f"{PR}/praia.json", encoding="utf-8"))
JOGO = f"{ARTE}/mergulhador/base/jogo"
def praia(p):
    """Tela de 1080 px de largura. O mergulhador tem o dobro de pixels por unidade, como no jogo."""
    T = tela(180, 400)
    for c in PRAIA["camadas"]:
        I = abrir_com_alfa(f"{ARTE}/fundo/pecas/{c['peca']}.png" if c.get("do_fundo") else f"{PR}/{c['peca']}.png")
        x, y = c["xy"]; w = c.get("largura", len(I[0]))
        if "fps" in c: q = c["quadros"][0]; I = [l[q * w:q * w + w] for l in I]
        if c.get("vira"): I = espelho(I)
        por_misturando(T, I[c.get("corte", 0):], x, y)
    T = amplia(T, 2); E = json.load(open(f"{JOGO}/entrada.json", encoding="utf-8")); w, h = E["quadro"]
    por_misturando(T, recorte(abrir_com_alfa(f"{JOGO}/mergulhador-praia.png"), 0, 0, w, h), E["parado_xy"][0] * 2, E["parado_xy"][1] * 2)
    x, y, w, h = [v * 2 for v in PRAIA[f"camera_{p}"]]; H = ALTURA[p] * 6; cols = [x + i * w // 1080 for i in range(1080)]
    return [[l[i] for i in cols] for l in (T[y + j * h // H] for j in range(H))]
PRAIAS = {}
def tela_loja(p, P):
    if p not in PRAIAS: PRAIAS[p] = praia(p)
    veu = hx(COR["veu"])[:3] + (round(255 * M["veu"]["opacidade"]),)
    U = [[veu] * 180 for _ in range(ALTURA[p])]; por(U, P, (180 - LL) // 2, topo_da_loja(p)); return juntar(PRAIAS[p], U)

def medidas_da_loja():
    return {"unidade": "px de arte; 1 px = 2 dp = 2 unidades do Canvas de 360x640, Match 0",
            "unity": {
                "comum": {"largura": LL, "altura": ALTURA_LOJA, "voltar_xywh": VOLTAR, "voltar_toque": VOLTAR_TOQUE, "titulo_xy": TITULO_XY,
                          "total_direita": TOTAL["direita"], "total_perola_y": TOTAL["perola_y"], "total_numero_y": TOTAL["numero_y"],
                          "total_perola_ate_o_numero": TOTAL["perola_ate_o_numero"], "compra_perola_y": 4, "compra_numero_y": PRECO_DESCE,
                          "compra_perola_ate_o_numero": PERTO, "entre_algarismos": 1, "pressionado_desce": 1, "limite_total": 99999, "limite_preco": 9999},
                "abas": {"itens_xywh": ABAS[0], "armas_xywh": ABAS[1], "itens_toque": ABAS_TOQUE[0], "armas_toque": ABAS_TOQUE[1], "faixa_xywh": FAIXA,
                         "parada_desce": 2, "texto_y_ativa": 7, "texto_y_parada": 8},
                "itens": {"linha_xywh": [BORDA, Y_LINHAS, LW, LH], "entre": LGAP, "quadro_xy": QUADRO[:2], "icone_xy": [QUADRO[0] + 2, QUADRO[1] + 2],
                          "pinos_xy": PINOS, "pino_passo": PINO_PASSO, "nome_xy": NOME_XY, "rotulo_xy": ROTULO_XY, "valor_xy": VALOR_XY,
                          "entre_partes_do_valor": PARTES, "compra_xywh": COMPRA, "compra_toque": COMPRA_TOQUE, "maximo_y": 8},
                "armas": {"cartao_xywh": [BORDA, Y_LINHAS, LW, AH], "entre": LGAP, "lista_xywh": [BORDA, Y_LINHAS, LW, LISTA_FIM - Y_LINHAS], "cabem_sem_rolar": CABEM,
                          "quadro_xy": A_QUADRO[:2], "icone_xy": [A_QUADRO[0] + 2, A_QUADRO[1] + 2], "nome_xy": A_NOME, "rotulo_xy": A_ROTULO, "barra_xy": A_BARRA,
                          "barra_passo_x": A_PASSO_X, "barra_passo_y": A_PASSO_Y, "partes_da_barra": 5, "botao_xywh": A_BOTAO, "botao_toque": A_TOQUE,
                          "usar_y": 7, "certo_y": 8, "em_uso_y": 7, "certo_ate_o_texto": 4, "rolagem_xywh": ROLAGEM}},
            "origem": "comum, abas, linha, cartao, lista e rolagem contam do canto do painel; o resto de itens e armas, do canto da linha ou do cartão; os campos _y de comprar, usar, em uso e máximo, do topo do botão; texto_y das abas, do y de abas",
            "painel": "o do menu (9 fatias, borda 2), centrado na largura da tela e na altura da área segura (não da tela inteira), com o véu a 72% sobre a Praia; o bloco do menu fica escondido",
            "topo_do_painel": {p: topo_da_loja(p) for p in ALTURA},
            "nove_fatias": {"loja/linha": 2, "loja/cartao-em-uso": 2, "loja/aba-ativa": 3, "loja/aba-parada": 3, "loja/aba-pressionada": 4, "botao-azul-normal": 3, "botao-azul-pressionado": 4, "loja/compra-desabilitada": 3, "botao-normal": 3, "botao-pressionado": 4},
            "itens": [{"chave": c, "linha_na_folha": FILEIRA[c], "comeca_no_nivel": MINIMO[c], "nomes": n, "rotulo": r, "valores": v} for c, n, r, v in ITENS],
            "armas": [{"chave": c, "nome": t, "preco": pr, "barras": dict(zip([b for b, _ in BARRAS], bs)), "quadro_na_folha": f[0] * 3 + f[1]} for c, t, pr, bs, f in ARMAS],
            "abas": {"ativa": "loja/aba-ativa com o texto loja/aba-<aba>-escuro, emendada na loja/aba-faixa", "outra": "loja/aba-parada ou loja/aba-pressionada, com loja/aba-<aba>-claro", "troca": "na hora, sem mudar o painel"},
            "estados_da_arma": {"em_uso": "loja/cartao-em-uso no lugar de loja/linha; loja/certo e loja/em-uso centrados juntos no lugar do botão; sem toque",
                                "comprada": "botao-azul-normal e botao-azul-pressionado, com loja/texto-usar centrado; trocar é de graça",
                                "compravel_e_insuficiente": "iguais aos dos itens"},
            "barras": "loja/barra-cheia do primeiro até o valor, loja/barra-vazia no resto; rapidez: recarga mais curta, barra maior",
            "rolagem_das_armas": f"até {CABEM} armas não rola; com mais, a lista rola na vertical dentro de lista_xywh, com máscara, e aparecem loja/rolagem-trilho e loja/rolagem-punho (altura do punho: a fração visível). Abre com a arma em uso à vista",
            "icones": "Sprites/Telas/itens-da-loja.png: linha_na_folha vezes 3, mais o nível menos 1; armas: quadro_na_folha",
            "mostra": "o nome e o ícone do próximo nível; no nível 3, os do nível 3",
            "pinos": {"loja/pino-tem": "nível que o jogador já tem", "loja/pino-compra": "nível que a compra dá", "loja/pino-falta": "os seguintes"},
            "valor": "loja/agora-<item>-<nível atual>, loja/seta e loja/depois-<item>-<próximo nível>; no nível 3, só loja/depois-<item>-3",
            "estados": {"compravel": {"peca": "botao-normal e botao-pressionado do menu", "perola": "perola", "numero": COR["k"]},
                        "insuficiente": {"peca": "loja/compra-desabilitada", "perola": "loja/perola-apagada", "numero": COR[APAGADO], "toque": "nenhum"},
                        "maximo": {"peca": "loja/maximo, centrada no lugar do botão", "toque": "nenhum"}},
            "numeros": {"pecas": "numeros-10px (já no jogo)", "total_cor": COR["creme"], "conjunto_do_preco": "pérola e número centrados juntos na largura do botão"},
            "voltar_do_android": "igual ao botão de voltar", "entrar": "igual às outras telas; os toques só valem depois da entrada"}

# ---- pranchas
NOVO, MEIO = ([1, 0, 0, 0, 0], 35), ([2, 1, 0, 3, 1], 460)
MAD, FER, TRI = [a[0] for a in ARMAS]
ARMAS_MEIO, ARMAS_COMECO = ([MAD, FER], FER, 460), ([MAD], MAD, 460)
def pranchas_da_loja():
    grava("DIVE-82-loja-jogador-novo-9x16", tela_loja("9x16", painel_loja(*NOVO)))
    for p in ALTURA: grava(f"DIVE-82-loja-meio-de-jogo-{p}", tela_loja(p, painel_loja(*MEIO)))
    grava("DIVE-82-loja-armas-9x16", tela_loja("9x16", painel_armas(*ARMAS_MEIO))); grava("DIVE-82-loja-armas-9x20", tela_loja("9x20", painel_armas(*ARMAS_COMECO)))
    P = tela(4 * 564 + 24, 1200 + 96, FUNDO)                            # área segura e alvos de toque, na metade do tamanho
    for i, (rot, p, pn, al) in enumerate((r_, p, pn, al) for r_, pn, al in (("ITENS", painel_loja(*MEIO), alvos_itens), ("ARMAS", painel_armas(*ARMAS_COMECO), alvos_armas)) for p in ALTURA):
        x = 24 + i * 564; texto(P, x, 30, f"{rot}, {p.replace('x', ':')}", TINTA, 5)
        vivos = [i for i in range(5) if MEIO[0][i] < 3] if rot == "ITENS" else [1, 2]
        por(P, metade(toques(recorte_da_camera(tela_loja(p, pn), base=BASE[p] * 6), al(p, vivos))), x, 72)
    grava("DIVE-82-loja-area-segura", P)
    itens = (("COMPRÁVEL", ("respirador", 1, 460), {}), ("COMPRÁVEL, PRESSIONADO", ("respirador", 1, 460), dict(apertado=True)),
             ("PÉROLAS INSUFICIENTES", ("respirador", 1, 35), {}), ("NÍVEL MÁXIMO", ("respirador", 3, 230), {}),
             ("NOME LONGO", ("pes-de-pato", 1, 460), {}), ("NOME LONGO, SEM O ITEM", ("pes-de-pato", 0, 35), {}),
             ("PREÇO MAIS LARGO, 4 DÍGITOS", ("lanterna", 1, 99999), dict(preco=2222)), ("PREÇO 9999, INSUFICIENTE", ("mascara", 0, 0), dict(preco=9999)))
    armas = (("EM USO, SEM BOTÃO", (MAD, "em-uso"), {}), ("TRIDENTE EM USO", (TRI, "em-uso"), {}),
             ("COMPRADA", (FER, "comprada"), {}), ("COMPRADA, USAR PRESSIONADO", (FER, "comprada"), dict(apertado=True)),
             ("COMPRÁVEL", (TRI, "compravel"), {}), ("COMPRÁVEL, PRESSIONADO", (TRI, "compravel"), dict(apertado=True)),
             ("PÉROLAS INSUFICIENTES", (TRI, "insuficiente"), {}), ("PREÇO 2222, BARRAS EM 5 E 1", (TRI, "compravel"), dict(preco=2222, barras=(5, 1))))
    T1, T2 = 60, 60 + 4 * 310 + 70; T3 = T2 + 4 * 390 + 70; P = tela(2 * 936 + 24, T3 + 960, FUNDO)
    texto(P, 24, T1 - 40, "ABA ITENS", OURO, 6); texto(P, 24, T2 - 40, "ABA ARMAS", OURO, 6); texto(P, 24, T3 - 40, "PAINEL", OURO, 6)
    for topo, alt, casos, f in ((T1, 310, itens, linha), (T2, 390, armas, cartao)):
        for i, (rot, a, k) in enumerate(casos):
            x, y = 24 + (i % 2) * 936, topo + (i // 2) * alt; texto(P, x, y + 20, rot, TINTA, 5); por(P, amplia(f(*a, **k), 6), x, y + 56)
    for i, (rot, pn) in enumerate((("ABA ARMAS PRESSIONADA, TOTAL 99999", painel_loja([3] * 5, 99999, outra=True)), ("ABA ITENS E VOLTAR PRESSIONADOS", painel_armas([MAD, FER, TRI], TRI, 0, voltar=True, outra=True)),
                                   ("EXEMPLO COM 7 ARMAS: A LISTA ROLA", painel_armas(*ARMAS_MEIO, lista=[MAD, FER, TRI, FER, TRI, FER, TRI], rolou=30)))):
        x = 24 + i * 624; texto(P, x, T3 + 20, rot, TINTA, 4); por(P, amplia(pn, 3), x, T3 + 56)
    grava("DIVE-82-loja-estados", P)

# ---- conferência
def alvos(p, y_linha, passo, toque, quais):
    x0, y0 = (180 - LL) // 2, topo_da_loja(p); x, y, w, h = toque
    return [[x0 + a, y0 + b, c, d] for a, b, c, d in (VOLTAR_TOQUE, *ABAS_TOQUE)] + [[x0 + BORDA + x, y0 + y_linha + i * passo + y, w, h] for i in quais]
def alvos_itens(p, quais=range(5)): return alvos(p, Y_LINHAS, LH + LGAP, COMPRA_TOQUE, quais)
def alvos_armas(p, quais=range(CABEM)): return alvos(p, Y_LINHAS, AH + LGAP, A_TOQUE, quais)
def caixa(I, x, y):
    """Retângulo dos pixels pintados da peça, na posição x, y."""
    p = [(i, j) for j, l in enumerate(I) for i, c in enumerate(l) if c]; xs, ys = [a for a, _ in p], [b for _, b in p]
    return x + min(xs), y + min(ys), x + max(xs) + 1, y + max(ys) + 1
def separadas(a, b, f=1): return a[2] + f <= b[0] or b[2] + f <= a[0] or a[3] + f <= b[1] or b[3] + f <= a[1]
def pintados(I, x, y): return {(x + i, y + j) for j, l in enumerate(I) for i, c in enumerate(l) if c}
def livres(a, b):
    """Um rótulo desce no vão do outro ("Rapidez" sobre "Alcance"): vale se sobra 1 px entre os pixels pintados."""
    return not any((x + i, y + j) in b for x, y in a for i in (-1, 0, 1) for j in (-1, 0, 1))
def conferir_loja():
    falhas = []
    def ok(nome, v, extra=""): v or falhas.append(nome); print("ok   " if v else "FALHA", nome, extra)
    for c, nomes, rotulo, _ in ITENS:
        for n in range(MINIMO[c], 4):
            m = min(3, n + 1); bx, by, bw, bh = COMPRA; botao_ = (bx, by, bx + bw, by + bh)
            partes = {"nome": caixa(PECA[f"loja/nome-{c}-{m}"], *NOME_XY), "rótulo": caixa(PECA[f"loja/rotulo-{c}"], *ROTULO_XY), "valor": caixa(valor(c, n), *VALOR_XY),
                      "botão": botao_, "quadro": (QUADRO[0], QUADRO[1], QUADRO[0] + 20, QUADRO[1] + 20), "pinos": (PINOS[0], PINOS[1], PINOS[0] + 20, PINOS[1] + 6)}
            nomes_ = list(partes); bate = [(a, b) for i, a in enumerate(nomes_) for b in nomes_[i + 1:] if not separadas(partes[a], partes[b])]
            fora = [a for a, r in partes.items() if r[0] < 3 or r[1] < 2 or r[2] > LW - 3 or r[3] > LH - 2]
            ok(f"{nomes[m - 1]}, tendo o nível {n}: nada encosta nem sai da linha", not bate and not fora,
               f"nome até x {partes['nome'][2]} de {LW - 3}, valor até {partes['valor'][2]} (botão em {bx}) {bate or ''}{fora or ''}")
    for c, t, *_ in ARMAS:
        for est in ("em-uso", "comprada", "compravel", "insuficiente"):
            partes = {"quadro": caixa(PECA["loja/quadro-da-arma"], *A_QUADRO[:2]), "nome": caixa(PECA[f"loja/nome-{c}"], *A_NOME), "botão": caixa(botao_da_arma(est, 2222), *A_BOTAO[:2])}
            for j, (b, _) in enumerate(BARRAS):
                partes[f"rótulo {b}"] = caixa(PECA[f"loja/rotulo-{b}"], A_ROTULO[0], A_ROTULO[1] + j * A_PASSO_Y)
                y = A_BARRA[1] + j * A_PASSO_Y; partes[f"barra {b}"] = (A_BARRA[0], y, A_BARRA[0] + 4 * A_PASSO_X + 6, y + 5)
            tinta = {f"rótulo {b}": pintados(PECA[f"loja/rotulo-{b}"], A_ROTULO[0], A_ROTULO[1] + j * A_PASSO_Y) for j, (b, _) in enumerate(BARRAS)}
            ns = list(partes); bate = [(a, b) for i, a in enumerate(ns) for b in ns[i + 1:] if not separadas(partes[a], partes[b])
                                       and not (a in tinta and b in tinta and livres(tinta[a], tinta[b]))]
            fora = [a for a, q in partes.items() if q[0] < 3 or q[1] < 3 or q[2] > LW - 3 or q[3] > AH - 3]
            ok(f"{t}, {est}: nada encosta nem sai do cartão", not bate and not fora, f"nome até x {partes['nome'][2]} de {LW - 3}, barras até {A_BARRA[0] + 4 * A_PASSO_X + 6} (botão em {partes['botão'][0]}) {bate or ''}{fora or ''}")
    ok("itens e armas terminam dentro do painel", Y_LINHAS + 5 * LH + 4 * LGAP <= LISTA_FIM and Y_LINHAS + CABEM * AH + (CABEM - 1) * LGAP <= LISTA_FIM <= ALTURA_LOJA - 4, f"itens até {Y_LINHAS + 5 * LH + 4 * LGAP}, {CABEM} armas até {Y_LINHAS + CABEM * AH + (CABEM - 1) * LGAP}, limite {LISTA_FIM}")
    for i, (c, _) in enumerate(NOMES_DAS_ABAS): w = len(PECA[f"loja/aba-{c}-escuro"][0]); ok(f"texto da aba {c} cabe", w <= ABAS[i][2] - 12, f"{w} de {ABAS[i][2] - 12} px")
    largo = max(range(1000, 10000), key=lambda v: len(numero(str(v), "k")[0])); w = 16 + PERTO + len(numero(str(largo), "k")[0]); ok("preço mais largo de 4 dígitos cabe no botão", w <= COMPRA[2] - 4, f"{largo}: {w} px de {COMPRA[2] - 4}")
    w = len(numero("22222", "k")[0]); ini = TOTAL["direita"] - w - TOTAL["perola_ate_o_numero"] - 16; fim = TITULO_XY[0] + len(PECA["loja/titulo-loja"][0])
    ok("total mais largo de 5 dígitos não encosta no título", ini - fim >= 2, f"título até {fim}, pérola em {ini}")
    ok("título não encosta no voltar nem nas abas", TITULO_XY[0] - VOLTAR[0] - VOLTAR[2] >= 4 and caixa(PECA["loja/titulo-loja"], *TITULO_XY)[3] < ABAS[0][1], f"até y {caixa(PECA['loja/titulo-loja'], *TITULO_XY)[3]} de {ABAS[0][1]}")
    for p, H in ALTURA.items():
        y = topo_da_loja(p); ok(f"painel na área segura em {p}", y >= SEGURO and y + ALTURA_LOJA <= H - BASE[p], f"de {y} a {y + ALTURA_LOJA}, área segura de {SEGURO} a {H - BASE[p]}")
        for aba, A in (("itens", alvos_itens(p)), ("armas", alvos_armas(p))):
            ok(f"alvos de 48 dp ou mais em {p}, {aba}", all(min(a[2:]) >= 24 for a in A), ", ".join(sorted({f"{a[2] * 2}x{a[3] * 2}" for a in A})) + " dp")
            ok(f"alvos sem sobreposição em {p}, {aba}", all(separadas((a[0], a[1], a[0] + a[2], a[1] + a[3]), (b[0], b[1], b[0] + b[2], b[1] + b[3]), 0) for i, a in enumerate(A) for b in A[i + 1:]))
            folga = min(b[1] - a[1] - a[3] for a, b in zip(A[2:], A[3:])); ok(f"folga entre a aba e os botões em {p}, {aba}", folga >= 4, f"{folga * 2} dp")
    linha_ = "fundoTrilho"; print("contrastes:")
    for nome_, a, b, minimo in (("nome creme na linha", "creme", linha_, 4.5), ("rótulo branco na linha", "branco", linha_, 4.5), ("valor de agora, ciano na linha", "ciano", linha_, 4.5),
                                ("valor de depois e Máximo, ouro na linha", "ouro", linha_, 4.5), ("preço escuro no laranja", "k", "laranja", 4.5), ("preço no botão desabilitado", APAGADO, "fundo", 4.5),
                                ("pérola apagada no botão desabilitado", APAGADO, "fundo", 3), ("título e total no painel", "creme", "painel", 4.5), ("seta do voltar no azul", "branco", "azul", 3),
                                ("pino cheio na linha", "ouro", linha_, 3), ("borda do pino vazio na linha", SOMBRA_APAGADA, linha_, 3), ("contorno do ícone no quadro", "k", "branco", 3),
                                ("botão laranja na linha", "laranja", linha_, 3),
                                ("texto escuro na aba ativa", "k", "creme", 4.5), ("texto claro na aba parada", "branco", "azul", 4.5), ("aba ativa contra o painel", "creme", "painel", 3), ("aba ativa contra a parada", "creme", "azul", 3),
                                ("borda da arma em uso contra o painel", "creme", "painel", 3), ("Em uso, na linha", "creme", linha_, 4.5), ("Usar no botão azul", "branco", "azul", 4.5),
                                ("barra cheia na linha", "ciano", linha_, 3), ("barra cheia contra o contorno da vazia", "ciano", SOMBRA_APAGADA, 2.5), ("pontas claras do tridente no quadro da arma", "#ffffff", FUNDO_DA_ARMA, 3), ("contorno do ícone no quadro da arma", "k", FUNDO_DA_ARMA, 3),
                                ("punho da rolagem no trilho", "ciano", "fundoTrilho", 3)):
        v = contraste(a, b); ok(f"  {v:4.1f}:1  {nome_}", v >= minimo, f"(mínimo {minimo})")
    print("conferência da loja:", "tudo certo" if not falhas else f"{len(falhas)} FALHAS: {falhas}")

if __name__ == "__main__":
    pecas(); pecas_da_loja()
    with open(f"{PJ}/loja.json", "w", encoding="utf-8", newline="\n") as f: json.dump(medidas_da_loja(), f, indent=1, ensure_ascii=False)
    pranchas_da_loja(); conferir_loja()
