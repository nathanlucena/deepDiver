"""Gera as folhas, a faca, o animacoes.json, as grades em texto, a prancha e a prévia. Uso: python -X utf8 -B montar_folhas.py

Só grava nesta pasta. Os desenhos ficam em topete.py, e o molde da página, em previa-molde.html.
"""
import base64, json, os, sys
from topete import *
from tela import *
from gerar import texto, amplia, caixa, LETRA, TINTA, PAINEL, APAGADO
LETRA["Ç"] = "34432"
PAL = {c: hx(v.split()[0]) for c, v in COR.items()}; PAL.update({".": None, "R": hx("#7d1f4a"), "G": hx("#8fa3b8")})
NOMES = {**COR, "R": "#7d1f4a vermelho sombra"}
pintar = lambda g, troca={}: [[troca.get(c, PAL.get(c)) for c in l] for l in g]
TEXTOS = os.path.join(AQUI, "quadros"); os.makedirs(TEXTOS, exist_ok=True)
def guardar(nome, titulo, g):
    usa = {c for l in g for c in l}
    gravar_grade(f"{TEXTOS}/{nome}.txt", f"{titulo}, {len(g[0])}x{len(g)}, luz de cima à esquerda", [(c, NOMES[c]) for c in NOMES if c in usa], g)

# ---- faca
gf = FACA.strip("\n").split("\n"); faca = pintar(gf); png(f"{AQUI}/faca.png", faca)
gravar_grade(f"{TEXTOS}/faca.txt", f"faca, {len(gf[0])}x{len(gf)}, luz de cima à esquerda",
             [("k", "#1b1a33 contorno"), ("r", "#d9304a cabo"), ("R", "#7d1f4a cabo sombra"), ("f", "#f5dc5a guarda"),
              ("F", "#b98a2e guarda sombra"), ("w", "#e8f4f2 lâmina"), ("g", "#8fa3b8 lâmina sombra")], gf)

# ---- jogo
QUADROS, FACAS, info = {}, {}, {}
n = 0
for nome, (fps, repete, qs) in ANIM.items():
    QUADROS[nome] = [pintar(montar(p)) for p, _ in qs]; FACAS[nome] = [faca_px(m) for _, m in qs]
    for i, (p, _) in enumerate(qs): guardar(f"{nome}-{i}", f"Topete, {nome}, quadro {i}", montar(p))
    seq = SEQUENCIA.get(nome, list(range(len(qs))))
    info[nome] = {"fps": fps, "repete": repete, "quadros": [n + i for i in seq], "faca_px": [FACAS[nome][i] for i in seq]}
    n += len(qs)
FOLHA = folha([q for qs in QUADROS.values() for q in qs]); png(f"{AQUI}/topete-folha.png", FOLHA)

# ---- praia
LINHA = CY + CH                      # a água fica na base do colisor
W, I, B = hx("#e8f4f2"), hx("#a5ecec"), hx("#4fb4e0")
def respingo(q, linhas, x0):
    for j, l in enumerate(linhas):
        for i, c in enumerate(l):
            if c != ".": q[LINHA - len(linhas) + j][x0 + i] = {"w": W, "i": I, "b": B}[c]
PEQUENO = ["..w........w..", ".w...w..w...w.", "...w.ww.w.w...", ".w.wwwiww.ww..", "wwwiwwiiwwiwww"]
GRANDE = ["....w..............w....", "..w......w....w.......w.", ".ww...w.......w..w..ww..", "..ww..ww......ww.ww.w...",
          "...ww..ww....ww..ww.....", ".w.wiw.wiw..wiw.wiw..w..", "..wwiww.wiwwiw.wwiww....", "w..wiiwwwiiiiwwwiiw...w.", "wwwiibiiwibbiwiibiiwwwww"]
CAINDO = ["..........ww............", "....w....wiiw.....w.....", ".........wiiw...........", "..w....w..ww...w.....w..", "......ww..ww...ww.......",
          "...w..wiw.wiw.wiw..w....", "..wwwwiiwwiiwwiiwwww....", "wwiiibbiiibbiiibbiiiwwww"]
ANEL = ["....wwww........wwww....", "wwww....iiiiiiii....wwww"]
AGUA_POR_QUADRO = {"cabeca na agua": (PEQUENO, 23), "pernas": (GRANDE, 12), "respingo": (CAINDO, 12), "anel": (ANEL, 12)}
PE = [pintar(montar(p)) for p in PE_NA_PRAIA]
for i, p in enumerate(PE_NA_PRAIA): guardar(f"praia-pe-{i}", f"Topete, de pé na praia, quadro {i}", montar(p))
ENTRA = []
for i, (nome, p) in enumerate(ENTRADA):
    q = pintar(montar(p, QW, QH + 24))
    q = [l if y < LINHA or nome not in AGUA_POR_QUADRO else [None] * QW for y, l in enumerate(q[:QH])]
    if nome in AGUA_POR_QUADRO: respingo(q, *AGUA_POR_QUADRO[nome])
    ENTRA.append(q)
    inv = {v: c for c, v in PAL.items() if c in "kolOmMiwfFr"}; inv[None] = "."; inv[B] = "b"
    NOMES["b"] = "#4fb4e0 respingo sombra"
    guardar(f"praia-entrada-{i}", f"Topete, entrada na água, {nome}", ["".join(inv[c] for c in l) for l in q])
png(f"{AQUI}/topete-praia-folha.png", folha(PE + ENTRA))
PARADO_XY = [31, 284]
CAMINHO = [[32, 284], [56, 263], [80, 272], [98, 318 - LINHA], [102, 318 - LINHA], [102, 318 - LINHA], [102, 318 - LINHA]]
PRAIA = {"quadro": [QW, QH], "colisor_px": [CX, CY, CW, CH], "linha_da_agua_no_quadro": LINHA,
         "pe": {"fps": 2, "repete": True, "quadros": [0, 1]}, "parado_xy": PARADO_XY,
         "entrada": {"fps": 10, "repete": False, "quadros": list(range(2, 9))}, "caminho_xy": CAMINHO, "nomes": [e[0] for e in ENTRADA]}

# "colisor_px" e "ancora_px" vêm antes de "animacoes": a leitura da Unity procura o fim do bloco em }}}.
DADOS = {"mergulhador": {"quadro": [QW, QH], "colisor_px": [CX, CY, CW, CH], "ancora_px": [CX + CW // 2, CY + CH // 2], "animacoes": info}}
json.dump(DADOS, open(f"{AQUI}/animacoes.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
json.dump(PRAIA, open(f"{AQUI}/entrada.json", "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)

# ---- cenário da prancha e da prévia
TONS = {1: ("#63bde0", "#3f9fd0", "#3590c6"), 4: ("#173875", "#142f66", "#102654")}
def agua(w, h, andar):
    T = tela(w, h); a, b, c = (hx(t) for t in TONS[andar])
    for y in range(h):
        for x in range(w):
            cor = a
            for t0, para in ((13, b), (38, c)):
                if y >= t0 + 8 or (y >= t0 and (y - t0 + .5) / 8 * 16 > BAYER[y % 4][x % 4]): cor = para
            T[y][x] = cor
    return T
def com_faca(q, f, w=60, h=QH):
    """Quadro com a faca por trás do corpo, como no jogo (ordem 10 e 11)."""
    T = tela(w, h); ox = (w - QW) // 2
    if f: por(T, faca, ox + QW // 2 + f[0] - 8, QH // 2 - f[1] - 4)
    por(T, q, ox, 0); return T

def prancha():
    E, LARG, ALT = 5, 58, QH + 2
    linhas = [["nadando"], ["parado", "mergulho"], ["bracada", "ataque"], ["dano", "morto", "pe"], ["entrada"]]
    rot = {"nadando": "NADANDO", "parado": "PARADO", "mergulho": "MERGULHO", "bracada": "BRAÇADA", "ataque": "ATAQUE", "dano": "DANO",
           "morto": "MORTO", "pe": "DE PE NA PRAIA", "entrada": "ENTRADA NA AGUA"}
    bloco = 2 * ALT * E + 54; larg = 7 * LARG * E + 8 * 12
    T = tela(larg, len(linhas) * bloco + 12, PAINEL); verde = hx("#a6dc6a"); areia = hx("#e3b96c")
    for r, grupo in enumerate(linhas):
        x = 12; y = 12 + r * bloco
        for nome in grupo:
            qs = QUADROS.get(nome) or (PE if nome == "pe" else ENTRA); fs = FACAS.get(nome, [None] * len(qs))
            fps = ANIM[nome][0] if nome in ANIM else PRAIA[nome]["fps"]
            texto(T, x, y, f"{rot[nome]}  {fps} FPS" if nome != "morto" else "MORTO", hx("#ffb84d"), 5)
            for i, (q, f) in enumerate(zip(qs, fs)):
                for faixa in (0, 1):
                    c = [[hx("#3f9fd0")] * LARG for _ in range(ALT)]
                    if nome in ("parado", "nadando", "ataque", "dano", "pe") or (nome, i) == ("entrada", 0): c[CY + CH:] = [[areia] * LARG for _ in c[CY + CH:]]
                    por(c, com_faca(q, f, LARG), 0, 0); px, py = x + i * LARG * E, y + 34 + faixa * ALT * E
                    for j, l in enumerate(amplia(c, E)): T[py + j][px:px + LARG * E] = l
                    for j in range(ALT * E): T[py + j][px] = PAINEL
                    if faixa:
                        a, b = px + (CX + (LARG - QW) // 2) * E, py + CY * E
                        for k in range(CW * E):
                            for e in (0, 1): T[b + e][a + k] = T[b + CH * E - 1 - e][a + k] = verde
                        for k in range(CH * E):
                            for e in (0, 1): T[b + k][a + e] = T[b + k][a + CW * E - 1 - e] = verde
            x += len(qs) * LARG * E + 12
    png(f"{AQUI}/quadros.png", T)
prancha()

# ---- prévia
def dados(img):
    png(f"{AQUI}/.tmp.png", img); b = open(f"{AQUI}/.tmp.png", "rb").read(); os.remove(f"{AQUI}/.tmp.png")
    return "data:image/png;base64," + base64.b64encode(b).decode()
def cena(andar):
    """Um andar em 9:16: 56 px livres, piso de 8 px e parede de 8 px."""
    quanto = 0 if andar == 1 else .40; T = agua(180, 64, andar)
    piso, parede, alga, coral = (misturar(i, hx("#101e46"), quanto) for i in (abrir(f"{ARTE}/proporcao/tile-piso.png"), abrir(f"{ARTE}/proporcao/tile-parede.png"), sprite("alga"), sprite("coral")))
    for x in range(8, 172, 16): por(T, piso, x, 56)
    por(T, alga, 20, 56 - len(alga)); por(T, coral, 140, 56 - len(coral))
    for y in range(0, 64, 16): por(T, parede, 0, y); por(T, [l[::-1] for l in parede], 172, y)
    return T
def cartao(andar):
    T = agua(56, 44, andar); piso = misturar(abrir(f"{ARTE}/proporcao/tile-piso.png"), hx("#101e46"), 0 if andar == 1 else .40)
    S = [l[:] for l in T]
    for x in range(0, 56, 16): por(S, piso, x, 32)
    return T, S
mar1, chao1 = cartao(1); mar4, chao4 = cartao(4)
PRAIA_RECORTE = [34, 246, 120, 100]
# O cenário da praia só serve de fundo na prévia. Sem ele, a praia fica com fundo liso.
CENARIO_DA_PRAIA = f"{ARTE}/praia/antes/praia-cenario.png"
IMAGENS = {"folha": FOLHA, "praia": folha(PE + ENTRA), "faca": faca, "mar1": mar1, "mar4": mar4, "chao1": chao1, "chao4": chao4, "cena1": cena(1), "cena4": cena(4),
           "areia": recorte(abrir(CENARIO_DA_PRAIA), *PRAIA_RECORTE) if os.path.exists(CENARIO_DA_PRAIA) else [[PAL["i"]] * PRAIA_RECORTE[2] for _ in range(PRAIA_RECORTE[3])]}
molde = open(f"{AQUI}/previa-molde.html", encoding="utf-8").read()
pagina = molde.replace("/*IMAGENS*/{}", json.dumps({k: dados(v) for k, v in IMAGENS.items()})).replace("/*DADOS*/{}", json.dumps(DADOS["mergulhador"]))
pagina = pagina.replace("/*PRAIA*/{}", json.dumps({**PRAIA, "recorte": PRAIA_RECORTE}))
open(f"{AQUI}/previa.html", "w", encoding="utf-8", newline="\n").write(pagina)

# ---- conferência
def conferir():
    ok = lambda nome, v, extra="": print("ok   " if v else "FALHA", nome, extra)
    def aprovado(arq, pecas):
        g = montar(pecas); alvo = [l.rstrip("\n") for l in open(f"{ARTE}/proporcao/{arq}.txt", encoding="utf-8")]; alvo = alvo[alvo.index("grade:") + 1:]
        ys = [y for y, l in enumerate(g) if set(l) != {"."}]; xs = [x for l in g for x, c in enumerate(l) if c != "."]
        return [l[min(xs):max(xs) + 1] for l in g[min(ys):max(ys) + 1]] == alvo
    ok("parado-0 é a pose aprovada", aprovado("protagonista-parado", ANIM["parado"][2][0][0]))
    ok("nadando-0 é a pose aprovada", aprovado("protagonista-nadando", ANIM["nadando"][2][0][0]))
    ok("folha", len(FOLHA[0]) == n * QW and len(FOLHA) == QH, f"{len(FOLHA[0])}x{len(FOLHA)}, {n} quadros, {len(lista_cores(FOLHA))} cores")
    ok("folha da praia até 16 cores", len(lista_cores(folha(PE + ENTRA))) <= 16, str(len(lista_cores(folha(PE + ENTRA)))))
    ok("faca até 8 cores", len(lista_cores(faca)) <= 8, f"{len(faca[0])}x{len(faca)}, {len(lista_cores(faca))} cores")
    rosto = [l[2:] for l in recorte(QUADROS["parado"][0], CX + 5, CY - 1, 12, 8)]
    for nome, qs in {**QUADROS, "pe": PE, "entrada": ENTRA}.items():
        for i, q in enumerate(qs):
            ys = [y for y, l in enumerate(q) if any(l)]; xs = [x for l in q for x, c in enumerate(l) if c]
            dentro = sum(1 for y in range(CY, CY + CH) for x in range(CX, CX + CW) if q[y][x]); alt = max(ys) - min(ys) + 1
            borda = min(xs) == 0 or max(xs) == QW - 1 or min(ys) == 0 or max(ys) == QH - 1
            igual = any(all(q[y + j][x + i] == c for j, l in enumerate(rosto) for i, c in enumerate(l) if c) for y in range(QH - 8) for x in range(QW - 9))
            f = FACAS.get(nome, [None] * 9)[i]
            ponta = f"ponta da faca a {f[0] + 8} px do centro, y {f[1]}" if f else "sem faca"
            print(f"{'ok   ' if alt <= 28 and max(ys) <= CY + CH - 1 else 'olhar'} {nome}-{i}: alto {alt}, base {max(ys) - (CY + CH - 1):+d}, x {min(xs) - CX - 9:+d} a {max(xs) - CX - 8:+d}, "
                  f"colisor cheio {100 * dentro // (CW * CH)}%, rosto {'igual' if igual else 'outro'}, {ponta}{', ENCOSTA NA BORDA DO QUADRO' if borda else ''}")
conferir()
