# Arte e áudio

De onde vem a arte e o som do jogo, como gerar de novo e como levar para a Unity. As regras de estilo estão em `pixel-art/guia-de-estilo.md`, e as de interface, em [design/guia-de-design.md](../design/guia-de-design.md).

## Unidade e medidas

- 16 pixels da arte por unidade da Unity. As medidas desta página são nessa escala, que chamamos de pixels do jogo.
- Exceção: o mergulhador, as armas, todos os peixes e inimigos (com os raios da enguia e o rosto do tubarão), o cenário (piso, parede, rocha da base, coral e alga), o fundo da fase, os coletáveis e as bolhas têm 2 pixels da imagem para cada pixel do jogo e são importados com Pixels Per Unit 32. Ocupam no mundo o mesmo lugar que ocupariam a 16. As poses do mergulhador são montadas a 6 (96 por unidade) e reduzidas no fim pelo `empacotar.py`: a 96 o mergulhador destoava do resto. O resto da arte continua a 16: a praia, o navio e o baú (DIVE-111), a bolha do escudo e a interface.
- Sprites com Pixels Per Unit 16 (32 nas exceções acima), Filter Mode Point, sem compressão, sem mipmap e malha Full Rect. Quem aplica é o **DeepDiver > Arte > Configurar importação**.
- A área da fase tem 176x320 pixels da arte (11 x 20 unidades). Os 40 pixels de cima são a faixa do HUD.
- O andar 1 tem 80 pixels livres (5 unidades). Os andares 2 a 4 têm 56 (3,5 unidades). Cada piso tem 8 pixels. De um chão ao outro são 64 pixels (4 unidades).
- Cada parede ocupa 6 pixels dentro da área. A água entre as paredes tem 164 pixels (10,25 unidades).
- Em 9:16 a câmera mostra 180x320 pixels; em 9:20, 176x391. Os valores ficam em `Assets/Settings/ConfiguracaoFaseTeste.asset` (veja [balanceamento.md](balanceamento.md#tela-e-câmera)).
- A `CameraVerticalFixa` calcula o tamanho por `max(altura / 2, largura / (2 x aspecto))`. Em telas mais altas que 9:16, a largura manda e sobra água em cima e rocha embaixo. A câmera não passa do fim do desenho de baixo (`sobraEmbaixoEmPixels`: 80 na fase, 40 na praia).
- No HUD e nas telas, 1 pixel da arte vale 2 unidades do Canvas (2 dp em 9:16).

| Peça | Quadro |
|---|---|
| Mergulhador | 120x88 px da imagem (60x44 px do jogo, 3,75 x 2,75 unidades), em grade de 6 colunas. Colisor de 18x20 px do jogo (1,125 x 1,25 unidade) |
| Armas | Arpão de Madeira 34x8, Arpão de Ferro 34x10 e Tridente de Netuno 55x20 px da imagem (2 por pixel do jogo), com o pivô na mão. Aparecem no filho `Visual/DesenhoDaFaca`, que guardou o nome antigo |
| Peixe passivo | 64x48 px da imagem (32x24 px do jogo, 2 x 1,5 unidades), 9 quadros |
| Peixe agressivo | 80x64 px da imagem (40x32 px do jogo, 2,5 x 2 unidades), 15 quadros |
| Peixe-espada | 136x48 px da imagem (4,25 x 1,5 unidades), 9 quadros |
| Alga que puxa | 64x80 px da imagem (2 x 2,5 unidades), 12 quadros, com a base no meio de baixo |
| Baiacu | 160x160 px da imagem (5 x 5 unidades), 19 quadros |
| Enguia | 128x64 px da imagem (4 x 2 unidades), 14 quadros. Raios do choque: 64x112 (2 x 3,5), 3 quadros |
| Tubarão | 192x80 px da imagem (6 x 2,5 unidades), 4 quadros. Rosto do aviso: 64x80 (2 x 2,5), 6 quadros, com a âncora no meio da borda esquerda |
| Piso | 32x16 px da imagem (1 x 0,5 unidade), 3 quadros: meio, ponta esquerda e ponta direita |
| Parede | 16x32 px da imagem (0,5 x 1 unidade), 3 quadros: meio, água à esquerda e água à direita |
| Rocha da base | 32x160 px da imagem (1 x 5 unidades), repete na horizontal |
| Coral e alga | 28x26 e 16x40 px da imagem, com a base no meio de baixo. A alga tem 2 quadros |
| Pérola | 16x16 px da imagem (0,5 x 0,5 unidade) |
| Coração de drop | 22x20 px da imagem (0,69 x 0,63 unidade) |
| Bolha grande de oxigênio | 40x40 px da imagem (1,25 x 1,25 unidade), 4 quadros. Estouro: 64x64 (2 x 2), 4 quadros |
| Bolhas pequenas e de falta de ar | 16x16 e 12x12 px da imagem, 3 desenhos em cada folha. No jogo, o tamanho vem do `Start Size` do Particle System: 0,5 e 0,375 unidade |
| Ícones do HUD | 16x16 px |

## Fontes da arte

Tudo é gerado por scripts Python 3 que usam só a biblioteca padrão. Rode na raiz do projeto.

PowerShell:

```powershell
python -X utf8 -B pixel-art/ferramentas/cenario.py
```

bash (macOS ou Git Bash):

```bash
python3 -X utf8 -B pixel-art/ferramentas/cenario.py
```

No Windows, se o `python` abrir a Microsoft Store, use o caminho completo do interpretador instalado.

### `pixel-art`

| Pasta ou script | O que faz | Grava em |
|---|---|---|
| `pixel-art/sprites/*.txt` | Desenhos em grade de texto, uma letra por pixel, com a paleta no começo | |
| `pixel-art/cenario/montar.py` | Piso, parede, rocha da base, coral e alga, a 32 px por unidade. Roda o `conferir.py` no fim. O `previa.py` monta as pranchas de antes e depois | A própria pasta |
| `pixel-art/ferramentas/cenario.py` | Copia as peças do cenário, dos coletáveis e das bolhas, do fundo, da praia e do navio. Aceita o caminho de um PNG no fim, para uma prévia ampliada | `Assets/Sprites` |
| `pixel-art/ferramentas/personagens.py` | Copia o mergulhador (fase e praia), as armas e os peixes e junta os dados no `pixel-art/animacoes.json` | `Assets/Sprites/Personagens` |
| `pixel-art/ferramentas/sons.py` | Gera os 8 efeitos e o ambiente | `Assets/Audio` |
| `pixel-art/mergulhador/base/` | Mergulhador a partir das imagens geradas pelo usuário (`origem-*.png`): `gerar.py` recorta e alinha as poses sem redesenhar, `previa.py` mostra as animações e `empacotar.py` reduz para 32 por unidade e monta as folhas, a arma, o `animacoes.json` e o `entrada.json` da praia. Os pedidos de imagem ficam em `pixel-art/mergulhador/pedido-de-poses.md` | `pixel-art/mergulhador/base/jogo` |
| `pixel-art/protagonista/animacoes/montar_folhas.py` | Mergulhador antigo (Topete). Não é mais usado pelo jogo | A própria pasta |
| `montar.py` de `passivo/`, `agressivo/`, `espada/`, `alga-que-puxa/`, `baiacu/`, `enguia/` e `tubarao/`, em `pixel-art/peixes/` | Folhas dos peixes e inimigos, a 32 px por unidade. O motor de desenho comum fica em `pixel-art/peixes/comum/` | A própria pasta |
| `pixel-art/peixes/montar_peixes.py` | Folhas antigas do passivo, do agressivo e do espada, a 16 px por unidade, que o jogo não usa mais e que servem a outras prévias. As antigas dos outros ficam em `pixel-art/alga`, `baiacu`, `enguia` e `tubarao` | A própria pasta |
| `pixel-art/panoramas/montar.py` | Os 16 fundos da fase, em 4 panoramas de 4 andares, as peças que se mexem e o `pecas/panoramas.json`, lido pelo **Montar fundo**. O `conferir.py` mede emendas e contraste, e o `previa.py` monta as pranchas | `pixel-art/panoramas/pecas` |
| `pixel-art/fundo/fundo.py` | Fundo antigo da fase, a 16 px por unidade. O jogo só usa dele o recife que aparece debaixo da água na praia; o resto serve às prévias da praia, do menu, das telas e da loja | `pixel-art/fundo/pecas` |
| `pixel-art/praia/praia.py` | Camadas da praia e o `pecas/praia.json`, lido pelo **Montar praia** | `pixel-art/praia/pecas` |
| `pixel-art/navio/navio.py` | Navio, baú e o `pecas/navio.json`, lido pelo **Montar navio e baú** | `pixel-art/navio/pecas` |
| `pixel-art/drops/drops.py` | Pérola, coração, bolha grande, estouro, bolhas pequenas e bolhinhas da falta de ar, a 32 px por unidade. Roda o `conferir.py` no fim, que mede tamanho, cores e contraste com os 16 fundos. O `previa.py` monta as pranchas. As peças de 16 ficam em `antes/` | A própria pasta |
| `pixel-art/cartas/cartas.py` | Ícones das seis cartas do baú e a bolha do escudo | A própria pasta |
| `pixel-art/loja/loja.py` | Os 18 ícones da loja, 16x16: 6 itens em linhas (roupa, respirador, máscara, lanterna, arpão, pés de pato) e 3 níveis em colunas, com a prancha de conferência. O `personagens.py` copia a folha para `Assets/Sprites/Telas/itens-da-loja.png`; o quadro do item i no nível n é i × 3 + n − 1 | A própria pasta |

Os scripts que gravam na própria pasta não tocam em `Assets`. Depois deles, rode o `cenario.py` ou o `personagens.py`, que levam as peças para `Assets/Sprites`.

### `design`

| Script | O que faz | Grava em |
|---|---|---|
| `design/hud/hud.py` | Peças e prévia do HUD (opção A). As medidas ficam em `design/hud/base.py` | `design/hud/pecas` e `design/amostras` |
| `design/hud/oxigenio.py` | Peças da barra de oxigênio (opção B) | `design/hud/pecas` e `design/amostras` |
| `design/hud/para_unity.py` | Copia as peças do HUD que o jogo usa. Grava os algarismos em branco, para a Unity pôr a cor | `Assets/Sprites/Hud` |
| `design/menu/pecas.py` e `menu.py` | Peças, medidas (`pecas/menu.json`) e prévia do menu | `design/menu/pecas` |
| `design/menu/para_unity.py` | Copia as peças do menu | `Assets/Sprites/Menu` |
| `design/telas/pecas.py` e `telas.py` | Peças, medidas (`pecas/telas.json`) e prévia da pausa, vitória e derrota | `design/telas/pecas` |
| `design/telas/para_unity.py` | Copia as peças das telas, das cartas (`carta-*`), da loja (`loja-*`) e do menu, do som e da derrota (`tela-*`, do `menu_e_derrota.py`) | `Assets/Sprites/Telas` |

O `hud.py` usa como fundo duas capturas do jogo que não vão para o git, em `pixel-art/amostra/sprint-6`, e precisa que a pasta `design/amostras` exista. O `para_unity.py` não depende delas.

## Refazer uma peça

| Mudou | Rode | Depois, na Unity |
|---|---|---|
| Tile, rocha, alga ou coral | `pixel-art/cenario/montar.py`, depois `cenario.py` | Configurar importação |
| Armas na mão | `pixel-art/armas/desenho.py`, depois `personagens.py` | Configurar importação e Ligar armas na mão |
| Mergulhador | `gerar.py` e `empacotar.py` em `pixel-art/mergulhador/base`, depois `personagens.py` | Configurar importação, Montar animações e, se a entrada na água mudou, Montar praia |
| Peixe ou inimigo | `montar.py` da pasta dele em `pixel-art/peixes`, depois `personagens.py` | Configurar importação e Montar animações |
| Fundo da fase | `pixel-art/panoramas/montar.py`, depois `cenario.py` | Configurar importação, Montar fundo e Ligar profundidade e descida |
| Praia | `praia.py`, depois `cenario.py` | Configurar importação e Montar praia |
| Navio ou baú | `navio.py`, depois `cenario.py` | Configurar importação e Montar navio e baú |
| Pérola, coração ou qualquer bolha | `drops.py`, depois `cenario.py` | Configurar importação |
| HUD | `hud.py` ou `oxigenio.py`, depois `design/hud/para_unity.py` | Configurar importação e, se uma medida mudou, ajuste `MontarHud.cs` e rode Montar HUD |
| Menu | `pecas.py` e `menu.py`, depois `design/menu/para_unity.py` | Configurar importação e Montar menu |
| Menu com loja, painel de som e derrota | `design/telas/menu_e_derrota.py`, depois `design/telas/para_unity.py` | Configurar importação, Montar menu e Montar telas |
| Telas | `pecas.py` e `telas.py`, depois `design/telas/para_unity.py` | Configurar importação e Montar telas |

## Importar na Unity

- **DeepDiver > Arte > Configurar importação** (`ImportarArte.Importar`) aplica os ajustes de importação, corta as folhas em quadros e monta os atlas `Mar` (fundo da fase), `Fundo`, `Praia`, `Hud`, `Menu` e `Telas` (`*.spriteatlasv2`).
- Imagem nova, ou folha com outro número de quadros: acrescente uma `Folha` na lista de `Assets/Editor/Arte/ImportarArte.cs`. O segundo número é a largura de cada quadro; com 0, a imagem é um sprite só. `borda` é a do 9-slice. Folha em várias linhas leva `altura` (do quadro) e `total` (quantos quadros), numerados da esquerda para a direita e de cima para baixo. `pixelsPorUnidade` muda o PPU da folha. Imagens maiores que 2048 px sobem o limite da textura sozinhas.
- **DeepDiver > Arte > Montar animações** (`MontarAnimacoes.Montar`) lê o `pixel-art/animacoes.json` (quadros, velocidade e posição da arma, em pixels do jogo e com decimais) e atualiza os clips em `Assets/Animacoes`. O Animator Controller só é criado na primeira vez; num peixe com a animação `perseguindo`, o estado `Perseguindo` entra se ainda faltar.
- A Unity reimporta sozinha os arquivos alterados ao voltar para o Editor. O menu é para os ajustes de importação e para imagens novas.
- O batchmode está em [cena-e-editor.md](cena-e-editor.md#batchmode).

### Animações do mergulhador

O `AnimacaoMergulhador` comanda o Animator do filho `Visual`. Só cuida do desenho.

| Animação | Quando toca |
|---|---|
| Parado, Nadando | Apoiado num chão, conforme o estado |
| Bracada | Da braçada, do pulo ou da subida no ar até ele se apoiar ou mudar de sentido |
| Mergulho | Do mergulho ou do deslize para baixo na subida até ele se apoiar ou mudar de sentido |
| Ataque | Uma vez, quando a arma acerta. Outro acerto recomeça |
| Dano | Uma vez, a cada dano. Tem prioridade sobre o ataque |
| Morto | Quando a vida acaba |

Parâmetros: `Movimento` (o enum `MovimentoAnimado`) e os gatilhos `Ataque` e `Dano`. A arma é o sprite `Visual/DesenhoDaFaca`, que a `Arma` troca pelo `desenho` da `ConfigArma`; os clips movem a posição dela quadro a quadro.

O filho `Visual/Bolhas` é um Particle System. O `BolhasMergulhador` solta poucas bolhas nadando, 7 na braçada e 5 a cada dano.

### Azul da falta de ar

O corpo do mergulhador usa `Assets/Materiais/Mergulhador.mat`, com o shader `SpriteComMistura.shader`: o Sprite-Lit-Default da URP 2D com uma mistura de cor por cima. O `AvisoDeFaltaDeAr` muda `_CorDaMistura` e `_ForcaDaMistura` por um `MaterialPropertyBlock`, sem mexer na cor do sprite. As bolhinhas da cabeça usam `FaltaDeAr.mat` e a folha `Assets/Sprites/Efeitos/falta-de-ar-folha.png`.

## Áudio

Os WAV ficam em `Assets/Audio`: 44,1 kHz, 16 bits, mono, gerados pelo `pixel-art/ferramentas/sons.py`. Depois de acrescentar um som, rode **DeepDiver > Arte > Configurar sons**: os efeitos ficam descomprimidos na memória e o ambiente fica em Vorbis.

| Som | Duração | Quando toca |
|---|---|---|
| `bracada` | 0,38 s | Braçada, pulo no andar do topo e subida no ar |
| `mergulho` | 0,5 s | Mergulho e deslize para baixo na subida. Na praia, quando a Topete entra na água |
| `ataque` e `acerto` | 0,13 s e 0,16 s | Juntos, quando a arma acerta. O `ataque` toca baixo, por baixo do `acerto` |
| `dano` | 0,32 s | A cada dano no mergulhador, inclusive o último |
| `perola` | 0,52 s | A cada pérola pega |
| `derrota` | 1,3 s | Quando a vida acaba. A tela de derrota abre perto do fim dele |
| `vitoria` | 0,98 s | Ligado ao `AoVencer`, que não dispara na descida infinita |
| `ambiente` | 12 s | Som de água ao fundo, em laço |

- Todo som sai pelo `SaidaDeSom`. Na fase ele fica no objeto `GerenciadorDeAudio`, junto do `GerenciadorDeAudio`, que ouve os eventos do jogo. Na praia, no objeto `Som`.
- O som de água começa do silêncio a cada cena. Na derrota, ele some; na troca de cena pela cortina, também.
- Na pausa, o efeito que estiver tocando para e volta do mesmo ponto no Continuar, e o som de água baixa para 40% do volume.
- Volumes padrão e tempos ficam em `Assets/Settings/ConfigAudio.asset` (veja [balanceamento.md](balanceamento.md#áudio)).

### Volumes do jogador

O jogador escolhe dois volumes no painel de som do menu, de 5 em 5%. A escolha fica no aparelho com PlayerPrefs:

| Chave | O que guarda |
|---|---|
| `DeepDiver.VolumeDosEfeitos` | Volume dos efeitos, de 0 a 100 |
| `DeepDiver.VolumeDoAmbiente` | Volume do som de água, de 0 a 100 |

Só a `SaidaDeSom` conhece as chaves. Sem escolha guardada, valem os volumes do `ConfigAudio`. Depois de mexer num volume no menu, mudar o asset não faz mais efeito no seu PC: apague as duas chaves com `PlayerPrefs.DeleteKey`. **Edit > Clear All PlayerPrefs** apaga também o total de pérolas.

## Git LFS

Imagens e sons vão pelo Git LFS (`*.png`, `*.wav` e outros binários; veja o `.gitattributes`). Confira com `git lfs ls-files`.
