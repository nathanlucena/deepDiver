"""Gera as pranchas em previa/: antes-e-depois, cena-9x20, entrada-na-agua, agua-da-praia-e-andar-1 e pecas. Uso: python -X utf8 -B previa.py

Lê pecas/ (rode o praia.py antes), antes/, o mergulhador e o fundo do andar 1. Tudo ampliado em número inteiro.
"""
import importlib.util, unicodedata
from praia import *
import praia
sys.path[:0] = [os.path.join(ARTE, "protagonista")]
from gerar import texto, amplia, TINTA, PAINEL
SAIDA = f"{AQUI}/previa"; os.makedirs(SAIDA, exist_ok=True); OURO = cor4("#ffb84d")
SINAL = {"\u0301": "24", "\u0300": "42", "\u0302": "25", "\u0303": "36"}


def legenda(T, x, y, t, cor=TINTA, e=3):
    """texto() com acento e cedilha, desenhados em volta da letra 3x5."""
    for c in t.upper():
        b = unicodedata.normalize("NFD", c); texto(T, x, y, b[0] if b[0].isalnum() else " ", cor, e)
        for j, d in [(j - 3, int(d)) for j, d in enumerate(SINAL.get(b[1:], ""))] + ([(5, 2)] if b[1:] == "\u0327" else []):
            for i in range(3):
                if d >> (2 - i) & 1:
                    for k in range(e): T[y + j * e + k][x + i * e:x + i * e + e] = [cor] * e
        x += 4 * e


camera = lambda T, c: recorte(T, *(2 * v for v in c)); C16, C20 = MONTAGEM["camera_9x16"], MONTAGEM["camera_9x20"]
def cena_antiga(entrada=None): return cena(0, entrada, amplia(abrir(f"{AQUI}/antes/praia-cenario.png"), 2))


def antes_e_depois():
    E, m = 2, 24; w, h = 2 * C16[2] * E, 2 * C16[3] * E; T = tela(2 * w + 3 * m, h + 96, PAINEL)
    for i, (q, t) in enumerate(((cena_antiga(), "Antes  16 px por unidade"), (cena(), "Depois  32 px por unidade"))):
        x = m + i * (w + m); legenda(T, x, 34, t, OURO, 5); por(T, amplia(camera(q, C16), E), x, 72)
    png(f"{SAIDA}/antes-e-depois.png", T)


def cena_9x20():
    E, m = 2, 24; q = camera(cena(2.6), C20); T = tela(len(q[0]) * E + 2 * m, len(q) * E + 96, PAINEL)
    legenda(T, m, 34, "Praia em 9 por 20", OURO, 5); por(T, amplia(q, E), m, 72); png(f"{SAIDA}/cena-9x20.png", T)


def entrada_na_agua():
    """De pé e os sete quadros da entrada, na área perto da água."""
    R, E, m = (28, 262, 148, 98), 3, 14; w, h = 2 * R[2] * E, 2 * R[3] * E; T = tela(2 * w + 3 * m, 4 * (h + 38) + m, PAINEL)
    for i in range(8):
        q = cena(i * .1, None if i == 0 else i - 1); x, y = m + i % 2 * (w + m), m + i // 2 * (h + 38)
        legenda(T, x, y + 4, "0  de pé" if i == 0 else f"{i}  {ENTRA['nomes'][i - 1].replace('cabeca na agua', 'cabeça na água')}", OURO, 4); por(T, amplia(recorte(q, *(2 * v for v in R)), E), x, y + 32)
    png(f"{SAIDA}/entrada-na-agua.png", T)


def fase_do_andar_1():
    """O andar 1 montado pela prévia dos panoramas, só com o mergulhador."""
    s = importlib.util.spec_from_file_location("previa_panoramas", f"{ARTE}/panoramas/previa.py"); P = importlib.util.module_from_spec(s); s.loader.exec_module(P)
    P.CENAS[1] = [("mergulhador", "parado", 0, 60, 10, 1)]; return P.fase(1)


def agua_da_praia_e_andar_1():
    """A água da praia e a do andar 1 na mesma escala: precisam parecer o mesmo lugar."""
    E, m, h = 4, 24, 200; a = recorte(cenario(4.4), 184, 600, 176, h); F = fase_do_andar_1(); y = 326 - h
    b = recorte(F, 12, y, 328, h); T = tela((176 + 328) * E + 3 * m, h * E + 96, PAINEL)
    legenda(T, m, 34, "Praia debaixo da água", OURO, 5); por(T, amplia(a, E), m, 72); x = 2 * m + 176 * E
    legenda(T, x, 34, "Andar 1 da fase", OURO, 5); por(T, amplia(b, E), x, 72); png(f"{SAIDA}/agua-da-praia-e-andar-1.png", T)


def pecas():
    """As peças que se mexem, com os quadros lado a lado, e as paradas, sobre a cor do lugar delas."""
    E, m = 3, 20; ceu_, mar_, agua_ = cor4("#a0dbeb"), cor4("#3f9fd0"), cor4("#51aed8"); I = lambda n: abrir(f"{PECAS}/{n}.png")
    blocos = [("areia", 360, mar_), ("coqueiro", 120, ceu_), ("espuma", 184, mar_), ("nuvens-do-horizonte", 480, cor4("#c8f0f5")), ("nuvem-1", 56, cor4("#7cc4e0")), ("nuvem-2", 74, cor4("#8ecfe6")),
              ("nuvem-3", 78, ceu_), ("nuvem-4", 56, ceu_), ("ilha", 88, cor4("#d6f4f3")), ("capim-do-recife", 32, agua_), ("cardume-da-praia", 84, agua_), ("raio-fino", 56, cor4("#63bde0")), ("raio-largo", 72, cor4("#63bde0"))]
    lugares, x, y, alto = [], m, 54, 0
    for n, w, c in blocos:
        img = I(n); q = len(img[0]) // w
        if n == "espuma": q = 2
        larg = q * (w + 2) * E
        if x + larg > 1900: x, y, alto = m, y + alto + 44, 0
        lugares.append((n, w, c, img, q, x, y)); x += larg + 22; alto = max(alto, len(img) * E)
    T = tela(1920, y + alto + 24, PAINEL)
    for n, w, c, img, q, x, y in lugares:
        legenda(T, x, y - 22, n.replace("-", " "), TINTA, 2)
        for i in range(q): f = tela(w, len(img), c); por(f, recorte(img, i * w, 0, w, len(img)), 0, 0); por(T, amplia(f, E), x + i * (w + 2) * E, y)
    png(f"{SAIDA}/pecas.png", T)


if __name__ == "__main__":
    antes_e_depois(); cena_9x20(); entrada_na_agua(); agua_da_praia_e_andar_1(); pecas()
