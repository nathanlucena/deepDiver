"""Tela de escolha das cartas do baú (DIVE-75): peças em pecas/cartas/, medidas em pecas/cartas/cartas.json e pranchas em
design/amostras.

Usa o mesmo sistema das telas de vitória, derrota e pausa (telas.py): o painel do menu, o véu, a letra pequena de 7 px e o
botão azul, que aqui é a carta inteira. Os ícones são os do DIVE-74 (pixel-art/cartas). Só lê pixel-art.
Uso: python -X utf8 -B cartas.py
"""
from telas import *                                   # grava as peças das outras telas de novo, iguais
sys.path.insert(0, os.path.join(ARTE, "icones"))
from tela import abrir as abrir_com_alfa, recorte

PC = os.path.join(PECAS, "cartas")

# ---- letras que faltavam na letra pequena (nomes, efeitos e numerais romanos)
PEQ.update({c: pq(*v) if isinstance(v, tuple) else pq(v) for c, v in {
    "D": ".... ###. #..# #..# #..# #..# #..# ###.", "G": ".... .### #... #... #.## #..# #..# .###",
    "I": "... ### .#. .#. .#. .#. .#. ###", "Í": ".#. ### .#. .#. .#. .#. .#. ###", "L": ".... #... #... #... #... #... #... ####",
    "í": ".. .# #. .# .# .# .# .#", "%": "..... ##..# ##.#. ..#.. .#... #..## ...## .....",
    "-": "... ... ... ... ### ... ... ...", "+": "... ... ... .#. ### .#. ... ...", "›": "... ... #.. .#. ..# .#. #.. ...",
}.items()})

ROMANO = ["I", "II", "III", "IV", "V"]
ICONES = abrir_com_alfa(f"{ARTE}/cartas/icones-folha.png")
RAIO = ["0,5 corpo", "1 corpo", "1,5 corpo", "2,5 corpos", "meio andar"]
CARTAS = [  # chave, nome, efeito de cada nível (1 a 5), na ordem dos ícones
    ("coracao-de-coral", "Coração de Coral", lambda n: f"+{n} de vida, cura 1"),
    ("mare-rapida", "Maré Rápida", lambda n: f"recarga -{10 * n}%"),
    ("concha-ima", "Concha Ímã", lambda n: f"ímã de {RAIO[n - 1]}"),
    ("bolha-escudo", "Bolha Escudo", lambda n: f"1 golpe a cada {35 - 5 * n} s"),
    ("guelras", "Guelras", lambda n: f"oxigênio dura +{15 * n}%"),
    ("ostra-da-sorte", "Ostra da Sorte", lambda n: f"pérola dupla +{10 * n}%"),
]
ICONE_DA = {c: recorte(ICONES, i * 16, 0, 16, 16) for i, (c, *_) in enumerate(CARTAS)}

# ---- medidas em px de arte (1 px = 2 dp), do canto do painel
CW, CH, CGAP, Y_CARTAS = L - 2 * PAD, 42, 6, 44
SLOT = [6, 11, 20, 20]                     # quadro claro do ícone, na carta
NOME, NIVEL, EFEITO = [32, 4], [32, 16], [32, 28]

def pecas():
    os.makedirs(PC, exist_ok=True)
    guardar("cartas/frase-escolha", escrever("pequena", "Escolha uma carta.", "branco"))
    for c, nome_, efeito in CARTAS:
        guardar(f"cartas/nome-{c}", escrever("pequena", nome_, "creme"))
        for n in range(1, 6): guardar(f"cartas/efeito-{c}-{n}", escrever("pequena", efeito(n), "branco"))
    for i, r in enumerate(ROMANO): guardar(f"cartas/nivel-{i + 1}", escrever("pequena", r, "ciano"))
    guardar("cartas/seta", escrever("pequena", "›", "ciano")); guardar("cartas/palavra-nivel", escrever("pequena", "nível", "ciano"))
    for c, *_ in CARTAS: guardar(f"cartas/icone-{c}", ICONE_DA[c])
    Q = tela(SLOT[2], SLOT[3]); placa(Q, 0, 0, SLOT[2], SLOT[3], "branco"); guardar("cartas/quadro-do-icone", Q)

def nivel(atual, novo):
    """Linha do nível: a palavra e o novo numeral, ou o atual, a seta e o novo, em uma imagem."""
    partes = [PECA["cartas/palavra-nivel"]] + ([PECA[f"cartas/nivel-{atual}"], PECA["cartas/seta"]] if atual else []) + [PECA[f"cartas/nivel-{novo}"]]
    T = tela(sum(len(p[0]) for p in partes) + 3 * (len(partes) - 1), 10); x = 0
    for p in partes: por(T, p, x, 0); x += len(p[0]) + 3
    return T

def carta(c, atual, apertada=False):
    """Uma carta: a placa do botão azul, o ícone num quadro claro, o nome, o nível e o efeito do nível que ela dá."""
    T = tela(CW, CH); fatias(T, f"botao-azul-{'pressionado' if apertada else 'normal'}", 0, 0, CW, CH); d = 1 if apertada else 0
    x, y, w, h = SLOT; por(T, PECA["cartas/quadro-do-icone"], x, y + d); por(T, ICONE_DA[c], x + 2, y + 2 + d)
    por(T, PECA[f"cartas/nome-{c}"], NOME[0], NOME[1] + d); por(T, PECA[f"cartas/efeito-{c}-{atual + 1}"], EFEITO[0], EFEITO[1] + d)
    por(T, nivel(atual, atual + 1), NIVEL[0], NIVEL[1] + d)
    return T

def altura(n): return Y_CARTAS + n * CH + (n - 1) * CGAP + PAD

def painel_cartas(oferta, apertada=None):
    """oferta: lista de (chave, nível atual), 1 a 3 cartas."""
    H = altura(len(oferta)); P = tela(L, H); fatias(P, "painel", 0, 0, L, H)
    x, y, *_ = centrado("titulo-tesouro", 6); por(P, PECA["titulo-tesouro"], x, y)
    x, y, *_ = centrado("cartas/frase-escolha", 28); por(P, PECA["cartas/frase-escolha"], x, y)
    for i, (c, atual) in enumerate(oferta): por(P, carta(c, atual, apertada == i), PAD, Y_CARTAS + i * (CH + CGAP))
    return P

def camada_cartas(oferta, H, apertada=None, vidas=2, perolas=7):
    """HUD, véu e o painel das cartas, centrado como os outros."""
    U = tela(180, H); Hd = hud("A", vidas=vidas, peixes=0, perolas=perolas); por(U, Hd, 0, SEGURO); x, y, *_ = MED["A"]["pausa"]; por(U, PECA["pausa-normal"], x, SEGURO + y)
    veu = hx(COR["veu"])[:3] + (round(255 * M["veu"]["opacidade"]),)
    U = [[(tuple(round(c[k] + (veu[k] - c[k]) * veu[3] / 255) for k in range(3)) + (255,)) if c else veu for c in l] for l in U]
    P = painel_cartas(oferta, apertada); y0 = H // 2 - len(P) // 2
    for j, l in enumerate(P):
        for i, c in enumerate(l):
            if c: U[y0 + j][16 + i] = c
    return U, y0

def medidas():
    return {"unidade": "px de arte; 1 px = 2 dp = 2 unidades do Canvas de 360x640, Match 0",
            "unity": {"titulo_y": 6, "frase_y": 28, "carta_xywh": [PAD, Y_CARTAS, CW, CH], "entre": CGAP, "embaixo": PAD,
                      "quadro_xy": SLOT[:2], "icone_xy": [SLOT[0] + 2, SLOT[1] + 2], "nome_xy": NOME, "nivel_xy": NIVEL,
                      "efeito_xy": EFEITO, "entre_partes_do_nivel": 3, "pressionada_desce": 1},
            "painel": "o das outras telas (9 fatias, borda 2), 148 px de largura, centrado na tela inteira, com o véu a 72%",
            "titulo": {"peca": "titulo-tesouro (já no jogo)", "y": 6, "centrado": True},
            "frase": {"peca": "cartas/frase-escolha", "y": 28, "centrado": True},
            "cartas": {"x": PAD, "y_da_primeira": Y_CARTAS, "largura": CW, "altura": CH, "entre": CGAP, "quantas": "1 a 3, uma embaixo da outra",
                       "peca": "botao-azul-normal e botao-azul-pressionado (9 fatias, borda 3)", "pressionada_desce": 1,
                       "quadro_do_icone": {"xywh": SLOT, "cor": COR["branco"], "contorno": COR["k"], "icone_xy": [SLOT[0] + 2, SLOT[1] + 2],
                                           "icones": "cartas/icone-<carta>, 16x16, os de Sprites/Telas/icones-das-cartas.png"},
                       "nome": {"xy": NOME, "peca": "cartas/nome-<carta>", "cor": COR["creme"]},
                       "nivel": {"xy": NIVEL, "pecas": "cartas/palavra-nivel e o numeral novo (cartas/nivel-1 a 5); carta repetida: palavra, atual, cartas/seta e o próximo; 3 px entre as partes",
                                 "cor": COR["ciano"]},
                       "efeito": {"xy": EFEITO, "peca": "cartas/efeito-<carta>-<nível que a carta dá>", "cor": COR["branco"]},
                       "toque": "a carta inteira, 264x84 dp"},
            "altura_do_painel": {n: altura(n) for n in (1, 2, 3)},
            "entrar": "igual às outras telas; os toques só valem depois da entrada", "sem_pular": True,
            "pausa_e_voltar": "não abrem por cima; o voltar do Android não faz nada"}

# ---- pranchas
def tela_cartas(oferta, p, **k):
    U, _ = camada_cartas(oferta, ALTURA[p], **k); return juntar(fase_cheia("vitoria", p), U)
EX_4 = [("coracao-de-coral", 0), ("mare-rapida", 0), ("guelras", 0)]
EX_8 = [("coracao-de-coral", 0), ("mare-rapida", 1), ("bolha-escudo", 0)]
def pranchas():
    grava("DIVE-75-cartas-andar-8-9x16", tela_cartas(EX_8, "9x16"))
    grava("DIVE-75-cartas-andar-8-9x20", tela_cartas(EX_8, "9x20"))
    grava("DIVE-75-cartas-andar-4-9x16", tela_cartas(EX_4, "9x16"))
    # estados e textos mais longos, só o painel, 4 vezes
    casos = (("ANDAR 4: TRÊS NOVAS", EX_4, None), ("ANDAR 8: MARÉ, I PARA II", EX_8, None),
             ("A DO MEIO PRESSIONADA", EX_8, 1), ("SÓ DUAS CARTAS POSSÍVEIS", [("concha-ima", 3), ("ostra-da-sorte", 4)], None),
             ("TEXTOS MAIS LONGOS: NÍVEL V", [("concha-ima", 4), ("guelras", 4), ("coracao-de-coral", 4)], None),
             ("AS OUTRAS TRÊS, NÍVEL IV", [("bolha-escudo", 3), ("ostra-da-sorte", 3), ("mare-rapida", 3)], None))
    P = tela(3 * 616 + 24, 2 * 840, FUNDO)
    for i, (rot, of, ap) in enumerate(casos):
        x = 24 + (i % 3) * 616; y = (i // 3) * 840; texto(P, x, y + 30, rot, TINTA, 5); por(P, amplia(painel_cartas(of, ap), 4), x, y + 80)
    grava("DIVE-75-cartas-estados", P)

def conferir():
    ok = lambda nome, v, extra="": print("ok   " if v else "FALHA", nome, extra)
    for c, nome_, efeito in CARTAS:
        for atual in range(5):
            fim = NOME[0] + len(PECA[f"cartas/nome-{c}"][0]); ok(f"{nome_}: nome cabe", fim <= CW - 6, f"até {fim} de {CW - 6}")
            fim = NIVEL[0] + len(nivel(atual, atual + 1)[0]); ok(f"{nome_} {ROMANO[atual]}: nível cabe", fim <= CW - 6, f"até {fim} de {CW - 6}")
            fim = EFEITO[0] + len(PECA[f"cartas/efeito-{c}-{atual + 1}"][0]); ok(f"{nome_} {ROMANO[atual]}: efeito cabe", fim <= CW - 6, f"até {fim} de {CW - 6}")
    for n in (1, 2, 3):
        for p, H in ALTURA.items():
            y = H // 2 - altura(n) // 2; base = H - (12 if p == "9x20" else 0)
            ok(f"{n} cartas em {p}: abaixo do HUD e na área segura", y >= SEGURO + MED["altura"] and y + altura(n) <= base, f"painel de {y} a {y + altura(n)}")
    ok("toque da carta", CH * 2 >= 48 and CGAP * 2 >= 8, f"{CW * 2}x{CH * 2} dp, {CGAP * 2} dp entre elas")
    print("contrastes:")
    for nome_, v in (("nome creme na carta azul", contraste("creme", "azul")), ("efeito branco na carta azul", contraste("branco", "azul")),
                     ("nível ciano na carta azul", contraste("ciano", "azul")), ("contorno dos ícones no quadro claro", contraste("k", "branco")),
                     ("frase branca no painel", contraste("branco", "painel"))):
        print(f"  {v:5.1f}:1  {nome_}")

if __name__ == "__main__":
    pecas()
    with open(f"{PC}/cartas.json", "w", encoding="utf-8", newline="\n") as f: json.dump(medidas(), f, indent=1, ensure_ascii=False)
    pranchas(); conferir()
