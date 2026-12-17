"""As três opções de protagonista (DIVE-48), em peças. Cada peça é só a cor; o contorno de 1 px sai sozinho.

Peça: (x, y, linhas) ou (x, y, linhas, False) para colar sem contorno. A ordem é de trás para a frente.
"""
COR = {
"k": "#1b1a33 contorno", "o": "#ee7a32 laranja", "l": "#ffb84d laranja luz", "O": "#b8432f laranja sombra",
"p": "#f0b48a pele", "s": "#b87f4c pele sombra", "m": "#b87f4c pele", "M": "#8a4a30 pele sombra",
"i": "#a5ecec vidro", "w": "#e8f4f2 branco", "f": "#f5dc5a pé de pato", "F": "#b98a2e pé de pato sombra",
"r": "#d9304a vermelho", "g": "#8fa3b8 branco sombra", "h": "#3da86a verde", "H": "#a6dc6a verde luz", "e": "#1f6e5a verde sombra",
"d": "#6e2130 cabelo", "a": "#8f2d30 cabelo luz", "c": "#3fa9c9 vidro sombra",
}

# ---------------------------------------------------------------- 1 Boia
BOIA_CABECA = """
.....lllooo.....
...llllooooooo..
..lllloooooooOO.
.lllooooooooooOO
.llooooooooooooO
.loooooooooooooO
.ooooooooooooooO
.OOppppppppppppp
.OOppppppppppppp
.sspppppppppppp.
..sspppppppppp..
...ssspppppppp..
.....ssssssp...."""
BOIA_VIDRO = """
.iiiiiiiii.
iiikkiiikki
iiikwiiikwi
iiikkiiikki
.iiiiiiiii."""
SNORKEL = """
rr
ff
ff
ff
fF
fF
fF"""
def boia_cabeca(x, y):
    return [(x, y, BOIA_CABECA), (x + 6, y + 3, BOIA_VIDRO), (x + 1, y - 2, SNORKEL),
            (x + 10, y + 10, "kk\nkk", False)]
BOIA = {
"parado": [
 (6, 22, "aaa\naaa\nsss"), (3, 25, "..fffF\nffffFF"),
 (12, 22, "ooo\nooo\npps"), (11, 25, "..ffffF.\nfffffFFF"),
 (0, 17, "...wwllllloowwo...\n.llwwwllloowwwooO.\nlllwwwloooowwwoooO\noooggwooooOOggwoOO\n.OOOggOOOOOOOggOO."),
 *boia_cabeca(1, 3),
 (17, 13, "...pp\n..ppp\npppps\npps.."),
],
"nadando": [
 (1, 14, "fff...\nffffss\n.FFfss\n...F.."),
 (2, 19, "..ffpp\nfffFpp\nffF...\nfF...."),
 (6, 14, ".oooo\noooooo\noooooo\noooooo\nOOOOO."),
 (11, 14, "pppppp\npppppp\npppppp\nssssss"),
 (10, 8, ".lo.\nlloo\nlooo\nwwwg\nwwwg\nlloo\nlloo\nlooo\nlooO\nlooO\nwwwg\nwwwg\nlooO\nlooO\n.OO."),
 *boia_cabeca(15, 4),
 (19, 18, "ppppppp.pp\n.pppppppppp\n..ssssssppp"),
]}

# ---------------------------------------------------------------- 2 Topete
TOPETE_CABELO = """
......l.........
......ll....l...
......llo...lo..
.ll..lllo..loo..
.lllllllooooooO.
..lllllooooooooO
...llloooooooOO.
...loooooooo....
...OOoo.........
...OOo..........
...OO..........."""
TOPETE_ROSTO = """
mmmmmmmmmm
mmmmmmmmmm
mmmmmmmmmm
mmmmmmmmmm
Mmmmmmmmmm
MMmmmmmmmm
.MMMmmmmm."""
TOPETE_VIDRO = """
iiiiiiiiii
iikkiiikki
iikwiiikwi
.iiiiiiii."""
SNORKEL2 = """
ww...
hh...
hh...
ww...
hhe..
.he..
.hhee
..hee"""
def topete_cabeca(x, y):
    return [(x - 2, y + 4, SNORKEL2), (x + 3, y + 8, TOPETE_ROSTO), (x, y, TOPETE_CABELO), (x + 5, y + 7, TOPETE_VIDRO),
            (x + 7, y + 12, "wwwww\n.kkk.", False)]
TOPETE = {
"parado": [
 (3, 25, "..hhe.\nhhheee"), (4, 17, ".MM\nMM.\n.MM"),
 (6, 16, "mmmmmmm\nmmmmmmM\nmmmmmmM\nwoowoow\nwoowooO\nwo...oO\nMM...mm\nMM...mM\nMM...mM"),
 (10, 25, "..hhhe.\nhhhheee"),
 *topete_cabeca(2, 1),
 (12, 17, "mm.mm\nmmmmm\n.MMm."),
],
"nadando": [
 (0, 12, "hhh.....\nhhhhMMMM\n.eeeMMMM"),
 (0, 19, "...hhmmm\n.hhhhmmm\nhhhe....\nhe......"),
 (7, 15, "wwwwww\nwoowoo\nwoowoo\nwOOwOO"),
 (13, 15, "mmmmm\nmmmmm\nmmmmm\nMMMMM"),
 *topete_cabeca(15, 1),
 (18, 18, "mmmmmmm.mm\n.mmmmmmmmmm\n...MMMMMmm."),
]}

# ---------------------------------------------------------------- 3 Turista
CHAPEU = """
......llloooo......
....lllooooooooO...
....wwwwwwwwwwwg...
..llllooooooooooOO.
lllooooooOOOOOOOOOO"""
TURISTA_ROSTO = """
aapppppppp.
aapppppppp.
aapppppppp.
aappppppppp
asppppppppp
ssppppppppp
.ssspppppp."""
TURISTA_VIDRO = """
issssissss
iikkiiikki
.iiiiiiii."""
TRANCA = """
aaa
aad
.ad
aa.
aad
.ad
aa.
aad
.d.
oo.
aa.
.a."""
TRANCA_NADO = """
......aaaaaa
.aoaaadaaadd
aaoddaaddd..
.a.........."""
SNORKEL3 = "ww\nrr\nrr\nrr\nrr\nrr"
ABA = "\n".join(CHAPEU.strip("\n").split("\n")[3:])     # a aba passa na frente do snorkel
def turista_cabeca(x, y, tranca=True):
    return ([(x + 1, y + 6, TRANCA)] if tranca else [(x - 6, y + 6, TRANCA_NADO)]) + [
        (x + 5, y + 6, TURISTA_ROSTO), (x + 7, y + 6, TURISTA_VIDRO), (x, y, CHAPEU), (x + 4, y - 3, SNORKEL3), (x, y + 3, ABA, False),
        (x + 10, y + 11, "kkk", False)]
TURISTA = {
"parado": [
 (4, 25, "..ffF.\nfffFFF"),
 (6, 17, ".wwwwwww\nwwrwwwrw\nwwwwwwwg\nwrwwrwgg\nlooooooO\nooo..ooO\nss...pps\nss...pps"),
 (12, 25, "..fffF.\nffffFFF"),
 *turista_cabeca(0, 4),
 (14, 17, "ww..pp\nwwpppp\n.gpps."),
],
"nadando": [
 (0, 13, "fff.....\nffffssss\n.FFFssss"),
 (0, 20, "...ffppp\n.ffffppp\nfffF....\nfF......"),
 (7, 16, "oooooo\noooooo\noooooo\nOOOOOO"),
 (13, 16, "wwwwww\nwrwwrw\nwwwwww\ngrggrg"),
 *turista_cabeca(13, 4, False),
 (19, 19, "wwwpppp.pp\nwwwpppppppp\n.ggssssspp."),
]}
OPCOES = [("boia", "Boia", BOIA), ("topete", "Topete", TOPETE), ("turista", "Turista", TURISTA)]
