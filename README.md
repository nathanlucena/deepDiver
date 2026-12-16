# DeepDiver

Jogo mobile 2D (Android, tela vertical) de um mergulhador que caça peixes num mar de 4 andares. Feito em Unity 6 com URP e 2D Renderer.

## Requisitos

- Unity **6000.7.0f1** (Unity 6.7). Use exatamente essa versão: outra versão migra o projeto.
- Git com **Git LFS** (`git lfs install` uma vez na máquina). Imagens e áudios vão pelo LFS.
- Para gerar o APK: o módulo **Android Build Support** (com OpenJDK e Android SDK & NDK Tools) no Unity Hub. Ele não é necessário para testar no PC.

## Abrir o projeto

1. Clone com o LFS instalado: `git lfs install` e depois `git clone https://github.com/nathanlucena/deepDiver.git`. Se você clonou antes de instalar o LFS, rode `git lfs pull`.
2. No Unity Hub: **Projects > Add > Add project from disk** e escolha a pasta `deepDiver` (o projeto fica na raiz do repositório).
3. Abra com a versão 6000.7.0f1. Na primeira vez a Unity importa tudo e cria a pasta `Library/`, o que leva alguns minutos. `Library/`, `Temp/`, `Logs/` e `UserSettings/` ficam fora do git.

## Pastas

| Pasta | Conteúdo |
|---|---|
| `Assets/Scripts` | Código do jogo (namespace `DeepDiver.*`) |
| `Assets/Scenes` | Cenas (`Fase_Teste` é a de teste) |
| `Assets/Prefabs` | Prefabs |
| `Assets/Sprites` | Pixel art (`.png`, `.aseprite`, pelo LFS) |
| `Assets/Animacoes` | Clips de animação e Animator Controllers |
| `Assets/Materiais` | Materiais (o das bolhas) |
| `Assets/Audio` | Sons e músicas (`.wav`, `.mp3`, `.ogg`, pelo LFS) |
| `Assets/Tiles` | Tiles do cenário: `Areia` e `Rocha` (Rule Tile), `Alga` e `Coral` |
| `Assets/Input` | Mapa de ações `Controles.inputactions` e a classe gerada `Controles.cs` |
| `Assets/Settings` | Assets do URP e a `ConfiguracaoFaseTeste` |
| `Assets/Editor` | Scripts de editor (menu **DeepDiver**) |
| `pixel-art` | Fontes da arte e dos sons: desenhos em texto e os scripts Python que geram os arquivos |

As pastas vazias têm um `.gitkeep`, para o `.meta` da pasta não ficar órfão num clone novo.

## Testar no PC (Play Mode e Device Simulator)

1. Abra `Assets/Scenes/Fase_Teste.unity`.
2. Na aba **Game**, use o menu do canto superior esquerdo (onde está escrito "Game") e troque para **Simulator**. O mesmo está em **Window > General > Device Simulator**.
3. No menu de aparelhos da barra do Simulator, escolha o aparelho de referência: **Huawei P40 Pro** (1200 x 2640, cerca de 20:9). A lista que vem com a Unity não tem um aparelho de exatamente 20:9, e esse é o mais próximo.
4. Confira que a orientação está em retrato (botão de girar na barra do Simulator).
5. Aperte **Play**. Clicar com o mouse na tela do aparelho simulado gera toque no Input System (um dedo só; o Simulator não faz multitoque).
6. Teclado: as setas e o espaço funcionam direto no Play Mode, com a janela do Game ou do Simulator em foco.

### Trocar de aparelho e conferir as proporções

A câmera tem de mostrar a área inteira da fase (as duas paredes, o chão e a superfície) em qualquer proporção em retrato. Confira estas:

| Proporção | Como ver |
|---|---|
| 16:9 | Game view com resolução fixa **1080x1920** (menu de resolução > **+** > Fixed Resolution) |
| 19,5:9 | Simulator > **Google Pixel 5** (1080 x 2340) |
| 20:9 | Simulator > **Huawei P40 Pro** (cerca de 19,8:9), ou Game view com **1080x2400** |

Para trocar de aparelho, use o menu de aparelhos na barra do Simulator; a câmera se ajusta sozinha quando a resolução muda, inclusive fora do Play Mode. O contorno ciano (gizmo da câmera, visível na Scene view) marca a área da fase.

### Mouse como toque fora do Simulator

O mapa `Controles` já tem o mouse junto do toque (posição e botão esquerdo), então arrastar e clicar funciona na aba Game comum, sem ligar nada.

## Controles (`Assets/Input/Controles.inputactions`)

Mapa de ações **Jogo**. A classe C# gerada é `DeepDiver.Entrada.Controles` (`Assets/Input/Controles.cs`).

| Ação | Tipo | Toque | Teclado e mouse |
|---|---|---|---|
| `PosicaoToque` | Value (Vector2) | `<Touchscreen>/primaryTouch/position` | `<Mouse>/position` |
| `PressaoToque` | Button | `<Touchscreen>/primaryTouch/press` | `<Mouse>/leftButton` |
| `Direcao` | Value (Vector2, composto 2D) | não tem | Setas cima, baixo, esquerda e direita |
| `Acao` | Button | não tem | Espaço |
| `DeslizeEsquerda`, `DeslizeDireita`, `DeslizeCima`, `DeslizeBaixo` | Button | não tem | Uma seta cada |

Esquemas de controle: `Toque` (Touchscreen) e `TecladoMouse` (Keyboard e Mouse). Active Input Handling = **Input System Package (New)**, sem o Input Manager antigo.

### Gestos (`InputGestos`)

O objeto `Gestos` da cena lê o dedo (ou o mouse) e avisa pelos eventos `AoTocar` e `AoDeslizar(Direcao)`, quando o dedo solta a tela. Deslocamento menor que a distância mínima é toque; a partir dela é deslize na direção do maior eixo.

A distância mínima fica em `Assets/Settings/ConfigGestos.asset`, em **polegadas** (0,2, cerca de 5 mm), para o gesto ter o mesmo tamanho no dedo em telas de resoluções diferentes. Quando o aparelho não informa o dpi, vale o **Dpi Padrao** (320).

No teclado, cada seta vale um deslize e o espaço vale um toque, pelos mesmos eventos. Cada aperto gera um gesto só, mesmo com outra seta já pressionada. Por isso as setas usam as ações `Deslize...`, e não a `Direcao`, que soma as quatro teclas num vetor.

Com **Log De Teste** ligado no componente, o Console mostra cada gesto lido (`[Gestos] Deslize: Cima`).

## Mergulhador

O prefab é `Assets/Prefabs/Mergulhador.prefab`. Ele começa no andar 1 nadando para a direita.

| Gesto | Tecla | O que faz |
|---|---|---|
| Deslize para o lado livre, parado na parede | Seta esquerda ou direita | Volta a nadar nessa direção |
| Deslize para o lado oposto, nadando | Seta oposta | Vira na hora e segue nadando nessa direção, sem parar. Vale também durante a braçada, o pulo e o mergulho, e a subida ou descida continua. Deslizar para o mesmo lado não muda nada |
| Deslize para cima, andares 2 a 4 | Seta para cima | Braçada: sobe um andar. Só apoiado num chão. O nado para os lados continua |
| Deslize para cima, andar 1 | Seta para cima | Pulo: sobe e volta para o mesmo andar, para se esquivar. Só apoiado num chão. O nado para os lados continua |
| Deslize para baixo | Seta para baixo | Mergulho: atravessa o chão e desce um andar. Só apoiado num chão, e não no andar 4 |

O toque na tela e o espaço não fazem nada no jogo: a faca ataca sozinha (veja [Faca](#faca)). O evento `AoTocar` continua existindo, sem ninguém ouvindo.

Só a parede faz ele parar. Parado nela, o deslize em direção à parede não faz nada, e o deslize para o lado livre volta a nadar.

Os valores do movimento ficam em `Assets/Settings/ConfigMergulhador.asset`:

| Campo | Valor | Efeito |
|---|---|---|
| Velocidade Nado | 2,5 | Unidades por segundo para os lados |
| Impulso Bracada | 17 | Velocidade inicial da subida (massa 1) |
| Impulso Pulo No Topo | 9,5 | Velocidade inicial do pulo no andar 1 (massa 1) |
| Impulso Mergulho | 5 | Velocidade inicial da descida, somada ao peso |
| Tempo Chao Desligado | 0,3 | Segundos com o chão desligado. Se ele ainda estiver no meio do chão, o chão só volta depois que ele sai |

### Animações

O componente `AnimacaoMergulhador` escuta os eventos do mergulhador, da `Vida` e da `Arma` e comanda o Animator do filho `Visual`. Ele só cuida do desenho: nenhuma regra do jogo depende dele.

| Animação | Quando toca |
|---|---|
| Parado, Nadando | Apoiado num chão, conforme o estado do mergulhador |
| Bracada | Da braçada (ou do pulo no topo) até ele se apoiar de novo |
| Mergulho | Do mergulho até ele se apoiar de novo |
| Ataque | Uma vez, quando a faca acerta alguém. Outro acerto no meio recomeça a animação. Depois volta para a animação da hora |
| Dano | Uma vez, a cada dano. Tem prioridade sobre o ataque |
| Morto | Quando a vida acaba, até a fase recomeçar |

Parâmetros do Animator: `Movimento` (número do enum `MovimentoAnimado`) e os gatilhos `Ataque` e `Dano`.

A faca é um sprite separado, o filho `Visual/DesenhoDaFaca`, e os clips movem a posição dele quadro a quadro. Para mudar o desenho da arma, troque o sprite desse objeto.

### Bolhas

O filho `Visual/Bolhas` é um Particle System com as três bolhas da pixel art, sem giro e no tamanho original. O componente `BolhasMergulhador` solta poucas enquanto ele nada e uma rajada em dois momentos: na braçada (campo **Bolhas Na Bracada**, 7) e a cada dano (campo **Bolhas No Dano**, 5). Zero desliga a rajada. Contato durante a invulnerabilidade não é dano, então não solta bolhas. O ritmo, a velocidade e o tempo de vida ficam no próprio Particle System, com no máximo 24 bolhas ao mesmo tempo.

### Física da água

Os valores ficam em `Assets/Settings/ConfigAgua.asset` e valem na hora, até com o jogo rodando. O Gravity Scale e o Linear Damping do Rigidbody2D no prefab são sobrescritos por eles.

| Campo | Valor | Efeito |
|---|---|---|
| Escala Gravidade | 0,5 | Menor = afunda mais devagar |
| Resistencia | 2 | Maior = afunda mais devagar e a braçada sobe menos |

O nado para os lados não perde velocidade com a resistência.

### Calibração da braçada

Valores finais: Escala Gravidade **0,5**, Resistencia **2**, Impulso Bracada **17**, Impulso Mergulho **5**, Tempo Chao Desligado **0,3 s**, distância entre andares **5 unidades**, massa 1 e passo de física de 0,02 s.

Medido em simulação no Play Mode, com toques simulados, e depois conferido à mão no Device Simulator:

- 20 de 20 subidas seguidas e 18 de 18 descidas no andar certo, parado e nadando, a 30, 50 e 60 quadros por segundo.
- A braçada sobe 5,9 unidades, 0,9 acima do chão de cima. Subir leva cerca de 1,8 s e descer, 1,5 s.
- Com essa água, o Impulso Bracada sobe exatamente um andar entre **15 e 26**. Com 14 ele não alcança o andar de cima, e com 28 sobe dois.

O pulo no andar 1, com Impulso Pulo No Topo **9,5**, sobe 2,8 unidades e dura 2,5 s. Com 9 ele sobe 2,6. A partir de 10 ele encosta na superfície, que fica 3 unidades acima, e volta: aumentar mais só deixa o pulo mais rápido.

Se mudar a gravidade, a resistência ou a altura dos andares, teste a braçada e o pulo de novo: com Escala Gravidade 0,6 ou Resistencia 2,2 o impulso mínimo passa para 16.

## Combate

### Vida e dano

O componente `Vida` serve para o mergulhador e para os peixes. Cada dano tira 1 de vida, faz piscar e deixa invulnerável por um instante. Quando a vida chega a zero, ele avisa pelo evento `AoMorrer`, uma vez só.

Os valores do mergulhador ficam em `Assets/Settings/VidaMergulhador.asset` (tipo `ConfigVida`):

| Campo | Valor | Efeito |
|---|---|---|
| Vida Maxima | 3 | Quantos golpes ele aguenta |
| Tempo Invulneravel | 1 | Segundos sem levar dano depois de um golpe |
| Intervalo Piscar | 0,1 | Segundos entre aparecer e sumir enquanto pisca |

### Faca

A faca está sempre ativa: atinge todo peixe que entrar na área na frente do mergulhador, sem toque nem tecla. Vale nadando, parado, na braçada e no mergulho, e a área muda de lado na hora em que ele vira. Por trás ela não atinge, e com o mergulhador morto ela é guardada.

A faca é o filho `Faca` do prefab `Mergulhador`, na camada Ataque, com o componente `Arma`. A área do golpe é maior que o desenho da faca: ligue **Mostrar Golpe** na `Arma` para vê-la como um retângulo amarelo. Os valores ficam em `Assets/Settings/ConfigFaca.asset` (tipo `ConfigArma`):

| Campo | Valor | Efeito |
|---|---|---|
| Tamanho Do Golpe | 1,3 x 0,8 | Largura e altura da área do golpe |
| Centro Do Golpe | 0,65 e 0 | Posição em relação ao centro do mergulhador, virado para a direita |

## Peixes

Os peixes nadam na horizontal no andar em que nasceram e viram ao chegar na parede. Eles atravessam o mergulhador sem empurrar: o corpo é Kinematic e o colisor é Trigger.

| Prefab | Cor | Vida | O que faz |
|---|---|---|---|
| `Assets/Prefabs/PeixePassivo.prefab` | Amarelo com listra azul | 1 | Patrulha o andar, sem perseguir. Encostar causa 1 de dano |
| `Assets/Prefabs/PeixeAgressivo.prefab` | Vermelho | 1 | Patrulha o andar. Com o mergulhador no mesmo andar, nada na direção dele. Encostar causa 1 de dano |

A faca tira 1 de vida do peixe, que some quando a vida acaba. Um peixe com mais de 1 de vida só leva outro golpe quando a invulnerabilidade dele termina (campo **Tempo Invulneravel**, 0,3 s).

Ao morrer, ele dá lugar ao prefab `PeixePassivoDerrotado` ou `PeixeAgressivoDerrotado` (componente `EfeitoDeDerrota`): toca a animação de dano, sobe um pouco e some em 0,5 s. É só desenho, sem colisor e sem contar como peixe, e funciona com o jogo pausado pela vitória.

A vida de cada tipo fica em `VidaPeixePassivo.asset` e `VidaPeixeAgressivo.asset`, em `Assets/Settings`.

O dano dos dois vem do componente `DanoAoEncostar`. Enquanto um peixe estiver encostado, o mergulhador leva outro dano sempre que a invulnerabilidade acaba, mesmo parado. De frente a faca mata o peixe antes do contato. O perigo é o peixe que vem por trás e pousar em cima de um deles.

O andar do mergulhador é o último em que ele se apoiou: na braçada e no mergulho, só muda quando ele pousa.

O movimento fica em `ConfigPeixePassivo.asset` e `ConfigPeixeAgressivo.asset` (tipo `ConfigPeixe`):

| Campo | Valor | Efeito |
|---|---|---|
| Velocidade | 1,5 | Unidades por segundo na patrulha |
| Velocidade Perseguicao | 2 | Unidades por segundo ao perseguir. Só o agressivo usa. Abaixo de 2,5 o mergulhador consegue fugir nadando |
| Altura Do Nado | 0,5 | Altura do centro do peixe acima do chão do andar |

### Peixes de cada fase (`ConfigFase`)

A lista em `Assets/Settings/ConfigFaseTeste.asset` diz com que peixes a `Fase_Teste` começa. Cada linha tem o **andar** (1 é o topo), o **tipo** (arraste o prefab do peixe) e a **quantidade**. Para outra fase, crie um asset em **Create > DeepDiver > Config dos peixes da fase** e ligue no componente `PosicionadorDePeixes` do objeto `Fase`. Não confunda com a `ConfiguracaoFaseTeste`, que guarda o tamanho da fase para a câmera.

| Campo | Valor | Efeito |
|---|---|---|
| Folga Entre Peixes | 0,2 | Espaço livre mínimo entre dois peixes ao nascer |
| Distancia Do Mergulhador | 2,5 | Distância mínima até o mergulhador, no andar em que ele começa |

A posição é sorteada a cada partida, e nenhum peixe nasce na parede ou em cima de outro. Com esses valores cabem 9 peixes por andar, e 4 no andar em que o mergulhador começa. Se a lista pedir mais, a fase cria os que couberem e avisa no Console.

## Pérolas

Todo peixe derrotado solta uma pérola (`Assets/Prefabs/Perola.prefab`), que nasce onde ele morreu e afunda devagar até perto do chão do andar. O mergulhador coleta ao encostar. "Pérola" é um nome provisório.

O total fica guardado no aparelho com PlayerPrefs: continua depois de fechar o jogo e não zera na derrota. A chave está numa constante só, em `Assets/Scripts/Coletaveis/CarteiraDePerolas.cs`. Ainda não há contador na tela: o total aparece no Console a cada coleta.

A vitória pausa o jogo na hora em que o último peixe morre, então a pérola dele aparece, mas não dá para coletar.

Os valores ficam em `Assets/Settings/ConfigPerola.asset`:

| Campo | Valor | Efeito |
|---|---|---|
| Valor | 1 | Quanto cada pérola soma no total |
| Velocidade De Queda | 0,5 | Unidades por segundo ao afundar |
| Altura De Repouso | 0,2 | Altura acima do chão em que ela para |

## Fim da fase

O objeto `GerenciadorDaFase` da cena conta os peixes vivos e decide o fim da fase, que acontece uma vez só:

- **Vitória:** quando o último peixe morre, o jogo pausa, o evento `AoVencer` dispara e o Console mostra `[Fase] Vitória`. Ainda não há tela de vitória: para jogar de novo, pare e dê Play outra vez.
- **Derrota:** quando o mergulhador morre, o evento `AoPerder` dispara, o Console mostra `[Fase] Derrota` e a fase recomeça do zero depois de 2 segundos (campo **Tempo Para Recomecar**). Morto, ele não responde aos gestos.

Com o jogo pausado, os gestos e as teclas não fazem nada.

## Sons

O objeto `GerenciadorDeAudio` da cena escuta os eventos do jogo e toca os efeitos de `Assets/Audio`. Cada som também tem um método público (`TocarBracada`, `TocarPerola` e assim por diante).

| Som | Quando toca |
|---|---|
| `bracada` | Braçada e pulo no andar do topo |
| `mergulho` | Mergulho para o andar de baixo |
| `ataque` e `acerto` | Juntos, quando a faca acerta alguém |
| `dano` | A cada dano no mergulhador, inclusive o último |
| `perola` | Ao coletar uma pérola |
| `vitoria` | No último peixe, mesmo com o jogo pausado |
| `derrota` | Quando a vida acaba. Dura 1,3 s e termina antes de a fase recomeçar |

A faca está sempre ativa e não há comando de ataque. Por isso o golpe de ar (`ataque`) não toca sozinho: ele soa só quando acerta, baixo, por baixo do `acerto`.

Os volumes ficam em `Assets/Settings/ConfigAudio.asset`:

| Campo | Valor | Efeito |
|---|---|---|
| Volume Dos Efeitos | 0,8 | Todos os efeitos |
| Volume Do Golpe | 0,35 | Volume do golpe de ar em relação aos outros efeitos |
| Volume Do Ambiente | 0,35 | Som de água ao fundo, separado dos efeitos. Vale na hora, com o jogo rodando |
| Tempo De Transicao | 3 | Segundos do silêncio ao volume máximo do ambiente. Com 0,35 de volume, a subida leva cerca de 1 s |

O som de água (`ambiente`, 12 s) toca sem parar e começa do silêncio. Na derrota ele some antes de a fase recomeçar, e a cena nova o começa de novo, então nunca há dois ao mesmo tempo. Na vitória ele continua.

Os WAV são gerados por `python pixel-art/ferramentas/sons.py`, que usa só a biblioteca padrão do Python 3. Som novo em `Assets/Audio`: rode **DeepDiver > Arte > Configurar sons** para aplicar os ajustes de importação.

## Câmera e unidade da pixel art

- A unidade de referência é **16 pixels por unidade**. Importe os sprites com **Pixels Per Unit = 16**, **Filter Mode = Point (no filter)** e **Compression = None**.
- A área da fase é **176 x 320 pixels** da arte (11 x 20 tiles de 16 px), com os 4 andares de 80 pixels cada. A largura era 180 px, que dá 11,25 tiles. Com 11 tiles inteiros, cada parede tem 1 tile completo visível em qualquer proporção. Em 16:9 a câmera mostra 11,25 unidades, então as paredes têm 2 colunas de rocha a mais de cada lado, que cobrem essa sobra sem deixar fresta. Os valores ficam no asset `Assets/Settings/ConfiguracaoFaseTeste.asset` (tipo `ConfiguracaoFase`, criado em **Create > DeepDiver > Configuração da fase**).
- `CameraVerticalFixa` (na Main Camera) deixa a câmera ortográfica e calcula o tamanho por `max(altura / 2, largura / (2 x aspecto))`. Em telas mais altas que 9:16 a largura manda, então as paredes nunca são cortadas e sobra fundo em cima e embaixo.

## Arte

Os desenhos são grades de texto em `pixel-art/sprites/*.txt` (uma letra por pixel, com a paleta no começo). Os scripts em `pixel-art/ferramentas` montam os quadros e gravam os PNG direto em `Assets/Sprites`. Eles só usam a biblioteca padrão do Python 3.

| Script | O que gera |
|---|---|
| `cenario.py` | Tiles, algas, corais, fundos, raios de luz, bolhas e pérola |
| `personagens.py` | Quadros do mergulhador e dos peixes, a faca e o `pixel-art/animacoes.json` |

Para mudar um desenho, edite o `.txt` (ou o script, no caso das bordas e dos fundos) e rode na raiz do projeto:

```
python pixel-art/ferramentas/cenario.py
python pixel-art/ferramentas/personagens.py
```

A Unity reimporta sozinha ao voltar para o Editor. Os dois aceitam o caminho de um PNG no fim da linha, para gravar uma prévia ampliada. Imagem nova, ou folha com outro número de quadros: acrescente na lista de `Assets/Editor/Arte/ImportarArte.cs` e rode **DeepDiver > Arte > Configurar importação**, que aplica 16 pixels por unidade, Point, sem compressão, sem mipmap e Full Rect, e corta as folhas em quadros.

O `animacoes.json` diz os quadros, a velocidade e a posição da faca em cada animação. Quando ele mudar, rode **DeepDiver > Arte > Montar animações**, que atualiza os clips em `Assets/Animacoes`. Os Animator Controllers são criados só na primeira vez; depois, mude as transições na janela **Animator**.

## Andares e paredes

A fase é um conjunto de Tilemaps dentro de `Fase/Grade`: `Paredes` (camada Parede) e um `Chao_Andar_N` por andar (camada Chao), cada um com Tilemap Collider 2D e Composite Collider 2D. O chão de cada andar tem o próprio colisor, para poder ser desligado sozinho. O Tilemap `Enfeites` tem as algas e os corais e não tem colisor.

A areia e a rocha são Rule Tiles do tipo `TileDeTerreno`: a borda recortada só aparece virada para a água. Ele considera vizinho o terreno de qualquer Tilemap da mesma grade, por isso o chão encosta na parede sem fresta. O colisor é sempre a célula inteira (Collider Type = Grid), sem seguir o recorte do desenho. Uma areia com concha aparece em cerca de 1 a cada 6 tiles.

O cenário escurece com a profundidade por uma tinta azulada nos tiles: 0%, 12%, 26% e 40% do andar 1 ao 4. Os valores e a posição dos enfeites ficam no começo de `Assets/Editor/Cena/MontarAndares.cs`.

### Fundo

O objeto `Fase/Fundo` tem uma faixa por andar, cada uma com o seu tom de azul, e três raios de luz no andar 1, que balançam devagar (componente `BalancoDaLuz`). Ele é só desenho, atrás de tudo. **DeepDiver > Cena > Montar fundo** apaga e refaz esse objeto pela lista de alturas: rode depois de mudar a altura de um andar.

Em telas mais altas que a fase sobra espaço em cima e embaixo. Em cima, a faixa `Acima` continua o primeiro tom por mais 5 unidades (cobre até 9:24). Embaixo aparece a cor da câmera, que é o último tom. O fundo tem 15 unidades de largura e a câmera mostra 11,25 em 16:9.

As alturas ficam na lista **Alturas Dos Andares** do componente `Fase`, do topo para o fundo:

| Andar | Altura do chão |
|---|---|
| 1 (topo) | 6 |
| 2 | 1 |
| 3 | -4 |
| 4 (fundo) | -9 |

O chão dos andares 1 a 3 é de sentido único (Platform Effector 2D com **Use One Way**): dá para atravessar vindo de baixo e ficar em pé por cima. O componente `PlataformaAndar` desliga um desses chãos por um instante, só para o corpo que pediu. O chão do andar 4 é sólido dos dois lados.

O objeto `Superficie` tem um Box Collider 2D na borda de cima da fase (altura 10), para o mergulhador nunca sair da água. Ele fica na camada Default, que colide com o mergulhador mas não conta como chão nem como parede.

Para mudar a altura de um andar, edite a lista com números inteiros e rode **DeepDiver > Cena > Montar andares e paredes**, que apaga e repinta os tiles e os enfeites. Depois rode **Montar fundo**. Pintura feita à mão nesses Tilemaps se perde.

## Camadas e matriz de colisão 2D

Camadas (Project Settings > Tags and Layers):

| Número | Camada |
|---|---|
| 6 | Mergulhador |
| 7 | Peixe |
| 8 | Chao |
| 9 | Parede |
| 10 | Ataque |
| 11 | Coletavel |

Matriz (Project Settings > Physics 2D > Layer Collision Matrix). "Sim" quer dizer que as duas camadas colidem:

| | Default | Mergulhador | Peixe | Chao | Parede | Ataque | Coletavel |
|---|---|---|---|---|---|---|---|
| **Default** | Sim | Sim | Sim | Sim | Sim | Não | Não |
| **Mergulhador** | Sim | Sim | Sim | Sim | Sim | Não | **Sim** |
| **Peixe** | Sim | Sim | **Não** | Sim | Sim | **Sim** | Não |
| **Chao** | Sim | Sim | Sim | Sim | Sim | Não | Não |
| **Parede** | Sim | Sim | Sim | Sim | Sim | Não | Não |
| **Ataque** | Não | Não | **Sim** | Não | Não | Não | Não |
| **Coletavel** | Não | **Sim** | Não | Não | Não | Não | Não |

Regras: Ataque só colide com Peixe; Coletavel só com Mergulhador; Peixe não colide com Peixe. As camadas padrão da Unity (TransparentFX, Ignore Raycast, Water, UI) seguem a mesma regra: colidem com tudo, menos com Ataque e Coletavel.

Esta é a matriz do Physics 2D clássico (Rigidbody2D e Collider2D). O pacote `com.unity.2d.physics`, que veio com o template, tem configurações próprias (`PhysicsCoreSettings2D`) que o jogo não usa por enquanto.

## Build Android

O Player Settings já está pronto: nome **DeepDiver**, pacote `com.nathanlucena.deepdiver`, só **Portrait**, **IL2CPP**, **ARM64** e Android mínimo 8.0 (API 26, o mínimo da Unity 6.7). Para gerar o APK:

1. Instale no Unity Hub: **Installs > 6000.7.0f1 > Add modules > Android Build Support** (com OpenJDK e Android SDK & NDK Tools).
2. **File > Build Profiles > Android > Switch Platform**.
3. Confira em **Project Settings > Player > Android** se os valores acima continuam lá.

## Menu DeepDiver (scripts de editor)

Cada um pode ser rodado de novo pelo menu ou em batchmode com `-executeMethod`:

| Menu | Método | O que faz |
|---|---|---|
| DeepDiver > Configuração > Player Settings do Android | `DeepDiver.EditorTools.ConfigurarBuildAndroid.Configurar` | Nome, pacote, retrato, IL2CPP, ARM64 e API mínima |
| DeepDiver > Configuração > Camadas e matriz de colisão 2D | `DeepDiver.EditorTools.ConfigurarFisica2D.Configurar` | Camadas 6 a 11 e a matriz acima |
| DeepDiver > Cena > Criar Fase_Teste | `DeepDiver.EditorTools.CriarFaseTeste.Criar` | Cria o cenário de teste: câmera, luz, andares, paredes e fundo (não sobrescreve se a cena existir) |
| DeepDiver > Cena > Montar andares e paredes | `DeepDiver.EditorTools.MontarAndares.MontarNaFaseTeste` | Repinta os andares, as paredes e os enfeites pela lista de alturas |
| DeepDiver > Cena > Montar fundo | `DeepDiver.EditorTools.MontarFundo.MontarNaFaseTeste` | Refaz o fundo e os raios de luz pela lista de alturas e ajusta a cor da câmera |
| DeepDiver > Arte > Configurar importação | `DeepDiver.EditorTools.ImportarArte.Importar` | Ajustes de importação da pixel art e corte das folhas em quadros |
| DeepDiver > Arte > Configurar sons | `DeepDiver.EditorTools.ImportarSons.Importar` | Ajustes de importação dos sons |
| DeepDiver > Arte > Montar animações | `DeepDiver.EditorTools.MontarAnimacoes.Montar` | Atualiza os clips pelo `pixel-art/animacoes.json` |

Exemplo de batchmode (com o Editor fechado):

```
"C:\Program Files\Unity\Hub\Editor\6000.7.0f1\Editor\Unity.exe" -batchmode -nographics -quit -projectPath "C:\Users\Nathan\projects\deepDiver" -logFile "C:\Users\Nathan\projects\deepDiver\Logs\batch.log"
```

## Git

- Branch por sprint (`DIVE-S1-projeto-base`) e commits `tipo(DIVE-N): mensagem`.
- Asset Serialization = **Force Text** e Version Control = **Visible Meta Files**: cenas e prefabs são texto, e todo asset tem `.meta` commitado junto.
- O LFS cobre `*.png`, `*.psd`, `*.aseprite`, `*.ase`, `*.wav`, `*.mp3`, `*.ogg` e outros binários (veja o `.gitattributes`). Confira com `git lfs ls-files`.
