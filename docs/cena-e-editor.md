# Cena e Editor

Os menus **DeepDiver** do Editor, a ordem de rodar, o batchmode e como as cenas estão montadas.

## Menus DeepDiver

Todos ficam em `Assets/Editor`, no namespace `DeepDiver.EditorTools`. Cada um pode rodar de novo, pelo menu ou em batchmode com `-executeMethod`.

### Configuração

| Menu | Método | O que faz |
|---|---|---|
| DeepDiver > Configuração > Player Settings do Android | `DeepDiver.EditorTools.ConfigurarBuildAndroid.Configurar` | Nome `DeepDiver`, pacote `com.nathanlucena.deepdiver`, só retrato, IL2CPP, ARM64 e Android 8.0 (API 26) no mínimo. Não troca a plataforma nem gera build |
| DeepDiver > Configuração > Camadas e matriz de colisão 2D | `DeepDiver.EditorTools.ConfigurarFisica2D.Configurar` | Camadas 6 a 11 e a matriz de colisão (veja [arquitetura.md](arquitetura.md#camadas-e-colisão-2d)) |
| DeepDiver > Configuração > Cenas do build | `DeepDiver.EditorTools.ConfigurarCenasDoBuild.Configurar` | Põe `Praia` e `Fase_Teste` no começo da lista de cenas do build. Outras cenas da lista ficam no fim |

### Arte

| Menu | Método | O que faz |
|---|---|---|
| DeepDiver > Arte > Configurar importação | `DeepDiver.EditorTools.ImportarArte.Importar` | 16 pixels por unidade (32 no mergulhador, nas armas, nos peixes e inimigos, no cenário, no fundo da fase, na praia e no navio), Point, sem compressão, corta as folhas em quadros e monta os atlas de `Mar`, `Praia`, `Hud`, `Menu` e `Telas`. Rode depois de acrescentar uma imagem ou mudar o número de quadros |
| DeepDiver > Arte > Configurar sons | `DeepDiver.EditorTools.ImportarSons.Importar` | Efeitos descomprimidos na memória e o ambiente em Vorbis. Rode depois de acrescentar um som em `Assets/Audio` |
| DeepDiver > Arte > Montar animações | `DeepDiver.EditorTools.MontarAnimacoes.Montar` | Cria ou atualiza os clips a partir de `pixel-art/animacoes.json`. O Animator Controller só é criado na primeira vez; depois, edite-o na janela Animator. O estado `Perseguindo` do peixe agressivo entra se ainda faltar |
| DeepDiver > Inimigos > Ligar animação do peixe agressivo | `DeepDiver.EditorTools.LigarPeixeAgressivo.Ligar` | Liga no `PeixeAgressivo` o Animator do filho `Visual`. Rodar de novo não muda nada |

### Cena

| Menu | Método | O que faz |
|---|---|---|
| DeepDiver > Cena > Criar Fase_Teste | `DeepDiver.EditorTools.CriarFaseTeste.Criar` | Cria a cena com câmera, luz, limite da água, paredes, chão dos 4 andares e fundo. Não sobrescreve a cena se ela existir |
| DeepDiver > Cena > Montar andares e paredes | `DeepDiver.EditorTools.MontarAndares.MontarNaFaseTeste` | Repinta o chão, as paredes e os enfeites a partir das alturas do componente `Fase` e posiciona o limite de cima da água. Pintura feita à mão nesses Tilemaps se perde |
| DeepDiver > Cena > Montar fundo | `DeepDiver.EditorTools.MontarFundo.MontarNaFaseTeste` | Refaz os 16 prefabs de `Assets/Prefabs/Fundo` pelo `panoramas.json`, apaga e refaz `Fase/Fundo` com os 4 primeiros e ajusta a cor de fundo da câmera. Rode depois o Ligar profundidade e descida |
| DeepDiver > Cena > Montar navio e baú | `DeepDiver.EditorTools.MontarNavio.Montar` | Cria ou ajusta o prefab `NavioComBau` pelo `navio.json` e põe o `ChegadaAoBau` no objeto `GerenciadorDaFase`. Os tempos, o andar e a distância ficam como estão no Inspector |
| DeepDiver > Cena > Ligar profundidade e descida | `DeepDiver.EditorTools.LigarDescida.LigarNaFaseTeste` | Põe `ProfundidadeDaPartida` e `DescidaDosAndares` no `GerenciadorDaFase` e liga quem os usa, inclusive o `ChegadaAoBau` |
| DeepDiver > Cena > Ligar respiração | `DeepDiver.EditorTools.LigarRespiracao.LigarNaFaseTeste` | Põe a `Respiracao` no `GerenciadorDaFase` e cria a `ConfigRespiracao` se ela não existir. Os valores da config ficam como estão |
| DeepDiver > Cena > Ligar bolhas de oxigênio | `DeepDiver.EditorTools.LigarBolhas.LigarNaFaseTeste` | Monta o prefab `BolhaDeOxigenio` e põe o `SoltadorDeBolhas` no `GerenciadorDaFase` |
| DeepDiver > Cena > Ligar coração e pérola dupla | `DeepDiver.EditorTools.LigarDrops.LigarNaFaseTeste` | Monta o prefab `Coracao`, cria a `ConfigDrops` se ela não existir e põe o `DropsDaFase` no objeto do `Combo` |
| DeepDiver > Cena > Ligar cartas do baú | `DeepDiver.EditorTools.LigarCartas.LigarNaFaseTeste` | Cria a `ConfigCartas` se ela não existir, põe a `ConchaIma` e a `BolhaEscudo` no prefab do mergulhador e põe as `CartasDaPartida` e os `EfeitosDasCartas` no objeto do `GerenciadorDaFase`, ligados à vida do mergulhador, à `Arma`, à `Respiracao` e ao `DropsDaFase` |
| DeepDiver > Cena > Ligar escuridão por ciclo | `DeepDiver.EditorTools.LigarVisao.LigarNaFaseTeste` | Cria a `ConfigVisao` se ela não existir, põe o `VeuDaVisao` na câmera (filho `VeuDaVisao`, com os véus `Escuro` e `Turvo`) e o `AcimaDoVeu` nos prefabs do mergulhador, do aviso de peixe e da alga que puxa (sempre; a alga escurece pela cor) e da enguia (só os raios, no choque) |
| DeepDiver > Cena > Conferir escuridão por ciclo | `DeepDiver.EditorTools.LigarVisao.Conferir` | Confere os degraus, os tetos e os redutores e escreve `ok` ou `FALHA` no Console, com o prefixo `[Visao]`. Não mexe na cena |
| DeepDiver > Cartas > Conferir sorteio | `DeepDiver.EditorTools.LigarCartas.Conferir` | Testa as regras do sorteio com mil sorteios por caso e os números das seis cartas e escreve `ok` ou `FALHA` no Console, com o prefixo `[Cartas]`. Não mexe na cena |
| DeepDiver > Cena > Ligar aviso de falta de ar | `DeepDiver.EditorTools.LigarFaltaDeAr.LigarNaFaseTeste` | Põe no prefab do mergulhador o `Mergulhador.mat`, as bolhinhas da cabeça e o `AvisoDeFaltaDeAr`, e liga o aviso na cena. A cor, as forças e o ritmo ficam como estão no Inspector |
| DeepDiver > Cena > Montar HUD | `DeepDiver.EditorTools.MontarHud.MontarNaFaseTeste` | Monta o Canvas `Hud`, a área segura, o combo, a vida, o oxigênio, os peixes e as pérolas. Reaproveita os objetos que já existem |
| DeepDiver > Cena > Montar telas | `DeepDiver.EditorTools.MontarTelas.MontarNaFaseTeste` | Monta o botão de pausa no HUD, a pausa, a vitória e a cortina de saída pelo `telas.json`, a derrota pelo `menu-s12.json` e a escolha das cartas do baú pelo `pecas/cartas/cartas.json`. Precisa das `CartasDaPartida` na cena (Ligar cartas do baú). Põe o `tempoParaRecomecar` do `GerenciadorDaFase` em 0 |
| DeepDiver > Cena > Montar praia | `DeepDiver.EditorTools.MontarPraia.Montar` | Cria a cena `Praia` na primeira vez. Depois, refaz só `Praia/Cenario` e ajusta a Topete pelo `praia.json` e pelo `entrada.json` |
| DeepDiver > Cena > Montar menu | `DeepDiver.EditorTools.MontarMenu.Montar` | Monta na `Praia` o menu, o painel de som, o toque, o som e a passagem para a fase pelo `menu-s12.json` e pelo `menu.json`, e acerta as cenas do build |
| DeepDiver > Loja > Montar loja na praia | `DeepDiver.EditorTools.MontarLoja.Montar` | Monta na `Praia` a tela da loja pelo `pecas/loja/loja.json`, com um cartão por arma da `ConfigLoja`, e a liga no botão Loja do menu. Precisa do menu na cena (Montar menu) |
| DeepDiver > Loja > Ligar armas na mão | `DeepDiver.EditorTools.LigarArmas.Ligar` | Põe em cada `ConfigArma` o desenho da arma e deixa o prefab do mergulhador com a inicial. Arma nova precisa de uma linha na lista `Desenhos` |
| DeepDiver > Loja > Ligar itens na partida | `DeepDiver.EditorTools.LigarItens.LigarNaFaseTeste` | Põe os `ItensNaPartida` no objeto do `GerenciadorDaFase`, ligados à `Vida`, à `Arma`, à `Respiracao`, ao `VeuDaVisao` e ao mergulhador |

### Ordem de rodar

A `Fase_Teste` e a `Praia` versionadas já estão montadas. Os menus servem para refazer uma parte depois de mudar arte, alturas ou medidas. Nenhum menu cria do zero o `GerenciadorDaFase`, o `Combo`, o `PosicionadorDePeixes` ou o mergulhador da cena.

Quando precisar rodar vários, siga esta ordem:

1. **Configuração**: Player Settings do Android, Camadas e matriz de colisão 2D, Cenas do build.
2. **Arte**: Configurar importação, Configurar sons, Montar animações.
3. **Cenário**: Montar andares e paredes, depois Montar fundo.
4. **Baú**: Montar navio e baú.
5. **Regras**: Ligar profundidade e descida (depois dos passos 3 e 4), Ligar respiração.
6. **Itens e aviso**: Ligar bolhas de oxigênio, Ligar coração e pérola dupla, Ligar cartas do baú, Ligar aviso de falta de ar, Ligar escuridão por ciclo (depois de Configurar importação e de Ligar respiração), Ligar itens na partida (por último).
7. **Interface da fase**: Montar HUD (depois de Ligar profundidade e descida e Ligar respiração), depois Montar telas (depois de Ligar cartas do baú).
8. **Praia**: Montar praia, Montar menu, depois Montar loja na praia.

Os menus escrevem no Console, com o prefixo `[DeepDiver]`, o que fizeram e o que faltou na cena.

## Batchmode

O batchmode só funciona com a Unity fechada para este projeto. Confira antes:

PowerShell:

```powershell
Get-Process Unity -ErrorAction SilentlyContinue
```

macOS:

```bash
pgrep -x Unity
```

Sem resultado, a Unity está fechada. Rode um método por vez:

PowerShell:

```powershell
& "C:\Program Files\Unity\Hub\Editor\6000.7.0f1\Editor\Unity.exe" -batchmode -nographics -quit `
  -projectPath "C:\caminho\para\deepDiver" `
  -executeMethod DeepDiver.EditorTools.ImportarArte.Importar `
  -logFile "C:\caminho\para\deepDiver\Logs\batch.log"
```

Git Bash:

```bash
"/c/Program Files/Unity/Hub/Editor/6000.7.0f1/Editor/Unity.exe" -batchmode -nographics -quit \
  -projectPath "C:/caminho/para/deepDiver" \
  -executeMethod DeepDiver.EditorTools.ImportarArte.Importar \
  -logFile "C:/caminho/para/deepDiver/Logs/batch.log"
```

macOS:

```bash
/Applications/Unity/Hub/Editor/6000.7.0f1/Unity.app/Contents/MacOS/Unity -batchmode -nographics -quit \
  -projectPath "$HOME/caminho/para/deepDiver" \
  -executeMethod DeepDiver.EditorTools.ImportarArte.Importar \
  -logFile "$HOME/caminho/para/deepDiver/Logs/batch.log"
```

Troque o `-executeMethod` pelo método da tabela. Confira o resultado no `Logs/batch.log`: procure as linhas `[DeepDiver]` e `error CS`.

## Mapa de controles

`Assets/Input/Controles.inputactions`, mapa **Jogo**. A classe gerada é `DeepDiver.Entrada.Controles` (`Assets/Input/Controles.cs`).

| Ação | Tipo | Toque | Teclado e mouse |
|---|---|---|---|
| `PosicaoToque` | Value (Vector2) | `<Touchscreen>/primaryTouch/position` | `<Mouse>/position` |
| `PressaoToque` | Button | `<Touchscreen>/primaryTouch/press` | `<Mouse>/leftButton` |
| `Direcao` | Value (Vector2, composto 2D) | não tem | Setas |
| `Acao` | Button | não tem | Espaço |
| `DeslizeEsquerda`, `DeslizeDireita`, `DeslizeCima`, `DeslizeBaixo` | Button | não tem | Uma seta cada |

- Esquemas de controle: `Toque` e `TecladoMouse`. Active Input Handling: Input System Package (New).
- O `InputGestos` usa as ações `Deslize...` para as setas, e não a `Direcao`: assim cada aperto é um gesto, mesmo com outra seta já pressionada.
- Com **Log De Teste** ligado no `InputGestos` (objeto `Gestos`), o Console mostra cada gesto (`[Gestos] Deslize: Cima`).
- Nenhuma peça do HUD tem **Raycast Target**, menos o botão de pausa. O `InputGestos` ignora o dedo que começa sobre a interface, então uma peça com Raycast Target criaria uma área sem deslize.

## Fase_Teste

### Andares e paredes

O chão e as paredes são Tilemaps em grades separadas:

| Grade | Célula | Tilemaps |
|---|---|---|
| `Fase/Grade` | 1 x 0,5 unidade (tile de 32x16 px) | `Chao_Andar_1` a `Chao_Andar_4` (camada `Chao`) e `Enfeites` |
| `Fase/Paredes` | 0,5 x 1 unidade (tile de 16x32 px) | `Parede_Esquerda` e `Parede_Direita` (camada `Parede`) |

- As alturas ficam na lista **Alturas Dos Andares** do componente `Fase`: 2,5; -1,5; -5,5 e -9,5, do topo ao fundo. Use múltiplos de 0,5. A descida pede a mesma distância entre todos (hoje 4).
- O chão de cada andar tem o próprio colisor. Os andares 1 a 3 têm o `PlataformaAndar`, que abre o chão só para o corpo que pediu. O do fundo não abre.
- O piso e a parede são Rule Tiles (`Assets/Tiles/Piso.asset` e `Parede.asset`) com meio e duas pontas. O colisor é a célula inteira.
- O cenário escurece com a profundidade por uma tinta azulada nos tiles: 0%, 12%, 26% e 40% do andar 1 ao 4. Os valores e a posição das algas e dos corais ficam no começo de `Assets/Editor/Cena/MontarAndares.cs`.
- O objeto `Superficie` é o limite de cima da água: um Box Collider 2D sem desenho, para o mergulhador não entrar na faixa do HUD.
- Para mudar a altura de um andar: edite a lista, rode **Montar andares e paredes** e depois **Montar fundo**. Se mexer no andar 1, ajuste a posição do `Mergulhador` na cena.

### Fundo

São 16 fundos, um por andar, em 4 panoramas de 4 andares: cada panorama é um desenho só, que continua de um andar para o outro. `Fase/Fundo` é só desenho, sem colisor.

| Andares | Panorama |
|---|---|
| 1 a 4 | Encosta do recife |
| 5 a 8 | Floresta de algas gigantes |
| 9 a 12 | Cidade perdida |
| 13 a 16 | Abismo vivo |

Do andar 17 em diante a sequência recomeça do 5, para nunca voltar à água clara: a primeira volta vem espelhada, a segunda não, e assim por diante (`DescidaDosAndares.MoldeDoAndar`).

Cada andar é um prefab, `Assets/Prefabs/Fundo/Fundo_Andar_01` a `16`, com a origem no meio da fase, na altura do chão do andar. A cena tem os 4 primeiros; os outros entram na descida.

| Peça | O que faz | Componente |
|---|---|---|
| `Fatia` | O pedaço do panorama daquele andar | |
| `Acima` | Água lisa acima do andar 1, atrás do HUD | |
| Plantas e outras peças animadas | Trocam de quadro no lugar | `QuadrosEmLaco` |
| Cardumes | Atravessam a tela, somem atrás de uma parede e voltam pela outra | `QuadrosEmLaco` e `NadoDoCardume` |
| `Raio` | Raios de luz que balançam devagar | `BalancoDaLuz` |
| `Base` | Rocha embaixo da fase. Fica na cena, fora dos prefabs | |

Os componentes usam o tempo do jogo: na pausa tudo para. **Montar fundo** volta os valores ao `panoramas.json`; para guardar uma mudança, altere os scripts de `pixel-art/panoramas` e refaça (veja [arte-e-audio.md](arte-e-audio.md)). Na descida, a `DescidaDosAndares` cria o fundo do andar novo pelo prefab do número dele.

### Navio e baú

`Assets/Prefabs/NavioComBau.prefab` é só desenho. A origem é o meio da fase, na altura do chão do andar.

- `Navio` surge em 8 quadros e para no último (`QuadrosUmaVez`). Os quadros já vêm com o tom do andar 4: deixe a cor do Sprite Renderer em branco.
- `Bau` brilha em laço (`QuadrosEmLaco`), na frente dos enfeites e atrás dos peixes e do mergulhador.

As regras do baú estão em [jogabilidade.md](jogabilidade.md#baú).

### HUD

| Objeto | O que faz |
|---|---|
| `Hud` | Canvas por cima do jogo. 1 pixel da arte vale 2 unidades do Canvas (`PixelDaArte.Unidades`) |
| `Hud/AreaSegura` | `AreaSegura` ajusta o painel à área segura da tela. O que for novo no HUD entra aqui |
| `Hud/AreaSegura/Vida` | `VidaNaTela`: até 3 corações inteiros, 4 e 5 sobrepostos (`Coracao_1` a `Coracao_5`) e, de 6 em diante, um coração com `Atual`, `Barra` e `Maxima` ("8/10"), como no `design/hud/coracoes.py` |
| `Hud/AreaSegura/Oxigenio` | `OxigenioNaTela`: a barra de oxigênio |
| `Hud/AreaSegura/Peixes` | `PeixesNaTela`: quantos peixes faltam para a cota |
| `Hud/AreaSegura/Perolas` | `PerolasNaTela`: pérolas da partida. A placa cresce para a esquerda |
| `Hud/AreaSegura/Combo` | `ComboNaTela`: placa, número e barra, num Canvas próprio |
| `Hud/AreaSegura/Pausa` | Botão de pausa (`Botao`), montado pelo **Montar telas** |

**Montar HUD** reaproveita os objetos que existem, volta as medidas, as cores e as peças para as do desenho e não mexe no que não é dele.

### Telas da fase

| Objeto | O que faz |
|---|---|
| `Telas` | Canvas por cima do HUD |
| `Telas/Pausa` | `TelaDaPausa` e `PainelDaTela` |
| `Telas/Vitoria` | `TelaDoFim` (vitória) e `PainelDaTela`. Fica na cena, mas a descida infinita não a abre |
| `Telas/Derrota` | `TelaDaDerrota` (`espera` 1,2) e `PainelDaTela`: andar, recorde, `Selo`, pérolas guardadas e perdidas, e os três botões |
| `Telas/Cartas` | `TelaDasCartas` e `PainelDaTela`: a escolha das cartas do baú, com as três cartas `Carta1` a `Carta3` (cada uma um `Botao` com o `Conteudo` que desce) |
| `Passagem` | Canvas por cima de tudo, com `SaidaDaFase` e a cortina de saída |

- O `PainelDaTela` faz a entrada no relógio real: o véu escurece em 0,15 s, o painel sobe e aparece em 0,2 s, e só então os botões valem. Depois de um botão valer, a tela não recebe mais toque.
- As peças da escolha das cartas saem do `design/telas/cartas.py` e o `design/telas/para_unity.py` as copia para `Assets/Sprites/Telas` com o nome começando por `carta-`. O `Configurar importação` importa todas as `carta-*.png`, `loja-*.png` e `tela-*.png` sem precisar de lista.
- O véu usa 86% de opacidade porque o projeto mistura em espaço linear; o desenho pede 72% em sRGB.
- Recomeçar, Jogar de novo, Loja e Menu saem pela `SaidaDaFase`: a cortina cobre a tela, a cena troca por baixo e a fase nova espera a cortina sair para começar.

## Praia

`Assets/Scenes/Praia.unity` é a primeira cena do build. Fica separada da fase porque recomeçar a partida recarrega só a fase.

### Cenário

| Peça | O que faz | Componente |
|---|---|---|
| `Acima`, `ceu-e-mar`, `ilha` e `areia` | Parados | |
| `brilhos-do-mar`, `espuma`, `coqueiro` e `capim-do-recife` | Trocam de quadro no lugar | `QuadrosEmLaco` |
| `nuvem-1` a `nuvem-4`, `nuvens-do-horizonte` e `cardume-da-praia` | Andam e dão a volta fora da tela | `NadoDoCardume` |
| `raio-fino` e `raio-largo` | Balançam devagar | `BalancoDaLuz` |
| `Topete` | De pé em laço, com a entrada na água pronta | `QuadrosEmLaco` e `QuadrosUmaVez` |

Para ver só a entrada na água: dê Play, selecione `Praia/Topete` e, no menu do componente **Quadros Uma Vez** (os três pontos), escolha **Tocar (só no Play)**.

### Menu inicial

| Objeto | O que faz |
|---|---|
| `Menu` | Canvas na mesma escala do HUD |
| `Menu/Bloco` | `MenuInicial`, preso ao centro da tela inteira |
| `Menu/Bloco/Jogar` | `Botao`: vale quando o dedo solta, não vale se o dedo sair antes |
| `Menu/Bloco/BotaoDaLoja` | `Botao`: abre a loja |
| `Menu/Bloco/BotaoDoSom` | `Botao`: abre o painel de som. O ícone fica mudo com os dois volumes em 0 |
| `PainelDeSom/Tela` | `TelaDoSom` e `PainelDaTela`, por cima do menu |
| `PainelDeSom/Tela/AreaSegura/Painel` | `Voltar` e os dois volumes, `Efeitos` e `Ambiente` (`ControleDeVolume`, de 5 em 5%) |
| `EventSystem` | Leva o toque às peças, com o Input System |
| `Som` | `SaidaDeSom`: som de água e o efeito de amostra do volume |
| `Abertura` | Canvas por cima de tudo, com `PassagemParaAFase` |
| `Abertura/Cortina` | `Cortina`, desligada até o Jogar |

### Loja

| Objeto | O que faz |
|---|---|
| `Loja` | Canvas por cima do menu e por baixo da `Abertura` |
| `Loja/Tela` | `TelaDaLoja` e `PainelDaTela` |
| `Loja/Tela/AreaSegura/Painel` | O painel, centrado na área segura: `Voltar`, `Total`, as abas, `Itens` (uma linha por item) e `Armas` (`Lista`, com um cartão por arma) |

Abre pelo botão Loja do menu. Para abrir direto: dê Play na `Praia`, selecione `Loja/Tela` e, no menu do componente **Tela Da Loja** (os três pontos), escolha **Abrir (só no Play)**. As compras gastam as pérolas guardadas neste computador.

### Abertura: da praia até a fase

1. Ao soltar o Jogar, o menu para de receber toque, dispara `AoJogar` e some em 0,25 s, subindo.
2. A Topete toca a entrada na água. No quadro 3 (`Quadro Do Mergulho`), toca o som `mergulho`.
3. No quadro 6 (`Quadro Da Cortina`), a cortina sobe e cobre a tela em 0,3 s. O som de água da praia some nesse tempo.
4. Com a tela coberta, a fase abre parada (`Esperando`).
5. A cortina continua subindo e descobre a fase em 0,3 s. Quando ela sai, a fase começa (`Jogando`).

A fase é carregada em segundo plano assim que a praia abre (`LoadSceneAsync` com `allowSceneActivation` desligado). Enquanto a praia estiver na tela, nenhum outro código deve trocar de cena.

Com Play direto na `Fase_Teste` não há cortina nem espera: a fase começa na hora.

Ajustes da cortina (`Abertura/Cortina`): `Tempo Para Cobrir` e `Tempo Para Descobrir` 0,3; `Altura Da Onda` 6, `Largura Da Onda` 36 e `Espessura Da Espuma` 2, em pixels da arte; cores `#3f9fd0`, espuma `#a5ecec` e faixa `#63bde0`. **Montar menu** volta as peças e as cores; os tempos, a onda e os quadros ficam como estão no Inspector.
