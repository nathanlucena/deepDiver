"""Peças dos sprites da amostra de proporção (DIVE-49). Mesmo formato de protagonista/opcoes.py."""
import os, sys
ARTE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ARTE, "protagonista"))
from opcoes import COR as COR_TOPETE, TOPETE, TOPETE_ROSTO, TOPETE_CABELO, TOPETE_VIDRO, SNORKEL2

# ---------------------------------------------------------------- Topete ajustada
# Só muda o snorkel (em pé, rente à cabeça, amarelo de ponta vermelha) e a cor dos pés de pato.
SNORKEL_RETO = """
rr..
rr..
ff..
ff..
ff..
ff..
ffF.
.fF.
.fF.
.fF.
.fF.
.fFF
..FF"""
VERDE_AMARELO = str.maketrans("he", "fF")
def ajustar(pecas):
    r = []
    for x, y, txt, *s in pecas:
        if txt == SNORKEL2: r.append((x + 1, y - 4, SNORKEL_RETO))
        else: r.append((x, y, txt.translate(VERDE_AMARELO), *s))
    return r
PROTAGONISTA = {pose: ajustar(p) for pose, p in TOPETE.items()}

# ---------------------------------------------------------------- peixes
COR_PASSIVO = {"k": "#1b1a33 contorno", "o": "#d98a3a sombra", "y": "#f5c945 base", "Y": "#fff0a0 luz",
               "b": "#4fb4e0 listra", "B": "#3590c6 listra sombra", "w": "#e8f4f2 brilho", "q": "#ffb3b8 bochecha"}
PASSIVO = [
 (9, 0, "....yyyyy..\n..yyyooooo.\n.yyoooooooo\nyoooooooooo"),
 (11, 14, "oooooo\nooooo.\n.ooo..\n..o..."),
 (-1, 4, "yy.....\nYYY....\nyYYY...\n.yYYy..\n..yyyyy\n..yyyyy\n.oyyyy.\noyyy...\nooo....\noo....."),
 (6, 3, """
......YYYYY......
....YYYYYYYyy....
..YYYYYYYYyyyyy..
.YYYYYYyyyyyyyyy.
.YYYyyyyyyyyyyyyy
yyyyyyyyyyyyyyyyy
yyyyyyyyyyyyyyyyy
oyyyyyyyyyyyyyyyy
ooyyyyyyyyyyyyyyo
.oooyyyyyyyyyyoo.
..ooooyyyyyyooo..
....ooooooooo....
......ooooo......"""),
 (9, 5, "bb\nbb\nbb\nbb\nBB\nBB\nBB\n.B", False),
 (13, 3, ".bb\n.bb\nbbb\nbb.\nbb.\nbb.\nbb.\nBB.\nBBB\n.BB\n.BB\n.BB", False),
 (17, 6, ".www\nwwkk\nwwkk\nwwkk\n.www", False), (20, 7, "w", False),
 (16, 12, "qq", False), (19, 11, "k..\n.kk", False),
 (11, 10, "YY.\nyyY\n.yy"),
]
COR_AGRESSIVO = {"k": "#1b1a33 contorno", "R": "#7d1f4a sombra", "r": "#d9304a base", "L": "#ff7a5c luz",
                 "A": "#6e2130 boca", "5": "#ffe25a olho", "w": "#e8f4f2 dentes"}
AGRESSIVO_A = [
 (9, 0, ".L....L.....L......\n.Lr...Lr....Lr.....\n.LrR..LrrR..LrrR...\n..rrR..rrrR..rrrR..\n..rrrrrrrrrrrrrrrrr\n..rrrrrrrrrrrrrrrrr\n..rrrrrrrrrrrrrrrrr"),
 (13, 23, "RRRRRR\n.RRRR.\n.RRR..\n..RR..\n..R..."),
 (0, 6, "rr.......\nLrr......\n.Lrr.....\n.LLrrr...\n..LrrrrrR\n...rrrrrr\n...Rrrrrr\n..RRrrr..\n.RRrR....\n.RrR.....\nRRR......\nRR......."),
 (6, 4, """
..........LLLLLL............
.......LLLLLLLLLLLr.........
.....LLLLLLLLrrrrrrrr.......
...LLLLLLrrrrrrrrrrrrrr.....
..LLLLrrrrrrrrrrrrrrrrrrr...
.LLLrrrrrrrrrrrrrrrrrrrrrr..
.LLrrrrrrrrrrrrrrrrrrrrrrr..
rrrrrrrrrrrrrrrrrrrrrrrrrrr.
rrrrrrrrrrrrrrrrrrrrrrrrrrr.
rrrrrrrrrrrrrrrrrrrrrrrrrrr.
rrrrrrrrrrrrrrrrrrrrrrrrrr..
RrrrrrrrrrrrrAAAAAAAAAAAA...
RrrrrrrrrrrrAAAAAAAAAAAA....
RRrrrrrrrrrrAAAAAAAAAAA.....
.RrrrrrrrrrrrAAAAAAAAAAAA.rr
.RRrrrrrrrrrrrAAAAAAAAAArrrr
..RRrrrrrrrrrrrrrrrrrrrrrrrr
...RRrrrrrrrrrrrrrrrrrrrrrr.
....RRRrrrrrrrrrrrrrrrrrRR..
......RRRRrrrrrrrrrrRRRR....
.........RRRRRRRRRRRR......."""),
 (19, 15, "www.www.www\n.w...w...w.", False), (20, 18, ".w...w...\nwww.www..", False), (30, 16, "w.\nww\nww\nww"),
 (22, 7, "kk.....\nk5kk...\nk555kk.\nk55kk5k\n.k5kk5k\n..kkkk.", False),
 (11, 15, "RR..\nrRR.\nrrRR\nrrR.\nRR.."),
]
AGRESSIVO_B = [
 (7, 0, ".L...L....L....\n.LrR.LrR..LrR..\n..rrR.rrR..rrR.\n..rrrrrrrrrrrrr\n..rrrrrrrrrrrrr"),
 (10, 18, "RRRRR\nRRRR.\n.RRR.\n..R.."),
 (0, 5, "rr.....\nLrr....\n.Lrr...\n.LLrrrr\n..rrrrr\n..Rrrrr\n.RRrr..\n.RrR...\nRRR....\nRR....."),
 (5, 3, """
........LLLLL..........
.....LLLLLLLrrrr.......
...LLLLLrrrrrrrrrr.....
..LLLrrrrrrrrrrrrrrr...
.LLrrrrrrrrrrrrrrrrrr..
.rrrrrrrrrrrrrrrrrrrrr.
rrrrrrrrrrrrrrrrrrrrrr.
rrrrrrrrrrrrrrrrrrrrrr.
rrrrrrrrrrrrrrrrrrrrr..
RrrrrrrrrrAAAAAAAAAA...
RrrrrrrrrAAAAAAAAAA....
RRrrrrrrrAAAAAAAAAA..rr
.RrrrrrrrrAAAAAAAAArrrr
..RRrrrrrrrrrrrrrrrrrrr
...RRRrrrrrrrrrrrrrrrr.
.....RRRRrrrrrrrrRRR...
........RRRRRRRRR......"""),
 (15, 12, "www.www.w\n.w...w...", False), (14, 14, "...w...w..\n..www.www.", False), (24, 13, "w.\nww\nww"),
 (18, 5, "kk....\nk5kk..\nk55kk.\nk5kk5k\n.kkkk.", False),
 (9, 12, "RR.\nrRR\nrR."),
]
SPRITES = [
 ("protagonista-parado", "protagonista parado", COR_TOPETE, PROTAGONISTA["parado"]),
 ("protagonista-nadando", "protagonista nadando", COR_TOPETE, PROTAGONISTA["nadando"]),
 ("peixe-passivo", "peixe passivo nadando", COR_PASSIVO, PASSIVO),
 ("peixe-agressivo-a", "peixe agressivo nadando, tamanho A", COR_AGRESSIVO, AGRESSIVO_A),
 ("peixe-agressivo-b", "peixe agressivo nadando, tamanho B", COR_AGRESSIVO, AGRESSIVO_B),
]
