"""Menu com o botão Loja, painel de som e derrota da descida infinita (DIVE-86). Peças novas e medidas em pecas/menu-s12/
(menu-s12.json) e amostras em amostras-s12/.

Usa o sistema das outras telas (loja.py e o que ele importa) e as peças de volume do menu (design/menu/pecas, só leitura).
Diferente dos outros scripts, não grava de novo as peças das outras telas: elas são só montadas na memória.
Uso: python -X utf8 -B menu_e_derrota.py
"""
import pecas as _kit
_png = _kit.png
def _so_na_memoria(): _kit.desenhar(); return _kit.medidas()
_kit.png = lambda *a, **k: None; _kit.gravar = _so_na_memoria            # o guardar() e o telas.json não tocam no disco
from loja import *
from base import FONTE
from telas import CENAS

PS, SAIDA = os.path.join(PECAS, "menu-s12"), os.path.join(TELAS, "amostras-s12")
NOVAS_PECAS = []
def nova(n, T, borda=None):
    """Peça desta tela: guarda na memória e grava em pecas/menu-s12."""
    PECA[f"s12/{n}"] = T; NOVAS_PECAS.append(n); borda and P9.__setitem__(f"s12/{n}", borda); _png(f"{PS}/{n}.png", T)

# ---- letras que faltavam: S e A nos títulos, L, j, N e ! nos botões (mesmo traço)
A_, S_ = BOTAO["A"], g(".#####. ####### ##...## ##..... ######. .###### .....## ##...## ####### .#####.")
TITULO.update({c: meio([[False] * len(l[0])] + l) for c, l in {"A": A_, "S": S_}.items()})
BOTAO.update({"L": g("##.... ##.... ##.... ##.... ##.... ##.... ##.... ##.... ###### ######"),
              "j": g("...## ...## ..... ...## ...## ...## ...## ...## ...## ...## ##.## ##### .###."),
              "N": g("##...## ###..## ###..## ####.## ##.#.## ##.#### ##..### ##..### ##...## ##...##"), "!": g(NOVAS["!"])})

# ---- peças do menu que já estão no jogo (só leitura)
DO_MENU = {"logo-a": None, "jogar": None, "trilho": 2, "cheia": 1, "punho-normal": None, "punho-arrastado": None, "efeitos": None, "ambiente": None,
           "som-efeitos": None, "som-ambiente": None, "som-efeitos-mudo": None, "som-ambiente-mudo": None}
VOL = json.load(open(f"{DESIGN}/menu/pecas/menu.json", encoding="utf-8"))
def tam_(n): return [len(PECA[n][0]), len(PECA[n])]

MUDO_X = "#ffb3b8"                                                      # coral luz da paleta
def pecas_novas():
    os.makedirs(PS, exist_ok=True); os.makedirs(SAIDA, exist_ok=True)
    for n, b in DO_MENU.items():
        PECA[n] = abrir_com_alfa(f"{DESIGN}/menu/pecas/{n}.png"); b and P9.__setitem__(n, b)
    nova("texto-loja-claro", escrever("botao", "Loja", "branco"))
    # tudo mudo, no botão azul do menu: o som-efeitos-mudo é cinza e vermelho e não chegava a 3:1 no azul
    claro = {hx("#ff7a5c"): hx(MUDO_X), hx("#8fa3b8"): hx(COR["branco"]), hx("#6f7aa3"): hx(COR["apagado"])}
    nova("som-mudo", [[c and claro.get(c, c) for c in l] for l in PECA["som-efeitos-mudo"]])
    nova("titulo-som", escrever("titulo", "Som", "creme"))
    nova("frase-chegou", escrever("pequena", "Você chegou ao", "branco"))
    nova("palavra-andar", escrever("titulo", "Andar", "creme"))
    nova("rotulo-recorde", escrever("pequena", "Recorde: andar", "ciano"))
    nova("selo", feita(12, 18, lambda T: placa(T, 0, 0, 12, 18, "ouro", "luz", "ouroSombra")), 3)
    nova("texto-novo-recorde", escrever("botao", "Novo recorde!", "k"))
    nova("rotulo-guardadas", escrever("pequena", "Guardadas no baú", "ciano"))
    nova("rotulo-perdidas", escrever("pequena", "Perdidas", "ciano"))

# ---- medidas em px de arte (1 px = 2 dp)
def no_meio(n, x, w): return x + (w - tam_(n)[0]) // 2
def medir():
    """Plano, só int e int[]. menu_: do canto do bloco, com 180 px de largura. audio_ e derrota_: do canto do painel."""
    u = {}
    # menu: logo, Jogar, e na fileira de baixo Loja e o botão de som, com a largura do Jogar
    jx, jw = 28, 124; jy = 70 + 12; ly = jy + 32 + 8; som = 28; lw = jw - som - 6
    u.update(menu_largura=180, menu_altura=ly + 28, menu_base_abaixo_do_centro=VOL["base_do_bloco_abaixo_do_centro_da_tela"], menu_logo_xywh=[30, 0, *tam_("logo-a")],
             menu_jogar_xywh=[jx, jy, jw, 32], menu_jogar_toque=[jx, jy - 2, jw, 36], menu_jogar_texto_xy=[no_meio("jogar", jx, jw), jy + 10],
             menu_loja_xywh=[jx, ly, lw, 28], menu_loja_toque=[jx, ly - 2, lw + 2, 32], menu_loja_texto_xy=[no_meio("s12/texto-loja-claro", jx, lw), ly + 8],
             menu_som_xywh=[jx + lw + 6, ly, som, 28], menu_som_toque=[jx + lw + 4, ly - 2, som + 4, 32], menu_som_icone_xy=[jx + lw + 6 + 6, ly + 6], menu_pressionado_desce=1)
    # som: cabeçalho da loja e uma linha por volume, direto no painel (na placa escura da loja o trilho vazio sumia)
    y0, alt, entre = 35, 40, 4
    u.update(audio_largura=LL, audio_altura=y0 + 2 * alt + entre + 7, audio_voltar_xywh=VOLTAR, audio_voltar_toque=VOLTAR_TOQUE, audio_titulo_xy=TITULO_XY, audio_linha_xywh=[6, y0, 152, alt], audio_entre=entre, audio_divisa_xywh=[6, y0 + alt + 1, 152, 1],
             audio_icone_xy=[8, 12], audio_rotulo_xy=[31, 6], audio_numero_direita=145, audio_numero_y=6, audio_trilho_xywh=[31, 22, 114, 8], audio_volume_toque=[26, 2, 124, 36],
             audio_cheia_dentro=1, audio_punho_margem=4, audio_passo=VOL["volume"]["passo"], audio_pressionado_desce=1)
    # derrota: o painel de 148 px, com o selo por cima da borda de cima
    b, meia, sw = 108, (L - 2 * PAD - 6) // 2, tam_("s12/texto-novo-recorde")[0] + 16
    u.update(derrota_largura=L, derrota_altura=b + 32 + 6 + 28 + PAD, derrota_selo_xywh=[(L - sw) // 2, -9, sw, 18], derrota_selo_texto_xy=[(L - sw) // 2 + 8, -5],
             derrota_frase_xy=[no_meio("s12/frase-chegou", 0, L), 11],
             derrota_andar_y=27, derrota_andar_numero_y=24, derrota_andar_entre=8, derrota_recorde_y=48, derrota_recorde_numero_y=49, derrota_recorde_entre=4,
             derrota_guardadas_xy=[PAD, 67], derrota_guardadas_perola_y=64, derrota_guardadas_numero_y=67, derrota_divisa_xywh=[PAD, 82, L - 2 * PAD, 1],
             derrota_perdidas_xy=[PAD, 88], derrota_perdidas_perola_y=85, derrota_perdidas_numero_y=88, derrota_numero_direita=L - PAD, derrota_perola_ate_o_numero=3,
             derrota_recomecar_xywh=[PAD, b, L - 2 * PAD, 32], derrota_recomecar_toque=[PAD, b, L - 2 * PAD, 34], derrota_recomecar_texto_xy=[no_meio("texto-recomecar-escuro", 0, L), b + 10],
             derrota_loja_xywh=[PAD, b + 38, meia, 28], derrota_loja_toque=[PAD, b + 36, meia + 1, 32], derrota_loja_texto_xy=[no_meio("s12/texto-loja-claro", PAD, meia), b + 46],
             derrota_menu_xywh=[PAD + meia + 6, b + 38, meia, 28], derrota_menu_toque=[PAD + meia + 5, b + 36, meia + 1, 32], derrota_menu_texto_xy=[no_meio("texto-menu-claro", PAD + meia + 6, meia), b + 46],
             derrota_pressionado_desce=1, derrota_limite_andar=999, derrota_limite_perolas=9999,
             entre_algarismos_20=2, entre_algarismos_10=1, entre_algarismos_7=1)
    return u

# ---- montagem, só com as peças e as medidas, como o montador da Unity vai fazer
def botao_(P, nome_, ap, xywh, conteudo, xy, desce): fatias(P, f"{nome_}-{'pressionado' if ap else 'normal'}", *xywh); por(P, PECA[conteudo], xy[0], xy[1] + (desce if ap else 0))
def numero_20(t, cor):
    T = tela(sum(len(FONTE[20][c][0]) for c in t) + 2 * (len(t) - 1), 20); x = 0
    for c in t:
        for j, l in enumerate(FONTE[20][c]):
            for i, p in enumerate(l):
                if p: ret(T, x + i, j, 1, 1, cor)
        x += len(FONTE[20][c][0]) + 2
    return T
def numero_7(t, cor):
    """As células de 5x7 da folha numeros-7px, tingidas."""
    T = tela(len(t) * 5 - 1, 7)
    for k, c in enumerate(t):
        i = VOL["numeros"]["ordem"].index(c); por(T, [[p and hx(COR.get(cor, cor)) for p in l[i * 5:i * 5 + 5]] for l in NUM7], k * 5, 0)
    return T
NUM7 = abrir_com_alfa(f"{DESIGN}/menu/pecas/numeros-7px.png")

def bloco_menu(U, ap=None, mudo=False):
    T = tela(180, U["menu_altura"]); d = U["menu_pressionado_desce"]; x, y, *_ = U["menu_logo_xywh"]; por(T, PECA["logo-a"], x, y)
    botao_(T, "botao", ap == "jogar", U["menu_jogar_xywh"], "jogar", U["menu_jogar_texto_xy"], d)
    botao_(T, "botao-azul", ap == "loja", U["menu_loja_xywh"], "s12/texto-loja-claro", U["menu_loja_texto_xy"], d)
    botao_(T, "botao-azul", ap == "som", U["menu_som_xywh"], "s12/som-mudo" if mudo else "som-efeitos", U["menu_som_icone_xy"], d); return T
VOLUMES = ("efeitos", "ambiente")
def punho_x(U, v): x, _, w, _ = U["audio_trilho_xywh"]; m = U["audio_punho_margem"]; return x + m + int((w - 2 * m) * v / 100 + .5)
def painel_som(U, valores=(80, 35), arrasta=None, voltar=False):
    P = tela(U["audio_largura"], U["audio_altura"]); fatias(P, "painel", 0, 0, len(P[0]), len(P))
    por(P, PECA["loja/voltar-" + ("pressionado" if voltar else "normal")], *U["audio_voltar_xywh"][:2]); por(P, PECA["s12/titulo-som"], *U["audio_titulo_xy"])
    lx, ly, lw, lh = U["audio_linha_xywh"]; x, y, w, h = U["audio_divisa_xywh"]; ret(P, x, y, w, h, "painelLuz")
    for i, (n, v) in enumerate(zip(VOLUMES, valores)):
        T = tela(lw, lh); puxa = arrasta == i
        por(T, PECA[f"som-{n}" + ("-mudo" if v == 0 else "")], *U["audio_icone_xy"]); por(T, PECA[n], *U["audio_rotulo_xy"])
        N = numero_7(f"{v}%", "creme" if puxa else "ciano"); por(T, N, U["audio_numero_direita"] - len(N[0]), U["audio_numero_y"])
        x, y, w, h = U["audio_trilho_xywh"]; fatias(T, "trilho", x, y, w, h); m = punho_x(U, v); d = U["audio_cheia_dentro"]
        if v: fatias(T, "cheia", x + d, y + d, m - x - d, h - 2 * d)
        K = PECA["punho-arrastado" if puxa else "punho-normal"]; por(T, K, m - len(K[0]) // 2, y + h // 2 - len(K) // 2); por(P, T, lx, ly + i * (lh + U["audio_entre"]))
    return P
def grupo(P, I, yi, N, yn, entre):
    """Palavra e número centrados juntos na largura do painel. Devolve onde começa e onde termina."""
    w = len(I[0]) + entre + len(N[0]); x = (len(P[0]) - w) // 2; por(P, I, x, yi); por(P, N, x + len(I[0]) + entre, yn); return x, x + w
SOBRA = 9                                                                # o selo passa da borda de cima do painel
def partes_da_derrota(andar, recorde, guardadas, perdidas):
    return numero_20(str(min(andar, 999)), "creme"), numero_7(str(min(recorde, 999)), "creme"), numero(str(min(guardadas, 9999)), "creme"), numero(str(min(perdidas, 9999)), "branco")
def painel_derrota(U, andar, recorde, guardadas, perdidas, novo=False, ap=None):
    """Imagem com SOBRA px a mais em cima, para o selo."""
    P = tela(U["derrota_largura"], U["derrota_altura"]); fatias(P, "painel", 0, 0, len(P[0]), len(P)); d = U["derrota_pressionado_desce"]
    A, R, G, Q = partes_da_derrota(andar, recorde, guardadas, perdidas); por(P, PECA["s12/frase-chegou"], *U["derrota_frase_xy"])
    grupo(P, PECA["s12/palavra-andar"], U["derrota_andar_y"], A, U["derrota_andar_numero_y"], U["derrota_andar_entre"])
    grupo(P, PECA["s12/rotulo-recorde"], U["derrota_recorde_y"], R, U["derrota_recorde_numero_y"], U["derrota_recorde_entre"])
    for c, N, perola in (("guardadas", G, "perola"), ("perdidas", Q, "loja/perola-apagada")):
        por(P, PECA[f"s12/rotulo-{c}"], *U[f"derrota_{c}_xy"]); x = U["derrota_numero_direita"] - len(N[0]); por(P, N, x, U[f"derrota_{c}_numero_y"])
        por(P, PECA[perola], x - U["derrota_perola_ate_o_numero"] - 16, U[f"derrota_{c}_perola_y"])
    x, y, w, h = U["derrota_divisa_xywh"]; ret(P, x, y, w, h, "painelLuz")
    botao_(P, "botao", ap == "recomecar", U["derrota_recomecar_xywh"], "texto-recomecar-escuro", U["derrota_recomecar_texto_xy"], d)
    botao_(P, "botao-azul", ap == "loja", U["derrota_loja_xywh"], "s12/texto-loja-claro", U["derrota_loja_texto_xy"], d)
    botao_(P, "botao-azul", ap == "menu", U["derrota_menu_xywh"], "texto-menu-claro", U["derrota_menu_texto_xy"], d)
    T = tela(len(P[0]), SOBRA) + P
    if novo: x, y, w, h = U["derrota_selo_xywh"]; fatias(T, "s12/selo", x, y + SOBRA, w, h); x, y = U["derrota_selo_texto_xy"]; por(T, PECA["s12/texto-novo-recorde"], x, y + SOBRA)
    return T

# ---- lugar de cada bloco na tela: x e y do canto
def lugar(U, qual, p):
    H = ALTURA[p]
    if qual == "menu": return 0, H // 2 + U["menu_base_abaixo_do_centro"] - U["menu_altura"]
    if qual == "audio": return (180 - LL) // 2, SEGURO + (H - SEGURO - BASE[p] - U["audio_altura"]) // 2
    return (180 - L) // 2, H // 2 - U["derrota_altura"] // 2
VEU = hx(COR["veu"])[:3] + (round(255 * M["veu"]["opacidade"]),)
def praia_(p):
    if p not in PRAIAS: PRAIAS[p] = praia(p)
    return PRAIAS[p]
def tela_menu(U, p, **k): T = tela(180, ALTURA[p]); por(T, bloco_menu(U, **k), *lugar(U, "menu", p)); return juntar(praia_(p), T)
def tela_som(U, p, **k): T = [[VEU] * 180 for _ in range(ALTURA[p])]; por(T, painel_som(U, **k), *lugar(U, "audio", p)); return juntar(praia_(p), T)
CENAS["derrota"][3] = [i for i in CENAS["derrota"][3] if i[0][0] != "morto"]      # a Topete saiu do jogo: entra o mergulhador
FUNDOS = {}
def fundo_da_derrota(p):
    if p not in FUNDOS:
        F = [l[:] for l in cena_cheia("derrota", p)]; w, h, H = CAMERA[p]; I = recorte(abrir_com_alfa(f"{JOGO}/mergulhador.png"), 22 % 6 * 120, 22 // 6 * 88, 120, 88)
        e = 1080 / w / 2; cx, cy = 62, (h - 320) // 2 + TOPO[3] + LIVRE[3] - 18; x0, y0 = round((cx - 30) * 2 * e), round((cy - 22) * 2 * e)
        for y in range(int(88 * e)):
            for x in range(int(120 * e)):
                c = I[min(87, int(y / e))][min(119, int(x / e))]
                if c and 0 <= y0 + y < H and 0 <= x0 + x < 1080: F[y0 + y][x0 + x] = c[:3] + (255,)
        FUNDOS[p] = F
    return FUNDOS[p]
def tela_derrota(U, p, andar, recorde, guardadas, perdidas, **k):
    H = ALTURA[p]; T = tela(180, H); por(T, hud("A", vidas=0, peixes=0, perolas=perdidas), 0, SEGURO); x, y, *_ = MED["A"]["pausa"]; por(T, PECA["pausa-normal"], x, SEGURO + y)
    T = [[(tuple(round(c[k_] + (VEU[k_] - c[k_]) * VEU[3] / 255) for k_ in range(3)) + (255,)) if c else VEU for c in l] for l in T]
    x, y = lugar(U, "derrota", p); por(T, painel_derrota(U, andar, recorde, guardadas, perdidas, **k), x, y - SOBRA); return juntar(fundo_da_derrota(p), T)

# ---- amostras
COM_RECORDE, SEM_RECORDE, ZERO, MAXIMO = ((37, 37, 148, 12), dict(novo=True)), ((14, 37, 46, 9), {}), ((2, 37, 0, 0), {}), ((222, 222, 2222, 2222), dict(novo=True))      # o 2 é o algarismo mais largo
def salvar(n, T): assert_reto(T); _png(f"{SAIDA}/{n}.png", T); print(n, f"{len(T[0])}x{len(T)}")
def amostras(U):
    salvar("menu-9x16", tela_menu(U, "9x16")); salvar("menu-20x9", tela_menu(U, "9x20")); salvar("menu-loja-apertado-9x16", tela_menu(U, "9x16", ap="loja"))
    salvar("audio-9x16", tela_som(U, "9x16")); salvar("audio-20x9", tela_som(U, "9x20"))
    for n, (a, k), p in (("recorde-novo-9x16", COM_RECORDE, "9x16"), ("recorde-novo-20x9", COM_RECORDE, "9x20"), ("sem-recorde-9x16", SEM_RECORDE, "9x16"), ("zero-perolas-9x16", ZERO, "9x16"), ("numeros-maximos-9x16", MAXIMO, "9x16")):
        salvar(f"derrota-{n}", tela_derrota(U, p, *a, **k))
    # estados, ampliados 4 vezes
    ceu = [l[:] for l in recorte(praia_("9x16"), 0, 0, 1080, 1920)]; P = tela(3 * 744 + 24, 1920, FUNDO); y0 = lugar(U, "menu", "9x16")[1]
    for i, (rot, k) in enumerate((("JOGAR PRESSIONADO", dict(ap="jogar")), ("LOJA PRESSIONADA", dict(ap="loja")), ("SOM PRESSIONADO, TUDO MUDO", dict(ap="som", mudo=True)))):
        T = [l[::6] for l in ceu[(y0 + 74) * 6:(y0 + U["menu_altura"] + 6) * 6:6]]; por(T, bloco_menu(U, **k)[74:], 0, 0); texto(P, 24 + i * 744, 30, rot, TINTA, 5); por(P, amplia(T, 4), 24 + i * 744, 70)
    for i, (rot, k) in enumerate((("ARRASTANDO EFEITOS, AMBIENTE EM 0", dict(valores=(65, 0), arrasta=0)), ("EFEITOS EM 0, AMBIENTE EM 100", dict(valores=(0, 100))), ("VOLTAR PRESSIONADO", dict(valores=(5, 95), voltar=True)))):
        texto(P, 24 + i * 744, 470, rot, TINTA, 5); por(P, amplia(painel_som(U, **k), 4), 24 + i * 744, 510)
    for i, (rot, (a, k), ap) in enumerate((("RECOMEÇAR PRESSIONADO", COM_RECORDE, "recomecar"), ("LOJA PRESSIONADA", SEM_RECORDE, "loja"), ("MENU PRESSIONADO, 999 E 9999", ((999, 999, 9999, 9999), dict(novo=True)), "menu"))):
        texto(P, 24 + i * 744, 1080, rot, TINTA, 5); por(P, amplia(painel_derrota(U, *a, ap=ap, **k), 4), 24 + i * 744, 1120)
    salvar("estados", P)
    P = tela(6 * 564 + 24, 1296, FUNDO)                                  # área segura e alvos de toque, na metade do tamanho
    for i, (rot, q, f) in enumerate((("MENU", "menu", lambda p: tela_menu(U, p)), ("SOM", "audio", lambda p: tela_som(U, p)), ("DERROTA", "derrota", lambda p: tela_derrota(U, p, *COM_RECORDE[0], novo=True)))):
        for j, p in enumerate(ALTURA):
            x = 24 + (i * 2 + j) * 564; texto(P, x, 30, f"{rot}, {'9:16' if j == 0 else '20:9'}", TINTA, 5)
            por(P, metade(toques(recorte_da_camera(f(p), base=BASE[p] * 6), alvos_de(U, q, p))), x, 72)
    salvar("area-segura", P)

# ---- conferência
def alvos_de(U, qual, p):
    x0, y0 = lugar(U, qual, p)
    if qual == "audio":
        lx, ly, _, lh = U["audio_linha_xywh"]; x, y, w, h = U["audio_volume_toque"]; r = [U["audio_voltar_toque"]] + [[lx + x, ly + y + i * (lh + U["audio_entre"]), w, h] for i in (0, 1)]
    else: r = [v for k, v in U.items() if k.startswith(qual) and k.endswith("_toque")]
    return [[x0 + a, y0 + b, c, d] for a, b, c, d in r]
def cx(x, y, w, h): return x, y, x + w, y + h
def conferir(U):
    falhas = []; n_ok = [0]
    def ok(nome_, v, extra=""): n_ok.__setitem__(0, n_ok[0] + 1); v or falhas.append(nome_); print("ok   " if v else "FALHA", nome_, extra)
    def soltas(nome_, partes, area, f=2):
        ns = list(partes); bate = [(a, b) for i, a in enumerate(ns) for b in ns[i + 1:] if not separadas(partes[a], partes[b], f)]
        fora = [a for a, q in partes.items() if q[0] < area[0] or q[1] < area[1] or q[2] > area[2] or q[3] > area[3]]
        ok(f"{nome_}: nada encosta ({f} px ou mais) nem sai", not bate and not fora, f"{bate or ''}{fora or ''}")
    ok("medidas só com int e int[]", all(type(v) is int or (type(v) is list and all(type(i) is int for i in v)) for v in U.values()), f"{len(U)} campos")
    soltas("menu", {"logo": cx(*U["menu_logo_xywh"]), **{n: cx(*U[f"menu_{n}_xywh"]) for n in ("jogar", "loja", "som")}}, (8, 0, 172, U["menu_altura"]))
    def dentro(n, peca, xy, xywh): a, b = caixa(PECA[peca], *xy), cx(*xywh); ok(f"{n}: conteúdo dentro do botão, com folga de 4 px", a[0] >= b[0] + 4 and a[2] <= b[2] - 4 and a[1] >= b[1] + 4 and a[3] + 1 <= b[3] - 3, f"{a} em {b}")
    for n, peca, xy, r in (("menu, Jogar", "jogar", "menu_jogar_texto_xy", "menu_jogar_xywh"), ("menu, Loja", "s12/texto-loja-claro", "menu_loja_texto_xy", "menu_loja_xywh"), ("menu, som", "som-efeitos", "menu_som_icone_xy", "menu_som_xywh"),
                           ("derrota, Recomeçar", "texto-recomecar-escuro", "derrota_recomecar_texto_xy", "derrota_recomecar_xywh"), ("derrota, Loja", "s12/texto-loja-claro", "derrota_loja_texto_xy", "derrota_loja_xywh"),
                           ("derrota, Menu", "texto-menu-claro", "derrota_menu_texto_xy", "derrota_menu_xywh")): dentro(n, peca, U[xy], U[r])
    lw, lh = U["audio_linha_xywh"][2:]
    for n in VOLUMES:
        for v in (0, 5, 100):
            for est in ("normal", "arrastado"):
                K = PECA[f"punho-{est}"]; x, y, w, h = U["audio_trilho_xywh"]; m = punho_x(U, v); N = numero_7(f"{v}%", "ciano"); nx = U["audio_numero_direita"] - len(N[0])
                soltas(f"som, {n} em {v}%, punho {est}", {"ícone": caixa(PECA[f"som-{n}"], *U["audio_icone_xy"]), "rótulo": caixa(PECA[n], *U["audio_rotulo_xy"]), "número": (nx, U["audio_numero_y"], nx + len(N[0]), U["audio_numero_y"] + 7),
                       "trilho e punho": (min(x, m - len(K[0]) // 2), y + h // 2 - len(K) // 2, max(x + w, m + len(K[0]) // 2), y + h // 2 + len(K) // 2)}, (3, 3, lw - 3, lh - 3))
    fim = U["audio_linha_xywh"][1] + 2 * lh + U["audio_entre"]; ok("som: as duas linhas cabem no painel", fim <= U["audio_altura"] - 4, f"até {fim} de {U['audio_altura']}")
    t = caixa(PECA["s12/titulo-som"], *U["audio_titulo_xy"]); ok("som: título não encosta no voltar nem nas linhas", t[0] >= cx(*U["audio_voltar_xywh"])[2] + 4 and t[3] <= U["audio_linha_xywh"][1] - 2)
    for a, r_, gu, pe in ((37, 37, 148, 12), (1, 1, 0, 0), (222, 222, 2222, 2222), (999, 999, 9999, 9999), (1000, 5000, 12345, 99999)):
        A, R, G, Q = partes_da_derrota(a, r_, gu, pe); Z = tela(L, U["derrota_altura"]); q = {"selo": cx(*U["derrota_selo_xywh"]), "frase": caixa(PECA["s12/frase-chegou"], *U["derrota_frase_xy"])}
        x1, x2 = grupo(Z, PECA["s12/palavra-andar"], 0, A, 0, U["derrota_andar_entre"]); q["andar"] = (x1, U["derrota_andar_numero_y"], x2, U["derrota_andar_numero_y"] + 20)
        x1, x2 = grupo(Z, PECA["s12/rotulo-recorde"], 0, R, 0, U["derrota_recorde_entre"]); q["recorde"] = (x1, U["derrota_recorde_y"] + 1, x2, U["derrota_recorde_y"] + 8)
        for c, N in (("guardadas", G), ("perdidas", Q)):
            q[c] = caixa(PECA[f"s12/rotulo-{c}"], *U[f"derrota_{c}_xy"]); x = U["derrota_numero_direita"] - len(N[0]); q[f"número {c}"] = (x, U[f"derrota_{c}_numero_y"], x + len(N[0]), U[f"derrota_{c}_numero_y"] + 10)
            q[f"pérola {c}"] = caixa(PECA["perola"], x - U["derrota_perola_ate_o_numero"] - 16, U[f"derrota_{c}_perola_y"])
        q["divisa"] = cx(*U["derrota_divisa_xywh"]); q.update({n: cx(*U[f"derrota_{n}_xywh"]) for n in ("recomecar", "loja", "menu")})
        soltas(f"derrota com andar {a}, recorde {r_}, {gu} e {pe} pérolas", q, (PAD, -SOBRA, L - PAD, U["derrota_altura"] - PAD))
    s, t = cx(*U["derrota_selo_xywh"]), caixa(PECA["s12/texto-novo-recorde"], *U["derrota_selo_texto_xy"]); ok("texto do selo dentro do selo", t[0] >= s[0] + 4 and t[2] <= s[2] - 4 and t[1] >= s[1] + 3 and t[3] <= s[3] - 3, f"{t} em {s}")
    for p, H in ALTURA.items():
        prop = "9:16" if p == "9x16" else "20:9"
        for q, teto in (("menu", SEGURO), ("audio", SEGURO), ("derrota", SEGURO + MED["altura"])):
            y = lugar(U, q, p)[1] - (SOBRA if q == "derrota" else 0); fim = lugar(U, q, p)[1] + U[f"{q}_altura"]
            ok(f"{q} em {prop}: na área segura" + (" e abaixo do HUD, com o selo" if q == "derrota" else ""), y >= teto and fim <= H - BASE[p], f"de {y} a {fim}, livre de {teto} a {H - BASE[p]}")
            A = alvos_de(U, q, p); ok(f"{q} em {prop}: alvos de 48 dp ou mais", all(min(a[2:]) >= 24 for a in A), ", ".join(f"{a[2] * 2}x{a[3] * 2}" for a in A) + " dp")
            ok(f"{q} em {prop}: alvos sem sobreposição e dentro da tela", all(separadas(cx(*a), cx(*b), 0) for i, a in enumerate(A) for b in A[i + 1:]) and all(a[0] >= 0 and a[0] + a[2] <= 180 for a in A))
    print("contrastes:"); fl = "painel"
    for n, a, b, m in (("texto do Jogar e do Recomeçar no laranja", "k", "laranja", 4.5), ("Loja e Menu no azul", "branco", "azul", 4.5), ("alto-falante no azul", "branco", "azul", 3), ("X do mudo no azul", MUDO_X, "azul", 3), ("X do mudo no contorno dele", MUDO_X, "k", 3), ("ícone cinza em 0% no painel", "apagado", "painel", 3),
                       ("título no painel", "creme", "painel", 4.5), ("rótulo do volume no painel", "branco", fl, 4.5), ("porcentagem no painel", "ciano", fl, 4.5), ("porcentagem arrastando", "creme", fl, 4.5), ("parte cheia no trilho", "laranja", "fundoTrilho", 3), ("punho no painel", "branco", fl, 3),
                       ("frase no painel", "branco", "painel", 4.5), ("andar no painel", "creme", "painel", 4.5), ("rótulos em ciano no painel", "ciano", "painel", 4.5), ("número das perdidas no painel", "branco", "painel", 4.5),
                       ("pérola apagada no painel", "apagado", "painel", 3), ("texto do selo", "k", "ouro", 4.5), ("selo contra o painel", "ouro", "painel", 3)):
        v = contraste(a, b); ok(f"  {v:4.1f}:1  {n}", v >= m, f"(mínimo {m})")
    print("conferência do menu, do som e da derrota:", f"tudo certo, {n_ok[0]} verificações" if not falhas else f"{len(falhas)} FALHAS: {falhas}")

def arquivo(U):
    onde = lambda n: f"menu-s12/{n[4:]}" if n.startswith("s12/") else n if n.startswith("loja/") else f"../../menu/pecas/{n}" if n in DO_MENU or n in ("painel", "botao-normal", "botao-pressionado") else n
    usadas9 = ("painel", "botao-normal", "botao-pressionado", "botao-azul-normal", "botao-azul-pressionado", "trilho", "cheia", "s12/selo")
    return {"unidade": "px de arte; 1 px = 2 dp = 2 unidades do Canvas de 360x640, Match 0", "unity": U,
            "nove_fatias": {onde(n).split("/")[-1]: P9[n] for n in usadas9},
            "origem": "menu_: do canto do bloco de 180 px de largura, com a base menu_base_abaixo_do_centro abaixo do centro da tela. audio_: do canto do painel; de audio_icone_xy a audio_volume_toque, do canto da linha. derrota_: do canto do painel (o selo tem y negativo: passa da borda de cima)",
            "lugar_dos_paineis": {"audio": "centrado na largura da tela e na altura da área segura, como a loja, com o véu a 72% e o bloco do menu escondido", "derrota": "centrado na tela inteira, como antes, com o véu a 72%"},
            "pecas_novas": NOVAS_PECAS,
            "pecas_reaproveitadas": {"design/menu/pecas": [*DO_MENU, "painel", "botao-normal", "botao-pressionado", "numeros-7px"], "design/telas/pecas": ["botao-azul-normal", "botao-azul-pressionado", "texto-recomecar-escuro", "texto-menu-claro", "perola"],
                                     "design/telas/pecas/loja": ["voltar-normal", "voltar-pressionado", "perola-apagada"], "design/hud/pecas": ["numeros-10px", "numeros-20px"]},
            "numeros": {"andar": "numeros-20px em " + COR["creme"], "recorde": "numeros-7px em " + COR["creme"], "guardadas": "numeros-10px em " + COR["creme"], "perdidas": "numeros-10px em " + COR["branco"], "volume": "numeros-7px em " + COR["ciano"] + "; arrastando, " + COR["creme"]},
            "grupos_centrados": "palavra-andar e o número, e rotulo-recorde e o número: centrados juntos na largura do painel, com derrota_andar_entre e derrota_recorde_entre entre as partes",
            "estados": {"som_no_menu": "som-efeitos; com os dois volumes em 0, menu-s12/som-mudo", "selo": "só quando o andar passou do recorde anterior; a linha do recorde já mostra o novo", "perdidas": "perola-apagada; com 0, continua aparecendo"},
            "entrar_e_sair": "o menu some como hoje (menu.json); o som e a derrota entram como as outras telas (telas.json)", "voltar_do_android": "no som, igual ao botão de voltar"}

if __name__ == "__main__":
    pecas(); pecas_da_loja(); pecas_novas(); U = medir()
    with open(f"{PS}/menu-s12.json", "w", encoding="utf-8", newline="\n") as f: json.dump(arquivo(U), f, indent=1, ensure_ascii=False)
    amostras(U); conferir(U)
