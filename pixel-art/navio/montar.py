"""Gera o navio, o baú e as folhas de surgir e de brilho em pecas/, e as grades em quadros/. Uso: python -X utf8 -B montar.py

O desenho fica em navio.py e bau.py, a 32 px por unidade. O navio.json continua em px do jogo (16 por unidade), que é
o que o MontarNavio.cs lê. No fim roda o conferir.py. A arte antiga, a 16 px por unidade, está em antes/.
"""
import json, os, sys
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); ARTE = os.path.dirname(AQUI)
sys.path[:0] = [AQUI, os.path.join(ARTE, "ferramentas"), os.path.join(ARTE, "icones")]
from pixels import png, folha, hx
from tela import BAYER, misturar
import bau, navio

PECAS, QUADROS = f"{AQUI}/pecas", f"{AQUI}/quadros"
MARINHO, ESCURECE = hx("#101e46"), .40                                # o navio escurece 40%, como o piso do andar; o baú, não
VULTO, FIO = hx("#0a1634"), hx("#2f5590")                             # o vulto e a luz fria na borda de cima, que o separa da água
SURGE = [(4, 0), (8, 0), (12, 0), (16, 0), (16, 4), (16, 8), (16, 12), (16, 16)]      # em dezesseis avos: (vulto, navio)
DADOS = {"navio": {"tamanho": [96, 46], "x_na_fase": 8, "base_no_chao": 0, "ordem": "atrás da personagem, na frente do fundo", "surgir": {"quadro": [96, 46], "quadros": 8, "fps": 3, "repete": False, "ja_escurecido": True}},
         "bau": {"tamanho": [20, 17], "x_na_fase": 130, "brilho": {"quadro": [26, 23], "canto_do_bau_no_quadro": [3, 6], "fps": 10, "repete": True, "quadros": [0] * 6 + [1, 2, 3, 4, 5, 6, 7]}}}

imagem = lambda T: [[c and hx(c) for c in l] for l in T.grade()]


def escurecido(N):
    """O navio como aparece no jogo. A areia escurece pela conta do piso (multiplica), para as duas não se separarem."""
    t = [1 + (MARINHO[i] / 255 - 1) * ESCURECE for i in range(3)]; areia = {hx(c) for c in navio.AREIA[2:]}
    return [[tuple(round(c[i] * t[i]) for i in range(3)) + (255,) if c in areia else d for c, d in zip(l, m)] for l, m in zip(N, misturar(N, MARINHO, ESCURECE))]


def surgindo(N):
    """Do vulto ao navio, em pontilhado. Os dois crescem do meio do casco para as pontas."""
    E = escurecido(N); h, w = len(N), len(N[0])
    vazio = lambda x, y: not (0 <= x < w and 0 <= y < h and N[y][x])
    longe = lambda x, y: min(1, (((x - 92) / 100) ** 2 + ((y - 66) / 70) ** 2) ** .5)
    def quadro(v, n):
        aparece = lambda k, x, y: (BAYER[y % 4][x % 4] + .5) / 16 < k / 16 * 1.5 - .5 * longe(x, y) if 0 < k < 16 else k == 16
        fio = lambda x, y: vazio(x, y - 1) or vazio(x - 1, y) and vazio(x - 1, y - 1)
        return [[None if not c else E[y][x] if aparece(n, x, y) else (FIO if fio(x, y) else VULTO) if aparece(v, x, y) else None for x, c in enumerate(l)] for y, l in enumerate(N)]
    return [quadro(*q) for q in SURGE]


def montar():
    for p in (PECAS, QUADROS): os.makedirs(p, exist_ok=True)
    N, B, R = navio.navio(), bau.bau(), bau.brilho(); img = imagem(N)
    png(f"{PECAS}/navio.png", img); png(f"{PECAS}/navio-surgindo-folha.png", folha(surgindo(img)))
    png(f"{PECAS}/bau.png", imagem(B)); png(f"{PECAS}/bau-brilho-folha.png", folha([imagem(q) for q in R]))
    for nome, T in [("navio", N), ("bau", B)] + [(f"bau-brilho-{i}", q) for i, q in enumerate(R)]:
        with open(f"{QUADROS}/{nome}.txt", "w", encoding="utf-8", newline="\n") as f: f.write(T.texto(nome.replace("-", " "))[0])
    with open(f"{PECAS}/navio.json", "w", encoding="utf-8", newline="\n") as f: json.dump(DADOS, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    montar()
    import conferir
    sys.exit(conferir.conferir())
