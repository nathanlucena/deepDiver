# Guia de design: DeepDiver

- Plataforma: jogo mobile (Android, só retrato), frame base 360x640 dp (9:16), conferido também em 360x800 (9:20)
- Arquivo do Figma: https://www.figma.com/design/AnUwwqqvyUlBkfpLiNI6Uj
- Biblioteca de componentes: neste arquivo, página `Componentes`. Telas na página `Telas`, tokens em `Fundamentos`
- Situação: HUD (DIVE-58), menu inicial (DIVE-39), vitória, derrota e pausa (DIVE-37, 38 e 40) aprovados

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

- HUD (opção A, aprovada em 16/12/2026, DIVE-58): faixa de 40 px de arte (80 dp) no topo da área segura, sobre a água. Vida e peixes à esquerda, pausa e pérolas à direita, combo no centro. Cada item numa placa opaca `placa-hud`. Só a pausa recebe toque, em 56x52 dp. Desenho e peças em `design/hud/`.
- Combo: aparece no 2. Barra de 2 s em 4 casas de 0,5 s. Níveis em 2, 5 e 10: placa escura, laranja e dourada. Aro branco no último 0,5 s.
- Menu: ver "Menu inicial".
- Pausa, vitória e derrota: ver "Vitória, pausa e derrota".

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

Aprovadas pelo usuário em 18/12/2026 (DIVE-37, 38 e 40), com os textos A: vitória "Parabéns!" / "Você achou o baú do navio!", derrota "Que pena!" / "Os peixes venceram desta vez.", pausa "Pausa". O voltar do Android na pausa funciona como Continuar. Desenho, peças e medidas em `design/telas/` (`pecas/telas.json`); prévia em `design/telas/previa.html`.

- Painel do menu (9 fatias) com 296 dp de largura, centrado na tela inteira. Véu `veu` a 72% por cima da fase e do HUD.
- Ordem dos botões igual nas três: o principal em cima, laranja, 264x64 dp; os outros embaixo, azuis, 264x56 dp, com 12 dp entre eles. Menu sempre por último.
- Título com a letra dos botões em traço de 3 px (30 dp de altura da letra), em `texto-destaque`. Frase, rótulos e aviso na letra pequena de 7 px do menu.
- Pérolas: rótulo à esquerda, pérola e número à direita, com os algarismos de 10 px do HUD. Fase até 999 (com +), total até 99999.
- Pausa: aviso de pérolas entre Continuar e Recomeçar, só quando a fase tem pérolas. Sem confirmação em Recomeçar e Menu.
- Entrada: véu em 0,15 s, painel sobe 12 dp e aparece em 0,2 s. Os botões só valem depois. Saída (só no Continuar) em 0,15 s.
