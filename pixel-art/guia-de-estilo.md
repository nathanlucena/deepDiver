# Guia de estilo: DeepDiver

Paleta e regras tiradas da arte da Sprint 4 (`sprites/`, `ferramentas/` e `saida/`). Na Sprint 6, o protagonista, os peixes, o piso e as paredes são refeitos nas medidas abaixo.

- Escala: 16 px por unidade da Unity, sem suavização.
- Tamanho base: ver "Proporção da fase". Ícones 16x16.
- Contorno: escuro e colorido, de 1 px, `#1b1a33` em personagens, itens e ícones, `#1f1d3d` em tiles e rocha, `#14353d` em plantas. Respingo, bolha e nuvem não têm contorno.
- Luz: de cima, à esquerda. Sombra puxa para o frio (azul e roxo), luz puxa para o quente.
- Pontilhado: só em passagem larga de fundo (céu, água), na matriz 4x4 de `cenario.py`.
- Inclinação de personagem: cada coluna sobe ou desce em degraus iguais, sem girar os pixels. Giro só de 90 graus.
- Fundo do jogo: `#3f9fd0` no andar 1 e `#142f66` no andar 4, usados no `conferir --fundo`. No céu da praia, `#a0dbeb`.
- Limite de cores: 8 em ícones e itens, 16 em personagens e objetos grandes.
- Arquivo do Figma: https://www.figma.com/design/K9v5KZ3Po5IodtfnGhrlSe

## Proporção da fase

Aprovada pelo usuário em 16/12/2026 (DIVE-49). Amostra e fontes em `proporcao/`.

- Área da fase: 176x320 px. A câmera mostra 180x320 em 9:16 e 176x391 em 9:20.
- Andares a cada 64 px: 56 px livres e piso de 8 px. Os 40 px de cima ficam para o HUD, e o andar 1 tem 80 px livres (a amostra em `proporcao/` ainda mostra 64 px de HUD).
- Parede visível: 8 px em 9:16 e 6 px em 9:20.
- Em 9:20 sobram 35 px em cima (água) e 36 px embaixo (rocha).

| Sprite | Desenho | Colisor proposto | Posição do colisor |
|---|---|---|---|
| Protagonista parado | 19x28 | 18x20 | 1,8 |
| Protagonista nadando | 33x24 | 18x20 | 14,6 |
| Peixe passivo | 26x20 | 18x13 | 6,4 |
| Peixe agressivo | 30x24 | 21x16 | 7,4 |

A posição conta do canto de cima, à esquerda, do desenho. Os três foram testados na Unity e estão no jogo: o do protagonista no DIVE-51 e os dos peixes, com o agressivo B, no DIVE-52.

- Protagonista: a Topete ajustada (`proporcao/protagonista-*.txt`), com cabelo laranja espetado, snorkel amarelo de ponta vermelha, calção listrado e pés de pato amarelos. A versão original fica em `protagonista/`. As animações e a faca, aprovadas pelo usuário em 16/12/2026 (DIVE-51), ficam em `protagonista/animacoes/`: quadros de 48x40 px, com o centro do colisor no centro do quadro.
- Peixe agressivo: o B (`proporcao/peixe-agressivo-b.txt`). Ele nada baixo ou alto: a base do desenho (contando a ondulação) nunca fica entre 10 e 17 px do chão. Medida no jogo no DIVE-54: nessa faixa a faca não o alcança do chão e o mergulhador não passa por baixo.

## Paleta

```text
k = #1b1a33 contorno
K = #1f1d3d contorno de tile
z = #14353d contorno de planta
d = #34345c rocha escura
n = #4b4f7d rocha sombra
m = #6f7aa3 rocha
u = #b87f4c areia sombra, madeira luz
y = #e3b96c areia
Y = #f9e6a6 areia luz
O = #b8432f roupa sombra
o = #ee7a32 roupa
l = #ffb84d roupa luz
a = #8f2d30 roupa de trás
A = #6e2130 roupa de trás sombra, madeira escura
p = #f0b48a pele
G = #54627f metal sombra
g = #8fa3b8 metal
w = #e8f4f2 brilho, espuma
c = #3fa9c9 vidro
i = #a5ecec vidro luz
f = #f5dc5a nadadeira
F = #b98a2e nadadeira sombra, ferragem
Q = #8c6228 nadadeira de trás sombra
M = #8a4a30 madeira
1 = #d98a3a ouro sombra
2 = #f5c945 ouro
3 = #fff0a0 ouro luz
4 = #4fb4e0 listra do peixe passivo
R = #7d1f4a vermelho sombra
r = #d9304a vermelho
L = #ff7a5c vermelho luz
5 = #ffe25a olho do peixe agressivo
6 = #a03a78 coral sombra
7 = #ee6a9a coral
8 = #ffb3b8 coral luz
9 = #ffe1dc concha
e = #1f6e5a alga sombra
h = #3da86a alga
H = #a6dc6a alga luz
v = #b9a9d6 pérola sombra
V = #f3e6f0 pérola
W = #ffffff brilho da pérola
b = #7cc4e0 bolha sombra
B = #c8f0f5 bolha
```

Água, três tons por andar: andar 1 `#63bde0` `#3f9fd0` `#3590c6`, andar 2 `#2f80c2` `#2873b5` `#2266a6`, andar 3 `#205599` `#1c4d8f` `#194581`, andar 4 `#173875` `#142f66` `#102654`.

Paredes, chão e enfeites escurecem com a profundidade, puxados para `#101e46`: 0%, 12%, 26% e 40% do andar 1 ao 4. O que o jogador precisa achar (mergulhador, peixes, pérola, baú) não escurece.

## Cores em aprovação (Sprint 5)

- `#a0dbeb`: tom do meio do céu da praia.
