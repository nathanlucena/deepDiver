"""Gera as fatias dos panoramas, os raios de luz, as folhas das peças animadas e o panoramas.json. Uso: python -X utf8 -B montar.py

Grava tudo em pecas/ e, no fim, roda o conferir.py. Não grava em Assets/. Para um panorama novo, crie o panorama_N.py com
ALTURAS, MAR, panorama() e pecas() e acrescente o número em PANORAMAS: os andares são contados na ordem da lista.
"""
import importlib, os, sys
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import AQUI, BAYER, LARG, fatias, png
SAIDA = os.path.join(AQUI, "pecas")
PANORAMAS = (1, 2, 3, 4)

# ---- raios de luz do andar 1: a única peça com transparência parcial
ALTO_DO_RAIO, ACIMA, COR_DO_RAIO = 400, 160, (232, 250, 236)
RAIOS = [("raio-fino", 96), ("raio-largo", 168), ("raio-fino", 272)]        # x da esquerda, na imagem de 480 px


def raio(larg):
    """Começa 160 px acima da fase e some antes do piso do andar 1. Desce para a direita, 1 px a cada 4 linhas, como a
    luz de todo o desenho. A força cai em quatro passagens pontilhadas, e a beira de 2 px tem metade da força."""
    quedas = ((ACIMA + 56, 62, 44), (ACIMA + 116, 44, 28), (ACIMA + 168, 28, 14), (ACIMA + 204, 14, 0)); img = []
    for y in range(ALTO_DO_RAIO):
        ini, l = y // 4, []
        for x in range(larg + ALTO_DO_RAIO // 4):
            forca = quedas[0][1]
            for t0, _, para in quedas:
                if (y - t0 + .5) / 2 > BAYER[y % 4][x % 4]: forca = para
            if not ini + 2 <= x < ini + larg - 2: forca //= 2
            l.append((*COR_DO_RAIO, forca) if forca and ini <= x < ini + larg else None)
        img.append(l)
    return img


# ---- um panorama: as fatias e as peças, cada peça já com o andar e o canto contado dentro da fatia
def um(numero):
    P = importlib.import_module(f"panorama_{numero}"); antes = 4 * (numero - 1); topos = [sum(P.ALTURAS[:k]) for k in range(4)]
    for k, f in enumerate(fatias(P.panorama(), P.ALTURAS)): png(f"{SAIDA}/mar-{antes + k + 1:02}.png", [[c + (255,) for c in l] for l in f])
    dados, enfeites, cardumes = {}, [], []
    for nome, fps, ordem, quadros, parados, nados in P.pecas():
        w, h = quadros[0].w, quadros[0].h; png(f"{SAIDA}/{nome}.png", [sum((q[y] for q in (t.imagem() for t in quadros)), []) for y in range(h)])
        def lugar(x, y):
            k = max(i for i in range(4) if topos[i] <= y + h / 2); return antes + k + 1, x, y - topos[k]
        e, c = [(nome, *lugar(x, y), a, v) for x, y, a, v in parados], [(nome, *lugar(x, y), v, o) for x, y, v, o in nados]
        dados[nome] = {"andar": (e + c)[0][1], "quadro": [w, h], "fps": fps, "quadros": ordem}; enfeites += e; cardumes += c
    return dados, enfeites, cardumes


def montar():
    os.makedirs(SAIDA, exist_ok=True)
    for f in os.listdir(SAIDA): os.remove(f"{SAIDA}/{f}")
    with ProcessPoolExecutor() as grupo: partes = list(grupo.map(um, PANORAMAS))
    for nome, larg in (("raio-fino", 16), ("raio-largo", 32)): png(f"{SAIDA}/{nome}.png", raio(larg))
    lista = lambda L: "[" + ", ".join("[" + ", ".join(f'"{v}"' if isinstance(v, str) else str(v) for v in i) + "]" for i in L) + "]"
    linhas = [f' "{n}": {{"andar": {d["andar"]}, "quadro": {d["quadro"]}, "fps": {d["fps"]}, "quadros": {d["quadros"]}}}' for p in partes for n, d in p[0].items()]
    linhas.append(' "montagem": {\n  "enfeites": ' + lista(sum((p[1] for p in partes), [])) + ',\n  "cardumes": ' + lista(sum((p[2] for p in partes), [])) + ',\n  "raios": ' + lista(RAIOS) + "\n }")
    open(f"{SAIDA}/panoramas.json", "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join(linhas) + "\n}\n")


if __name__ == "__main__":
    montar()
    from conferir import conferir                               # só agora: ele lê o panoramas.json ao carregar
    sys.exit(1 if conferir() else 0)
