"""Gera as 5 peças do cenário a 32 px por unidade e as grades em quadros/. Uso: python -X utf8 -B montar.py

Só grava nesta pasta. O desenho fica em pedra.py, parede.py, piso.py e plantas.py. No fim roda o conferir.py.
"""
import os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "ferramentas")]
from pixels import png, folha, hx
from parede import parede, base
from piso import piso
from plantas import coral, alga

# peça: (quadros, nome de cada quadro)
PECAS = {"tile-piso": (piso, ("meio", "ponta-esquerda", "ponta-direita")),
         "tile-parede": (parede, ("meio", "sem-vizinho-a-esquerda", "sem-vizinho-a-direita")),
         "base-rocha": (lambda: [base()], ("",)), "coral": (lambda: [coral()], ("",)), "alga-balanco": (alga, ("0", "1"))}


def montar():
    os.makedirs(f"{AQUI}/quadros", exist_ok=True)
    for nome, (desenha, quadros) in PECAS.items():
        telas = desenha()
        for T, q in zip(telas, quadros):
            arquivo = f"{nome}-{q}" if q else nome
            with open(f"{AQUI}/quadros/{arquivo}.txt", "w", encoding="utf-8", newline="\n") as f: f.write(T.texto(f"{nome} {q}".strip())[0])
        png(f"{AQUI}/{nome}.png", folha([[[hx(c) if c else None for c in l] for l in T.grade()] for T in telas]))


if __name__ == "__main__":
    montar()
    import conferir
    sys.exit(conferir.conferir())
