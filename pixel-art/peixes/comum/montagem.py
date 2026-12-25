"""Grava os quadros em texto, a folha e o animacoes.json de um inimigo. Usado pelo montar.py de cada pasta."""
import json, os, sys
sys.dont_write_bytecode = True
ARTE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ARTE, "ferramentas"))
from pixels import png, folha, hx


def gravar(pasta, nome, quadros, tamanho, animacoes, colisor=None, ancora=None, arquivo=None):
    """Grava os quadros e a folha de um desenho e devolve os dados dele. Só grava na pasta.

    animacoes: (nome, quadros por segundo, repete, quantos quadros), na ordem da folha. ancora: o centro, se faltar.
    arquivo: começo do nome dos arquivos, quando não é o nome do desenho no jogo."""
    os.makedirs(f"{pasta}/quadros", exist_ok=True); arquivo = arquivo or nome; dados, n = {}, 0
    for anim, fps, repete, total in animacoes:
        for i in range(total):
            with open(f"{pasta}/quadros/{arquivo}-{anim}-{i}.txt", "w", encoding="utf-8", newline="\n") as f:
                f.write(quadros[n + i].texto(f"{arquivo}, {anim}-{i}")[0])
        dados[anim] = {"fps": fps, "repete": repete, "quadros": list(range(n, n + total))}; n += total
    assert n == len(quadros), (n, len(quadros))
    png(f"{pasta}/{arquivo}-folha.png", folha([[[hx(c) if c else None for c in l] for l in T.grade()] for T in quadros]))
    # "colisor_px" e "ancora_px" vêm antes de "animacoes": a leitura da Unity procura o fim do bloco em }}}.
    w, h = tamanho
    return {nome: {"quadro": [w, h], "escala": 2, **({"colisor_px": colisor} if colisor else {}),
                   "ancora_px": ancora or [w // 2, h // 2], "animacoes": dados}}


def salvar(pasta, dados):
    with open(f"{pasta}/animacoes.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(dados, f, indent=1, ensure_ascii=False)


def montar(pasta, nome, quadros, tamanho, colisor, animacoes, ancora=None):
    """Uma pasta com um desenho só."""
    salvar(pasta, gravar(pasta, nome, quadros, tamanho, animacoes, colisor, ancora))
