# Guia de design: DeepDiver

- Plataforma: jogo mobile (Android, só retrato), frame base 360x640 dp (9:16), conferido também em 360x800 (9:20)
- Arquivo do Figma: https://www.figma.com/design/AnUwwqqvyUlBkfpLiNI6Uj
- Biblioteca de componentes: neste arquivo, página `Componentes`. Telas na página `Telas`, tokens em `Fundamentos`
- Situação: HUD aprovado (DIVE-58). As outras telas são amostras à espera da aprovação do usuário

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
- Menu: bloco único, com a base 64 dp abaixo do centro da tela, nas duas proporções.
- Pausa, vitória e derrota: painel de 296 dp de largura no centro da tela.

## Tom do texto

Próximo e curto, em português do Brasil.
