# Guia de estilo: DeepDiver

Paleta e regras tiradas da arte da Sprint 4 (`sprites/`, `ferramentas/` e `saida/`). Na Sprint 6, o protagonista, os peixes, o piso e as paredes são refeitos nas medidas abaixo.

- Escala: 16 px por unidade da Unity, sem suavização.
- Exceção: o mergulhador e as armas, desde o DIVE-106, todos os peixes e inimigos, desde o DIVE-107, o cenário (piso, parede, rocha da base, coral e alga), desde o DIVE-108, o fundo da fase, desde o DIVE-110, e os coletáveis e as bolhas, desde o DIVE-109, têm 32 px por unidade (2 px da imagem por px do jogo). O resto continua a 16.
- Tamanho base: ver "Proporção da fase". Ícones 16x16.
- Contorno: escuro e colorido, de 1 px, `#1b1a33` em personagens, itens e ícones, `#1f1d3d` em tiles e rocha, `#14353d` em plantas. Respingo, bolha e nuvem não têm contorno.
- Luz: de cima, à esquerda. Sombra puxa para o frio (azul e roxo), luz puxa para o quente.
- Pontilhado: só em passagem larga de fundo (céu, água), na matriz 4x4 de `fundo/cenas.py`.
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
| Mergulhador (todas as poses) | quadro 60x44 | 18x20 | 21,12 |
| Peixe passivo | 26x20 | 18x13 | 6,4 |
| Peixe agressivo | 30x24 | 21x16 | 7,4 |

A posição conta do canto de cima, à esquerda, do desenho. Os colisores estão no jogo: o do mergulhador desde o DIVE-51 (o mesmo no DIVE-106) e os dos peixes, com o agressivo B, no DIVE-52. A posição do mergulhador conta do canto do quadro.

- Mergulhador: a arte do usuário (menino ruivo, óculos azuis nos olhos, calção vermelho estampado, descalço), no lugar da Topete desde o DIVE-106. As poses são geradas pelo usuário e só recortadas, alinhadas e reduzidas, sem redesenho, em `mergulhador/base/` (ver `mergulhador/pedido-de-poses.md`). Quadro de 120x88 px na folha (60x44 px do jogo), com o centro do colisor no centro do quadro. A faca tem 24x12 px na folha (12x6 do jogo). A Topete fica em `protagonista/` só como histórico.
- Peixes passivo e agressivo: a arte atual, a 32 px por unidade, fica em `peixes/passivo/` (amarelo listrado) e `peixes/agressivo/` (piranha), com o mesmo colisor. O agressivo abre a boca só ao perseguir. Os outros ficam ao lado, em `peixes/espada/`, `alga-que-puxa/`, `baiacu/`, `enguia/` (com os raios) e `tubarao/` (com o rosto). As medidas de desenho da tabela são as da arte antiga, em px do jogo.
- Peixe agressivo: a medida vem do B (`proporcao/peixe-agressivo-b.txt`). Ele nada baixo ou alto: a base do desenho (contando a ondulação) nunca fica entre 10 e 17 px do chão. Medida no jogo no DIVE-54: nessa faixa a faca não o alcança do chão e o mergulhador não passa por baixo.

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

## Cenário em alta resolução

Aprovado pelo usuário em 26/12/2026 (DIVE-108). Desenho em `cenario/` (`montar.py`), com as grades em `cenario/quadros/` e a comparação com a arte antiga em `cenario/previa/`. A arte antiga, a 16 px por unidade, fica em `cenario/antes/` e serve às prévias de outras pastas.

- Rocha em pedras arredondadas, de tamanhos variados, com luz de cima à esquerda nas duas paredes: uma face não é o espelho da outra. O contorno `#1f1d3d` fica só na borda da água; a junta entre as pedras é mais clara.
- Areia com grão fino, linha de cima cheia e quase reta. Detalhe marcante no tile do meio vira padrão repetido: a conchinha fica só na ponta direita, uma por andar.
- A alga de enfeite são três folhas finas, sem curva fechada nem ventosa, para não se confundir com a alga que puxa. O segundo quadro não é o espelho do primeiro, e o pé não se mexe.
- O `conferir.py` mede as emendas, o alfa, as pontas vazias e o limite de cores. Rode-o depois de mudar um desenho.

Tons fora da paleta de cima, todos entre dois tons dela:

```text
#292848 junta entre pedras
#5d6590 rocha entre sombra e base
#cf9c5a areia entre sombra e base
#f0d28a areia entre base e luz
#cc528a coral entre sombra e base
```

## Panoramas do fundo

Fundo da fase (DIVE-110), a 32 px por unidade. O desenho, as cores e a montagem ficam nos scripts de `panoramas/`, e as peças prontas, em `panoramas/pecas/`. A direção foi escolhida em 26/12/2026, sem a aprovação visual do usuário, que ainda vai ver no jogo.

- São 4 panoramas de 4 andares. Cada um é um desenho só, de 480 px de largura, cortado em fatias de 128 px de altura (176 no andar 1). Uma forma grande atravessa os quatro andares: o recife que desce em encosta, as algas gigantes, a estátua, a água-viva.
- A divisa entre panoramas é a cor lisa `#142f66`: o desenho se desfaz nela em cerca de 26 px. É o que deixa a sequência recomeçar e aparecer espelhada sem emenda. Nada de letra ou símbolo que dependa do lado.
- Nenhuma cor é fixa: cada material é uma tinta e a força dela sobre a água daquele ponto (`base.py`). Assim o desenho fica perto da água do andar.
- Sem contorno. Só personagens, itens e o que está no piso têm contorno: é o que separa a frente do fundo.
- Luz: a água não passa de `#205599` do andar 5 em diante, e os detalhes não passam de L* 45. Quem escurece o fundo é o véu da visão (DIVE-80), e por isso as formas principais precisam ler pela silhueta, não pelo detalhe.
- A luz desce para a direita, nos raios e nos feixes desenhados. Na praia, que usa os raios antigos, ela desce para a esquerda.
- Nos andares 7, 11 e 15 a metade de baixo é calma: é onde aparecem o navio e o baú.
- Cada panorama tem a sua cor: azul-claro no recife, verde-azulado na floresta, azul-violeta na cidade e azul profundo com ciano e violeta no abismo.
- Peixinho de cardume tem a cauda clara e aberta: com a cauda escura ele vira um disco na água funda.
- Rosa forte, vermelho e amarelo ficam para os personagens. A anêmona do fundo é azul ou verde, para não parecer a alga-que-puxa.
- O que se mexe é lento: de 2 a 5 quadros por segundo, e os bichos, no máximo 8 px do jogo por segundo.
- Depois de mudar um desenho, rode o `montar.py`: ele chama o `conferir.py`, que mede as emendas, a luz e o contraste dos personagens.

## Fundo antigo

Aprovado pelo usuário em 16/12/2026 (DIVE-56) e trocado na fase pelos panoramas (DIVE-110). Continua na praia, debaixo da água, e nas prévias. Os desenhos, as cores e a montagem ficam nos scripts de `fundo/`, e as peças prontas, em `fundo/pecas/`.

- Cada andar tem um lugar: recife, ruínas, caverna e abismo. O desenho tem 240 px de largura, com a fase no centro, e 88 px de altura no andar 1 e 64 nos outros.
- Sem contorno. Só personagens, itens e o que está no piso têm contorno: é o que separa a frente do fundo.
- As cores ficam perto da água do andar. Depois de mudar um desenho, rode o `fundo/contraste.py`: a silhueta dos personagens não pode se perder.
- O que se mexe é lento: plantas e fumaça a 2 ou 3 quadros por segundo, cardumes a no máximo 8 px por segundo.
- Os peixinhos têm no máximo 12 px e não usam o vermelho nem o amarelo dos peixes do jogo.
- A claridade dos raios é `#e8faec`, em quatro forças que caem em pontilhado. No jogo a força é multiplicada por 0,6 (`BalancoDaLuz`), porque a Unity mistura transparência em cor linear e deixaria o raio mais claro que o desenho.

Cores de cada andar, além dos três tons da água:

```text
andar 1, recife
  #58b2da recife mais longe
  #4aa6d3 recife longe e rocha luz
  #2f86bb rocha
  #2a7aae rocha sombra
  #7f90c4 coral rosa
  #667fb8 coral rosa sombra
  #9ba5d0 coral rosa luz
  #3ba0b4 coral verde
  #328ba8 coral verde sombra
  #62b6c0 coral verde luz
  #5c8bd0 coral azul
  #4a7abf coral azul sombra
  #7ba6dc coral azul luz
  planta-recife: #3095a8 folha, #2b7f9b folha sombra, #55b2b6 folha luz
  cardume-recife: #2a78ac peixinho, #2a6496 peixinho sombra, #62a5c6 peixinho luz
andar 2, ruínas
  #357fbd templo longe
  #2a6fae templo longe sombra
  #2369a9 morro longe
  #4583b4 pedra
  #336fa3 pedra sombra
  #1f5890 pedra escura
  #5f9bc2 pedra luz
  #2f8596 limo
  #25718a limo sombra
  planta-ruínas: #2f8596 fita, #25718a fita sombra, #469da2 fita luz
  cardume-ruínas: #5c9fca peixinho, #468abc peixinho sombra, #78b2d2 peixinho luz
andar 3, caverna
  #2660a2 claridade
  #2d6cad claridade forte
  #1f5699 pedra longe
  #19417a rocha
  #15386c rocha sombra
  #122f5e rocha escura
  #22508e rocha luz
  planta-caverna: #2b659a raiz, #1f4f84 raiz sombra, #3a7fa6 raiz luz
  cristal: #375fa2 cristal, #284a8a cristal sombra, #4c79b4 cristal luz
  cardume-caverna: #3f78ae peixinho, #31639b peixinho sombra, #5690bd peixinho luz
andar 4, abismo
  #122b5f encosta longe
  #0e2350 encosta
  #0c1d43 encosta escura
  #1b3b75 encosta luz
  #2a4a82 osso
  #1e3a6e osso sombra
  #36588c osso luz
  #2b7d8c luz viva
  #1c4f70 luz viva fraca
  planta-abismo: #1f5674 talo aceso, #1a3f69 talo, #2f8b96 ponta acesa
  fumaça: #1c3d78 fumaça, #18356c fumaça sombra
  cardume-abismo: #2c5490 peixinho, #223f75 peixinho sombra, #3f9aa0 luz do peixinho
```

## Coletáveis e bolhas

Aprovados pelo usuário em 26/12/2026 (DIVE-109). Pérola, coração, bolha grande, estouro, bolhas do nado e falta de ar, a 32 px por unidade. As medidas abaixo são em px da imagem. Desenho em `drops/drops.py`, grades em `drops/quadros/`, quadros e ritmo em `drops/drops.json`, e a comparação com a arte antiga em `drops/previa/`. A arte de 16, que ocupa o mesmo lugar no mundo, fica em `drops/antes/`. Não escurecem com o andar: quem escurece a pérola, o coração e a bolha grande é o véu (DIVE-80). As bolhas do nado, as do aviso de peixe e as da falta de ar ficam por cima dele.

- Pérola: 16x16, 6 cores, corpo cheio com contorno `#1b1a33` de 1 px. A sombra lilás não encosta no contorno: sobra um reflexo na beirada, e a passagem é quente (`#ffe1dc`), como nácar. O contorno e o corpo cheio a separam da areia e das bolhas.
- Coração: 22x20, 6 cores, um quadro só. O balanço é feito por código. É a família do coração do HUD, com brilho `#e8f4f2`.
- Borda clara: 2 px de `#e8f4f2` em volta do contorno do coração. Separa o coração do peixe agressivo e do coral, que não têm essa borda, e mantém a silhueta na água escura, onde o contorno some. Vale só para o coração.
- Bolha grande: 40x40, 5 cores, 4 quadros a 6 por segundo, em laço, sem contorno escuro. O que a separa da água é o anel fechado de `#ffffff`. O vidro é `#3fa9c9` e clareia embaixo à direita (`#7cc4e0`, `#a5ecec`, `#c8f0f5`), com três bolhinhas de ar dentro.
- A bolha grande não pode parecer a água-viva do fundo: o brilho é uma janela curta, nunca um arco longo, e não há violeta nela.
- Estouro: 64x64, 4 quadros a 12 por segundo, uma vez, com o centro da bolha grande. O anel se parte em oito e as bolhinhas de dentro sobem livres.
- Bolhas do nado e do aviso de peixe: anéis vazios de 8, 12 e 16 px, em células de 16x16, mais grossos na diagonal da luz.
- Falta de ar: bolinhas cheias de 10, 8 e 4 px, em células de 12x12, para não parecerem os anéis vazios.
- O `conferir.py`, que o `drops.py` chama, mede a silhueta e o centro contra a arte de 16, as cores, o laço e o contraste com os 16 fundos, sem véu e com véu de 80%.

Tons fora da paleta de cima, cada um entre dois tons dela:

```text
#ab284a coração entre sombra e base
#d6c8e3 pérola entre sombra e base
```

## Praia da abertura

Aprovada pelo usuário em 17/12/2026 (DIVE-44). Desenho e montagem em `praia/praia.py`, e peças prontas em `praia/pecas/`.

- Cenário de 180x400 px em camadas, com as posições e o ritmo em `praia/pecas/praia.json`. Debaixo da superfície aparece o recife do andar 1, lido de `fundo/pecas/`.
- O tom do meio do céu, `#a0dbeb`, é a única cor fora da paleta.

## Navio e baú

Aprovados pelo usuário em 17/12/2026 (DIVE-46). Desenho em `navio/navio.py`, e peças prontas em `navio/pecas/`.

- Navio: 96x46 px, com 10 px livres até o piso de cima. Os quadros já estão escurecidos em 40%, como os enfeites do andar 4.
- Baú: 20x17 px, com as cores puras da paleta. Não escurece. O brilho tem 8 quadros de 26x23 px.
- O navio surge do escuro em pontilhado, em 8 quadros: primeiro um vulto em `#0c1d43`, depois o desenho.
- O coral do piso do andar 4 sai quando o navio aparece, para o baú ficar sozinho.
