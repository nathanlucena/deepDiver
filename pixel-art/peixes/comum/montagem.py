"""Grava os quadros em texto, a folha e o animacoes.json de um peixe. Usado pelo montar.py de cada pasta."""
import json, os, sys
sys.dont_write_bytecode = True
ARTE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ARTE, "ferramentas"))
from pixels import png, folha, hx


def montar(pasta, nome, quadros, tamanho, colisor, animacoes):
    """animacoes: (nome, quadros por segundo, repete, quantos quadros), na ordem da folha. Só grava na pasta."""
    os.makedirs(f"{pasta}/quadros", exist_ok=True); dados, n = {}, 0
    for anim, fps, repete, total in animacoes:
        for i in range(total):
            with open(f"{pasta}/quadros/{nome}-{anim}-{i}.txt", "w", encoding="utf-8", newline="\n") as f:
                f.write(quadros[n + i].texto(f"{nome}, {anim}-{i}")[0])
        dados[anim] = {"fps": fps, "repete": repete, "quadros": list(range(n, n + total))}; n += total
    assert n == len(quadros), (n, len(quadros))
    png(f"{pasta}/{nome}-folha.png", folha([[[hx(c) if c else None for c in l] for l in T.grade()] for T in quadros]))
    # "colisor_px" e "ancora_px" vêm antes de "animacoes": a leitura da Unity procura o fim do bloco em }}}.
    w, h = tamanho
    with open(f"{pasta}/animacoes.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({nome: {"quadro": [w, h], "escala": 2, "colisor_px": colisor, "ancora_px": [w // 2, h // 2],
                          "animacoes": dados}}, f, indent=1, ensure_ascii=False)
