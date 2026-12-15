"""Leitura das grades de texto e escrita de PNG, sem dependências."""
import os, struct, zlib

ARTE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))        # pasta pixel-art
ASSETS = os.path.join(os.path.dirname(ARTE), "Assets")

def pasta(*partes):
    """Pasta de saída dentro de Assets, criada se faltar."""
    p = os.path.join(ASSETS, *partes); os.makedirs(p, exist_ok=True); return p

def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)

def ler(caminho):
    pal, grade, modo = {}, [], None
    for l in open(caminho, encoding="utf-8"):
        l = l.rstrip("\n")
        if l == "paleta:": modo = "p"
        elif l == "grade:": modo = "g"
        elif modo == "p" and l: pal[l[0]] = None if "transparente" in l else hx(l.split()[2])
        elif modo == "g" and l: grade.append(l)
    assert len({len(l) for l in grade}) == 1, caminho
    return pal, grade

def cores(pal, grade): return [[pal[c] for c in l] for l in grade]

def png(caminho, img, escala=1, fundo=None):
    vazio = fundo or (0, 0, 0, 0)
    raw = b"".join((b"\0" + b"".join(bytes(p or vazio) * escala for p in r)) * escala for r in img)
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    w, h = len(img[0]) * escala, len(img) * escala
    with open(caminho, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                + ch(b"IDAT", zlib.compress(raw, 9)) + ch(b"IEND", b""))

def folha(quadros):
    """Junta quadros do mesmo tamanho numa faixa horizontal."""
    return [sum((q[y] for q in quadros), []) for y in range(len(quadros[0]))]
