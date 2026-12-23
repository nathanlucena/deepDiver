# Guia de design: DeepDiver

- Plataforma: jogo mobile (Android, só retrato), frame base 360x640 dp (9:16), conferido também em 360x800 (9:20)
- Arquivo do Figma: https://www.figma.com/design/AnUwwqqvyUlBkfpLiNI6Uj
- Biblioteca de componentes: neste arquivo, página `Componentes`. Telas na página `Telas`, tokens em `Fundamentos`
- Situação: HUD (DIVE-58), barra de oxigênio (DIVE-68), menu inicial (DIVE-39), vitória, derrota e pausa (DIVE-37, 38 e 40) e escolha das cartas do baú (DIVE-75) aprovados

## Medidas

- 1 px de arte = 2 dp em 9:16 (a câmera mostra 180x320 px). Em 9:20, cerca de 2,05 dp (176x391 px).
- Ícones de 16x16 px, mostrados a 32x32 dp, em alvo de toque de pelo menos 48x48 dp.
- Espaçamento: base 4 (4, 8, 12, 16, 24, 32 dp). Botão principal com 64 dp de altura, os outros com 56 dp.
- Cantos e contornos em passos de 2 dp, para seguir a grade da arte. Sem cantos arredondados.

## Cores

Saem da paleta da Sprint 4. As telas usam só a coleção `Cores`, que aponta para `Primitivos`.

| Uso | Variável | Cor |
| --- | --- | --- |
| Ação principal | `acao` | #EE7A32, com texto `texto-sobre-acao` #1B1A33 (6,0:1) |
| Ação secundária | `secundaria` | #205599, com texto #E8F4F2 (6,6:1) |
| Painel | `painel` | #173875, com texto #E8F4F2 (10,0:1) |
| Texto secundário | `texto-secundario` | #A5ECEC (8,5:1 sobre o painel) |
| Título de painel | `texto-destaque` | #F9E6A6 (9,1:1 sobre o painel) |
| Contorno e placas do HUD | `contorno`, `placa-hud` | #1B1A33 |
| Véu sobre a fase parada | `veu` | #102654 a 72% |

## Tipografia

Jersey 10, do Google Fonts, com licença SIL Open Font License 1.1 (uso comercial e inclusão no jogo permitidos, com o texto da licença junto). Só estes quatro tamanhos, que mantêm o traço da letra na grade da arte:

| Estilo | Tamanho e linha | Traço |
| --- | --- | --- |
| Título do jogo | 74,67 / 80 dp | 4 px de arte |
| Título de painel | 56 / 60 dp | 3 px |
| Botão e número | 37,33 / 40 dp | 2 px |
| Rótulo e texto | 18,67 / 20 dp | 1 px |

## Posição na tela

- HUD (opção A, aprovada em 16/12/2026, DIVE-58): faixa de 40 px de arte (80 dp) no topo da área segura, sobre a água. Vida e oxigênio à esquerda, peixes, pausa e pérolas à direita, combo no centro (os peixes mudaram de lado no DIVE-68). Cada item numa placa opaca `placa-hud`. Só a pausa recebe toque, em 56x52 dp. Desenho e peças em `design/hud/`.
- Oxigênio: ver "Barra de oxigênio".
- Combo: aparece no 2. Barra de 2 s em 4 casas de 0,5 s. Níveis em 2, 5 e 10: placa escura, laranja e dourada. Aro branco no último 0,5 s.
- Menu: ver "Menu inicial".
- Pausa, vitória e derrota: ver "Vitória, pausa e derrota".

## Barra de oxigênio

Opção B, aprovada pelo usuário em 21/12/2026 (DIVE-68). Desenho e medidas em `design/hud/oxigenio.py` (`OXI`), e peças em `design/hud/pecas/oxigenio-*.png`. Medidas em px de arte: x, y, largura, altura.

| Parte | Conta do canto | Medida |
| --- | --- | --- |
| Placa do oxigênio | da área segura | 2, 21, 50, 18 |
| Bolha | da placa | 0, 1, 16, 16 |
| Trilho e parte cheia | da placa | 16, 4, 33, 10 |
| Parte cheia no alerta | da placa | 17, 5, 31, 8 |
| Risco de 25% | do trilho | 8, 0, 1, 10 |
| Placa dos peixes | da área segura | 123, 2, 34, 18 |

- Placa dos peixes: fica à esquerda da pausa, presa à borda direita (23 px até a borda), com o ícone em 1, 1 e o número em 18, 4. Ela entra 5 px na área de toque da pausa e não pode bloquear o toque.
- Preenchimento: sempre a fração `Atual / Máxima`, em pixels inteiros. Normal: 33 px vezes a fração. Alerta: 31 px vezes a fração, com pelo menos 1 px enquanto houver ar.
- Normal, de 25% para cima: azul #7CC4E0, luz #C8F0F5 em cima (2 px), sombra #4FB4E0 embaixo (1 px), trilho #34345C e risco #1B1A33 no limite de 25%.
- Alerta, abaixo de 25% da máxima: o risco some e o trilho vira #1B1A33 com borda #D9304A. Pisca em dois momentos de 0,25 s: vermelho #D9304A com luz #FF7A5C; depois vermelho claro #FF7A5C, com aro #E8F4F2 em volta da placa.
- Vazia: não pisca. Trilho do alerta sem a parte cheia, e a bolha apagada (#8FA3B8 e #34345C).
- Contraste: azul no trilho 6,0:1, vermelho no trilho do alerta 3,6:1, vermelho claro 6,6:1, bolha 8,7:1. No trilho normal o vermelho ficaria em 2,5:1, por isso ele escurece.

- Corações acima de 3 (aprovado em 22/12/2026, Sprint 10, para o Coração de Coral): até 3 inteiros; 4 e 5 sobrepostos, a cada 12 e 9 px, o da direita por cima; de 6 a 10, um coração (cheio com vida, vazio sem) e o número "8/10" em 10 px, como a placa dos peixes, com a barra `barra-10px`. A placa vai de 50 a 54 px e não chega ao combo (x 60). Desenho em `design/hud/coracoes.py`.

Propostas, ainda sem aprovação:

- Respirador (decisão na Sprint 12): placa, trilho e parte cheia crescem 2 px por nível, de 50 px em 100 até 56 px em 160.

## Tom do texto

Próximo e curto, em português do Brasil.

## Menu inicial

Opção A, com o logo desenhado, aprovada pelo usuário em 17/12/2026 (DIVE-39). Desenho, peças e medidas em `design/menu/` (`pecas/menu.json`). A opção B continua no script só como registro.

- Bloco único no céu, com a base 64 dp abaixo do centro da tela em qualquer proporção. Em 9:16 sobram 32 dp entre o bloco e um recorte de 32 dp.
- Logo em duas linhas, com traço de 6 dp. Jogar com 248x64 dp. Os dois volumes ficam lado a lado, num painel de 328x76 dp.
- Rótulos e porcentagem: letra própria de 7 px de arte (14 dp), com traço de 1 px. A Jersey 10 de 18,67 dp cai entre os pixels da arte.
- Volume: passo de 5%. Arrastando, o punho cresce e fica creme, e a porcentagem também. Em 0%, o ícone fica cinza e ganha um X.
- Jogar: o menu some em 0,25 s, subindo 24 dp e ficando transparente, enquanto a Topete salta.
- Ícones de som em `pixel-art/icones/som-efeitos.txt` e `som-ambiente.txt`.

## Vitória, pausa e derrota

Aprovadas pelo usuário em 18/12/2026 (DIVE-37, 38 e 40), com os textos A: vitória "Parabéns!" / "Você achou o baú do navio!", derrota "Que pena!" / "Os peixes venceram desta vez.", pausa "Pausa". O voltar do Android na pausa funciona como Continuar. Na descida infinita a vitória não abre: o baú guarda as pérolas e a partida segue. A tela continua na cena e no desenho. Desenho, peças e medidas em `design/telas/` (`pecas/telas.json`); prévia em `design/telas/previa.html`.

- Painel do menu (9 fatias) com 296 dp de largura, centrado na tela inteira. Véu `veu` a 72% por cima da fase e do HUD.
- Ordem dos botões igual nas três: o principal em cima, laranja, 264x64 dp; os outros embaixo, azuis, 264x56 dp, com 12 dp entre eles. Menu sempre por último.
- Título com a letra dos botões em traço de 3 px (30 dp de altura da letra), em `texto-destaque`. Frase, rótulos e aviso na letra pequena de 7 px do menu.
- Pérolas: rótulo à esquerda, pérola e número à direita, com os algarismos de 10 px do HUD. Fase até 999 (com +), total até 99999.
- Pausa: aviso de pérolas entre Continuar e Recomeçar, só quando há pérolas em risco (as pegas desde o último baú, que se perdem ao sair). Sem confirmação em Recomeçar e Menu.
- Entrada: véu em 0,15 s, painel sobe 12 dp e aparece em 0,2 s. Os botões só valem depois. Saída (só no Continuar) em 0,15 s.

## Escolha das cartas do baú

Aprovada pelo usuário em 22/12/2026 (DIVE-75). Desenho, peças e medidas em `design/telas/cartas.py` (`pecas/cartas/cartas.json`). Usa o painel, o véu, o título "Tesouro!" e o botão azul das telas de vitória, pausa e derrota.

- Título "Tesouro!" e a frase "Escolha uma carta." na letra pequena, em branco.
- De 1 a 3 cartas, uma embaixo da outra (lado a lado, com 148 px de painel, os nomes e efeitos não cabiam). Cada carta é o botão azul inteiro, 264x84 dp, com 12 dp entre elas. Pressionada, o conteúdo desce 1 px.
- Na carta: o ícone de 16x16 num quadro claro `branco` de 20x20 com contorno, e três linhas na letra pequena: o nome em `texto-destaque`, o nível em `texto-secundario` ("nível I", ou "nível I > II" na carta que o jogador já tem) e o efeito do nível que ela dá, em branco.
- Efeitos: Coração de Coral "+1 de vida, cura 1" a "+5"; Maré Rápida "recarga -10%" a "-50%"; Concha Ímã "ímã de 0,5 corpo", "1 corpo", "1,5 corpo", "2,5 corpos" e "meio andar"; Bolha Escudo "1 golpe a cada 30 s" a "10 s"; Guelras "oxigênio dura +15%" a "+75%"; Ostra da Sorte "pérola dupla +10%" a "+50%".
- Sem botão de pular. A pausa e o voltar do Android não abrem por cima.
- Contraste na carta azul: nome 6,0:1, efeito 6,6:1, nível 5,6:1. Contorno dos ícones no quadro claro 15,0:1.

## Loja

Aprovada pelo usuário em 23/12/2026 (DIVE-82). Desenho, peças e medidas em `design/telas/loja.py` (`pecas/loja/loja.json`). Preços e barras aprovados em 23/12/2026; no jogo vêm da `ConfigLoja`.

- Painel do menu com 328x580 dp sobre a Praia, com o véu `veu` a 72% e o bloco do menu escondido. Fica centrado na área segura, e não na tela inteira como os outros: em 9:16 sobram 14 dp em cima e embaixo. Mesmo tamanho e posição nas duas abas.
- Cabeçalho das duas abas: voltar de 48x48 dp (toque de 68x66 dp), título "Loja" e o total com a pérola à direita, em `texto-destaque`, até 99999. O voltar do Android faz o mesmo.
- Abas "Itens" e "Armas": 150x48 dp, toque de 154x52 dp. A ativa é creme com texto escuro, 4 dp mais alta e emendada numa faixa creme; a outra é azul com texto claro. Pressionada, o texto desce 1 px. A loja abre em Itens.
- Comprar, nas duas abas: botão de 108x48 dp (toque de 116x56 dp) com a pérola e o preço, até 9999. Comprável em laranja; pressionado, o conteúdo desce 1 px; pérolas insuficientes em #34345C com pérola e preço em #8FA3B8, sem toque. A compra vale no primeiro toque, sem confirmação.

Aba Itens (Roupa, Respirador, Máscara, Lanterna e Pés de pato), sem rolagem:

- Linhas de 304x80 dp com 6 dp entre elas, em placa escura #102654.
- Cada linha mostra o que a compra dá: ícone (no quadro claro das cartas) e nome do próximo nível. Embaixo, o que muda ("Oxigênio") e o valor de agora, em `texto-secundario`, seguido do valor depois da compra, em #FFB84D: "120 > 140". Sem o item, a água turva, a escuridão e a velocidade dizem "normal".
- Nível: três quadrados embaixo do ícone. Cheio é o que o jogador tem, contorno dourado é o que a compra dá, contorno cinza é o que vem depois. No nível máximo não há botão: aparecem "Máximo", o ícone e o nome do nível 3 e só o valor atual.
- Velocidade em porcentagem sobre o nado sem pé de pato (2,5): +6%, +12% e +18%.

Aba Armas (Arpão de Madeira, Arpão de Ferro e Tridente de Netuno):

- Um cartão de 304x106 dp por arma, com 6 dp entre eles: ícone, nome e as barras Rapidez e Alcance, de 1 a 5, montadas com `barra-cheia` e `barra-vazia`. Recarga mais curta é barra de Rapidez maior; "Velocidade" fica só para o nado, nos pés de pato. A barra Dano saiu porque todo inimigo morre com 1 golpe; volta quando existir um que aguente mais.
- Compra em qualquer ordem e troca de graça. A arma comprada já entra em uso. Em uso: borda creme, sinal de certo e "Em uso", sem botão. Comprada: botão azul "Usar". As outras: o botão de comprar.
- Quadro do ícone em #2873B5, e não no claro, porque as pontas claras do tridente sumiam.
- Cabem 4 armas sem rolagem. Da quinta em diante a lista rola na vertical, abaixo das abas, com uma barra fina à direita.

Contraste: nome 11,8:1, valor de agora 11,1:1, valor de depois 8,6:1, preço no laranja 6,0:1, preço desabilitado 4,5:1, aba ativa 13,6:1, aba parada e "Usar" 6,6:1, "Em uso" 11,8:1, pontas do tridente no quadro 5,0:1.
