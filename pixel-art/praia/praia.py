"""Praia da abertura (DIVE-44, redesenhada a 32 px por unidade no DIVE-111). Uso: python -X utf8 -B praia.py

Grava as peças e o praia.json em pecas/, a cena parada em praia-cenario.png e, no fim, roda o conferir.py. Não grava em
Assets/. O desenho fica em ceu.py, recife.py, areia.py e coqueiro.py. A arte antiga, a 16 px por unidade, está em antes/.

O cenário tem 180x400 px do jogo: a câmera mostra 180x320 a partir de y=40 em 9:16, e 176x391 a partir de (2, 4) em 9:20.
"""
import json
from comum import *
import ceu, recife
from tela import abrir, recorte, por, tela
from pixels import hx as cor4                                # com alfa; o hx do comum.py é só RGB


def camadas():
    """As peças no cenário, de trás para a frente, em px do jogo e com o canto de cima à esquerda."""
    nuvem = lambda n, x, y, v: {"peca": n, "xy": [x, y], "px_por_segundo": v, "volta": 240}
    (x1, y1), (x2, y2) = recife.CAPIM; giro = [0, 1, 2, 3]
    return [{"peca": "ceu-e-mar", "xy": [0, 0]},
            nuvem("nuvem-1", 17, 59, 1.5), nuvem("nuvem-2", 140, 85, 1.5), nuvem("nuvem-3", 2, 151, 2), nuvem("nuvem-4", 142, 171, 2),
            {"peca": "nuvens-do-horizonte", "xy": [0, HORIZONTE - 22], "px_por_segundo": 1, "repete": 240},
            {"peca": "ilha", "xy": [90, HORIZONTE - 12]},
            {"peca": "brilhos-do-mar", "xy": [0, HORIZONTE], "fps": 2, "quadros": giro, "largura": L},
            {"peca": "capim-do-recife", "xy": [x2, y2], "fps": 3, "quadros": giro, "largura": 16},
            {"peca": "capim-do-recife", "xy": [x1, y1], "fps": 3, "quadros": [2, 3, 0, 1], "largura": 16},
            # Nada para a direita: com velocidade negativa, o NadoDoCardume.cs espelharia o desenho.
            {"peca": "cardume-da-praia", "xy": [104, recife.CARDUME[1]], "fps": 5, "quadros": giro, "largura": 42,
             "px_por_segundo": 6, "desde": recife.CARDUME[0], "volta": 120, "vira": False},
            {"peca": "raio-fino", "xy": [106, AGUA]}, {"peca": "raio-largo", "xy": [130, AGUA]},
            {"peca": "espuma", "xy": [88, AGUA - 3], "fps": 3, "quadros": giro, "largura": 92},
            {"peca": "areia", "xy": [0, AREIA_Y]},
            {"peca": "coqueiro", "xy": [-3, 241], "fps": 2, "quadros": [0, 1, 2, 1], "largura": 60}]


MONTAGEM = {"cenario": [L, A], "camera_9x16": [0, 40, 180, 320], "camera_9x20": [2, 4, 176, 391], "linha_da_agua": AGUA, "camadas": camadas()}


def desenha():
    """Todas as peças: {nome: lista de quadros}."""
    import areia, coqueiro
    T = Quadro(2 * L, 2 * A); C = Quadro(2 * L, 2 * HORIZONTE); ceu.CEU.pinta(C); T.g[:2 * HORIZONTE] = C.g
    ceu.mar_aberto(T, 2 * HORIZONTE); T.g[2 * AGUA:] = recife.agua().g
    de_hex = lambda q: [[c and cor4(c) for c in l] for l in q.grade()]
    P = {"ceu-e-mar": [T], "nuvens-do-horizonte": [ceu.nuvens_do_horizonte()], "ilha": [ceu.ilha()], "brilhos-do-mar": ceu.brilhos(), "espuma": ceu.espuma(),
         "capim-do-recife": recife.capim(), "cardume-da-praia": recife.cardume(), **{n: [q] for n, q in ceu.nuvens_soltas().items()}}
    P = {n: [q.imagem() for q in qs] for n, qs in P.items()}
    P["areia"], P["coqueiro"] = [de_hex(areia.barranco())], [de_hex(q) for q in coqueiro.coqueiro()]
    P["raio-fino"], P["raio-largo"] = [recife.raio(16)], [recife.raio(32)]
    return P


def gravar():
    os.makedirs(PECAS, exist_ok=True); P = desenha()
    for f in os.listdir(PECAS): os.remove(f"{PECAS}/{f}")
    for nome, qs in P.items(): png(f"{PECAS}/{nome}.png", [sum((q[y] for q in qs), []) for y in range(len(qs[0]))])
    json.dump(MONTAGEM, open(f"{PECAS}/praia.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    png(f"{AQUI}/praia-cenario.png", cenario())


# ---------------------------------------------------------------- a cena montada como o jogo monta
_folhas = {}


def quadro(camada, t):
    """O desenho da camada no tempo t e o canto dela, em px da imagem."""
    n = camada["peca"]; img = _folhas.setdefault(n, abrir(f"{PECAS}/{n}.png")); x, y = camada["xy"]
    if "fps" in camada: q, w = camada["quadros"], 2 * camada["largura"]; img = recorte(img, q[int(t * camada["fps"]) % len(q)] * w, 0, w, len(img))
    if "volta" in camada: de = camada.get("desde", -50); x = round((x + camada["px_por_segundo"] * t - de) % camada["volta"]) + de
    if "repete" in camada: x = round(camada["px_por_segundo"] * t) % camada["repete"]
    return img, 2 * x, 2 * y


def cenario(t=0, ate=None):
    """A cena inteira no tempo t, em segundos. No jogo, a força dos raios é multiplicada por 0,6 (BalancoDaLuz.cs)."""
    T = tela(2 * L, 2 * A)
    for c in MONTAGEM["camadas"][:ate]:
        img, x, y = quadro(c, t)
        if c["peca"].startswith("raio-"): img = [[p and p[:3] + (round(p[3] * .6),) for p in l] for l in img]
        if "repete" in c: por(T, img, x - 2 * c["repete"], y)
        por(T, img, x, y)
    return T


# ---------------------------------------------------------------- o mergulhador na praia
_JOGO = os.path.join(ARTE, "mergulhador", "base", "jogo")
ENTRA = json.load(open(f"{_JOGO}/entrada.json", encoding="utf-8")); _MERGULHADOR = abrir(f"{_JOGO}/mergulhador-praia.png")


def pose(i):
    w, h = ENTRA["quadro"]; c = ENTRA["colunas"]; return recorte(_MERGULHADOR, i % c * w, i // c * h, w, h)


def cena(t=0, entrada=None, fundo=None):
    """A cena com o mergulhador: de pé ou no quadro dado da entrada na água."""
    T = fundo or cenario(t)
    i, (x, y) = (ENTRA["pe"]["quadros"][int(t * ENTRA["pe"]["fps"]) % 2], ENTRA["parado_xy"]) if entrada is None else (ENTRA["entrada"]["quadros"][entrada], ENTRA["caminho_xy"][entrada])
    por(T, pose(i), 2 * x, 2 * y); return T


if __name__ == "__main__":
    gravar()
    sys.path.insert(0, AQUI)                                 # os imports de panoramas/ e cenario/ põem as pastas deles na frente
    from conferir import conferir
    sys.exit(1 if conferir() else 0)
