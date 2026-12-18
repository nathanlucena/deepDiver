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
| `Assets/Scenes` | Cenas do build, nesta ordem: `Praia` (a abertura, com o menu) e `Fase_Teste` (o jogo) |
| `Assets/Prefabs` | Prefabs |
| `Assets/Sprites` | Pixel art (`.png`, `.aseprite`, pelo LFS) |
| `Assets/Animacoes` | Clips de animação e Animator Controllers |
| `Assets/Materiais` | Materiais (o das bolhas) |
| `Assets/Audio` | Sons e músicas (`.wav`, `.mp3`, `.ogg`, pelo LFS) |
| `Assets/Tiles` | Tiles do cenário: `Piso` e `Parede` (Rule Tile), `Alga` e `Coral` |
| `Assets/Input` | Mapa de ações `Controles.inputactions` e a classe gerada `Controles.cs` |
| `Assets/Settings` | Assets do URP e as configurações da câmera: `ConfiguracaoFaseTeste` e `ConfiguracaoPraia` |
| `Assets/Editor` | Scripts de editor (menu **DeepDiver**) |
| `pixel-art` | Fontes da arte e dos sons: desenhos em texto e os scripts Python que geram os arquivos |
| `design` | Guia de design das telas e as peças do HUD, do menu e das telas da fase, com os scripts Python que geram os arquivos |

As pastas vazias têm um `.gitkeep`, para o `.meta` da pasta não ficar órfão num clone novo.

## Testar no PC (Play Mode e Device Simulator)

1. Abra `Assets/Scenes/Praia.unity` para começar pelo menu, como no celular, ou `Assets/Scenes/Fase_Teste.unity` para ir direto à fase.
2. Na aba **Game**, use o menu do canto superior esquerdo (onde está escrito "Game") e troque para **Simulator**. O mesmo está em **Window > General > Device Simulator**.
3. No menu de aparelhos da barra do Simulator, escolha o aparelho de referência: **Huawei P40 Pro** (1200 x 2640, cerca de 20:9). A lista que vem com a Unity não tem um aparelho de exatamente 20:9, e esse é o mais próximo.
4. Confira que a orientação está em retrato (botão de girar na barra do Simulator).
5. Aperte **Play**. Clicar com o mouse na tela do aparelho simulado gera toque no Input System (um dedo só; o Simulator não faz multitoque).
6. Teclado: as setas e o espaço funcionam direto no Play Mode, com a janela do Game ou do Simulator em foco.

### Trocar de aparelho e conferir as proporções

A câmera tem de mostrar a área inteira da fase (as duas paredes, o chão e a faixa do HUD em cima) em qualquer proporção em retrato. Confira estas:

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

O dedo que já estava na tela quando a fase abriu, vindo do menu, não vira gesto. O dedo que encosta com o jogo parado (na abertura, na pausa ou depois da vitória) também não, mesmo se soltar com o jogo andando, e nem o que já estava na tela quando o jogo parou. O próximo toque já vale.

O dedo que começa numa peça que recebe toque (o botão de pausa ou uma tela aberta) também não vira gesto.

Com **Log De Teste** ligado no componente, o Console mostra cada gesto lido (`[Gestos] Deslize: Cima`).

## Mergulhador

O prefab é `Assets/Prefabs/Mergulhador.prefab`. Na `Fase_Teste` ele começa no lado esquerdo do andar 1 (x = -3,5), nadando para a direita. A distância mínima para um peixe nascer conta a partir desse ponto.

| Gesto | Tecla | O que faz |
|---|---|---|
| Deslize para o lado livre, parado na parede | Seta esquerda ou direita | Volta a nadar nessa direção |
| Deslize para o lado oposto, nadando | Seta oposta | Vira na hora e segue nadando nessa direção, sem parar. Vale também durante a braçada, o pulo, o mergulho e as mudanças de sentido no ar, e a subida ou descida continua. Deslizar para o mesmo lado não muda nada |
| Deslize para cima, andares 2 a 4 | Seta para cima | Braçada: sobe um andar. Vale no chão e também descendo, sem esperar pousar. O nado para os lados continua |
| Deslize para cima, andar 1 | Seta para cima | Pulo: sobe e volta para o mesmo andar, para se esquivar. Vale no chão e também descendo. O nado para os lados continua |
| Deslize para baixo, no chão | Seta para baixo | Mergulho: atravessa o chão e desce um andar. No andar 4 não faz nada |
| Deslize para baixo, subindo | Seta para baixo | Passa a descer na hora e pousa no andar em que está, sem atravessar outro piso |

O toque na tela e o espaço não fazem nada no jogo: a faca ataca sozinha (veja [Faca](#faca)). O evento `AoTocar` continua existindo, sem ninguém ouvindo.

Só a parede faz ele parar. Parado nela, o deslize em direção à parede não faz nada, e o deslize para o lado livre volta a nadar.

Os valores do movimento ficam em `Assets/Settings/ConfigMergulhador.asset`:

| Campo | Valor | Efeito |
|---|---|---|
| Velocidade Nado | 2,5 | Unidades por segundo para os lados |
| Velocidade Vertical | 5 | Unidades por segundo para cima e para baixo. É a mesma na braçada, no pulo, no mergulho e na queda |
| Folga Da Subida | 0,35 | Quanto os pés passam do piso de cima na braçada antes de ele descer e pousar |
| Altura Do Pulo | 2,2 | Quanto ele sobe no pulo do andar 1, a partir de onde está |

### Subir e descer no ar

O andar em que ele está muda quando o corpo passa por inteiro pelo piso.

| Onde ele está | Deslize para cima, descendo | Deslize para baixo, subindo |
|---|---|---|
| Antes do piso, ou ainda no meio dele | Volta ao andar de onde saiu | Volta ao andar de onde saiu |
| Já por inteiro no andar novo | Sobe para o andar de cima | Desce e pousa no andar novo |
| Caindo depois de uma braçada | Sobe mais um andar | Já está descendo: nada muda |
| No andar 1 | Dá outro pulo. O limite da água o segura | Antecipa a volta ao chão |

- Deslizar para onde ele já vai não faz nada: dois deslizes para cima na mesma subida sobem um andar só.
- No ar, deslizar para baixo nunca leva a um andar abaixo. Para descer mais um, ele precisa pousar antes.
- Voltando pelo meio de um piso, outro deslize para cima ou para baixo é ignorado até ele sair.

### Animações

O componente `AnimacaoMergulhador` escuta os eventos do mergulhador, da `Vida` e da `Arma` e comanda o Animator do filho `Visual`. Ele só cuida do desenho: nenhuma regra do jogo depende dele.

| Animação | Quando toca |
|---|---|
| Parado, Nadando | Apoiado num chão, conforme o estado do mergulhador |
| Bracada | Da braçada, do pulo no topo ou da subida no ar até ele se apoiar ou mudar de sentido com um deslize. Cada uma recomeça a animação |
| Mergulho | Do mergulho ou do deslize para baixo na subida até ele se apoiar ou mudar de sentido com um deslize |
| Ataque | Uma vez, quando a faca acerta alguém. Outro acerto no meio recomeça a animação. Depois volta para a animação da hora |
| Dano | Uma vez, a cada dano. Tem prioridade sobre o ataque |
| Morto | Quando a vida acaba, até o jogador sair da fase pela tela de derrota |

Parâmetros do Animator: `Movimento` (número do enum `MovimentoAnimado`) e os gatilhos `Ataque` e `Dano`.

A faca é um sprite separado, o filho `Visual/DesenhoDaFaca`, e os clips movem a posição dele quadro a quadro. Para mudar o desenho da arma, troque o sprite desse objeto.

Cada quadro do mergulhador tem 48x40 pixels, e a faca, 16x8. O colisor tem 18x20 pixels (1,125 x 1,25 unidade) e fica no centro do quadro, então virar não o desloca. Encostado na parede e virado para ela, o corpo para na face e a faca passa uns 11 pixels por cima do desenho da parede.

### Bolhas

O filho `Visual/Bolhas` é um Particle System com as três bolhas da pixel art, sem giro e no tamanho original. Ele fica na ponta do snorkel e muda de lado junto com o mergulhador. O componente `BolhasMergulhador` solta poucas enquanto ele nada e uma rajada em dois momentos: na braçada, no pulo e na subida no ar (campo **Bolhas Na Bracada**, 7) e a cada dano (campo **Bolhas No Dano**, 5). Zero desliga a rajada. Contato durante a invulnerabilidade não é dano, então não solta bolhas. O ritmo, a velocidade e o tempo de vida ficam no próprio Particle System, com no máximo 24 bolhas ao mesmo tempo.

### Calibração da subida e da descida

O mergulhador não usa a gravidade nem o arrasto da física: o Gravity Scale e o Linear Damping do Rigidbody2D ficam em 0 no prefab, e o `Mergulhador` define a velocidade vertical a cada passo. Só perto do alto da subida ele freia e volta a acelerar, na mesma medida dos dois lados. Morto, ele afunda à metade da velocidade vertical.

Valores atuais: Velocidade Vertical **5**, Folga Da Subida **0,35**, Altura Do Pulo **2,2**, distância entre andares **4 unidades** e passo de física de 0,02 s. Medido no Play Mode, com os gestos enviados por script, com o mesmo resultado a 30, 50 e 60 quadros por segundo:

| Movimento | Tempo até pousar |
|---|---|
| Subir um andar | 1,06 s: 0,88 s subindo e 0,18 s da virada até o chão |
| Descer um andar | 0,82 s |
| Pulo no andar 1 | 1,00 s |
| Do andar 4 ao 1, emendando os deslizes no ar | 2,8 a 3,1 s |

Se mudar a velocidade ou a altura dos andares, teste a braçada e o pulo de novo.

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
| Tamanho Do Golpe | 1,3 x 0,9 | Largura e altura da área do golpe |
| Centro Do Golpe | 0,65 e -0,1 | Posição em relação ao centro do mergulhador, virado para a direita |

## Peixes

Os peixes nadam de parede a parede no andar em que nasceram, cada um numa altura sorteada e com uma ondulação leve, e viram ao chegar na parede. Eles atravessam o mergulhador sem empurrar: o corpo é Kinematic e o colisor é Trigger.

| Peixe | Quadro | Colisor |
|---|---|---|
| Passivo | 32x24 pixels | 18x13 pixels (1,125 x 0,8125 unidade) |
| Agressivo | 40x32 pixels | 21x16 pixels (1,3125 x 1 unidade) |

O colisor fica no centro do quadro e cobre o corpo. A cauda e as nadadeiras passam dele.

| Prefab | Cor | Vida | O que faz |
|---|---|---|---|
| `Assets/Prefabs/PeixePassivo.prefab` | Amarelo com listra azul | 1 | Patrulha o andar, sem perseguir. Encostar causa 1 de dano |
| `Assets/Prefabs/PeixeAgressivo.prefab` | Vermelho | 1 | Patrulha o andar. Com o mergulhador no mesmo andar, nada na direção dele, só para os lados: a altura não muda. Encostar causa 1 de dano |

A faca tira 1 de vida do peixe, que some quando a vida acaba. Um peixe com mais de 1 de vida só leva outro golpe quando a invulnerabilidade dele termina (campo **Tempo Invulneravel**, 0,3 s).

Ao morrer, ele dá lugar ao prefab `PeixePassivoDerrotado` ou `PeixeAgressivoDerrotado` (componente `EfeitoDeDerrota`): toca a animação de dano (3 quadros em 0,3 s, e o último fica até o fim), sobe um pouco (menos, ou nada, perto do piso de cima) e some em 0,5 s. É só desenho, sem colisor e sem contar como peixe, e funciona com o jogo pausado pela vitória.

A vida de cada tipo fica em `VidaPeixePassivo.asset` e `VidaPeixeAgressivo.asset`, em `Assets/Settings`.

O dano dos dois vem do componente `DanoAoEncostar`. Enquanto um peixe estiver encostado, o mergulhador leva outro dano sempre que a invulnerabilidade acaba, mesmo parado. De frente, a faca mata antes do contato o peixe que estiver na altura dela (veja [Altura do nado](#altura-do-nado)). O perigo é o peixe que vem por trás, e subir, descer ou cair com um deles em cima ou embaixo do corpo: quase sempre o corpo encosta antes da faca.

O andar do mergulhador é o último em que ele se apoiou: na braçada e no mergulho, só muda quando ele pousa. A exceção é mudar de sentido no ar depois de passar por um piso: o andar em que ele está já vale na hora. Se ele estiver subindo para outro, esse só vale quando ele pousar.

O movimento fica em `ConfigPeixePassivo.asset` e `ConfigPeixeAgressivo.asset` (tipo `ConfigPeixe`):

| Campo | Valor | Efeito |
|---|---|---|
| Velocidade | 1,5 | Unidades por segundo na patrulha |
| Velocidade Perseguicao | 2 | Unidades por segundo ao perseguir. Só o agressivo usa. Abaixo de 2,5 o mergulhador consegue fugir nadando |
| Meia Altura Do Desenho | 0,6875 no passivo e 0,8125 no agressivo | Do centro até a ponta de cima ou de baixo do maior quadro. Mantém o desenho fora dos pisos |
| Ondulacao | 0,125 | Quanto ele sobe e desce em volta da altura sorteada |
| Tempo Da Ondulacao | 2,5 | Segundos de uma ondulação completa |
| Espaco No Andar Do Topo | 3,9 | Quanto do andar 1 ele usa, do chão para cima. O limite da água fica a 5, mas acima de 3,9 um pulo do chão não garante o alcance da faca |
| Faixa Evitada | 1,3 a 1,73 no passivo e 1,39 a 1,82 no agressivo | Alturas do centro que ele nunca usa, já contando a ondulação. Com X e Y iguais, usa todas |
| Folga Da Parede | 0,45 no passivo e 0,55 no agressivo | Distância entre o colisor e a parede em que ele vira. Cobre a cauda, que passa do colisor 0,375 no passivo e 0,47 no agressivo |

Os valores podem mudar no Inspector com o jogo rodando. Se a altura de um peixe deixar de ser permitida, ele passa para a mais próxima.

### Altura do nado

Cada peixe sorteia ao nascer uma altura do centro, medida do chão do andar, em todo o espaço livre que cabe o desenho dele com a ondulação, menos a faixa evitada:

| Peixe | Andares 2 a 4 | Andar 1 |
|---|---|---|
| Passivo | 0,81 a 1,18 ou 1,86 a 2,69 | 0,81 a 1,18 ou 1,86 a 3,09 |
| Agressivo | 0,94 a 1,27 ou 1,95 a 2,56 | 0,94 a 1,27 ou 1,95 a 2,96 |

- Com o mergulhador no chão, a faca alcança os peixes da faixa de baixo. Para os da faixa de cima, é preciso subir, descer ou pular na hora certa.
- Nenhum peixe nasce entre as duas faixas: ali a faca não o alcança do chão e ele bateria de frente na cabeça do mergulhador. Na faixa de cima, dá para nadar por baixo dele.

A conta fica em `AlturasDeNado`. Para criar um peixe por código, chame `SortearAltura` no prefab, com as alturas já ocupadas no andar, e passe o resultado para o `Nascer`.

### Peixes de cada fase (`ConfigFase`)

A fase tem um total de peixes. Alguns já estão na água no começo, e os outros nascem ao longo dela, um de cada vez. Quem cuida disso é o componente `PosicionadorDePeixes` do objeto `Fase`, com os valores de `Assets/Settings/ConfigFaseTeste.asset`. Para outra fase, crie um asset em **Create > DeepDiver > Config dos peixes da fase** e ligue nesse componente. Não confunda com a `ConfiguracaoFaseTeste`, que guarda o tamanho da fase para a câmera.

A lista **Peixes** tem uma linha por tipo: o **tipo** (arraste o prefab), a **quantidade** na fase inteira e os **andares** em que ele pode nascer (1 é o topo). Na `Fase_Teste` são 20:

| Tipo | Quantidade | Andares |
|---|---|---|
| Passivo | 14 | 1, 2, 3 e 4 |
| Agressivo | 6 | 3 e 4 |

| Campo | Valor | Efeito |
|---|---|---|
| Peixes No Inicio | 5 | Quantos já estão na água quando a fase começa, sem aviso |
| Maximo De Vivos | 6 | Máximo na fase ao mesmo tempo, contando o que está em aviso |
| Maximo Por Andar | 2 | Máximo num andar ao mesmo tempo, contando o que está em aviso |
| Intervalo Entre Nascimentos | 2 | Segundos, no mínimo, entre um nascimento e o seguinte, já com o aviso |
| Tempo De Aviso | 1 | Segundos de bolhas antes de o peixe aparecer |
| Tempo Para Surgir | 0,25 | Segundos que o desenho leva para ficar opaco |
| Tempo Para Reagir | 0,5 | Nenhum peixe nasce onde o mergulhador possa encostar nele antes disso. Acima de 0,55, o agressivo fica sem lugar no andar do mergulhador quando ele está no meio |
| Folga Entre Peixes | 0,2 | Espaço livre mínimo entre dois peixes ao nascer |
| Diferenca De Altura | 0,6 | Diferença mínima de altura entre dois peixes que nascem no mesmo andar. Vale sempre com 2 no andar. Com 3 ou mais pode não caber, e então diminui |

Como um peixe nasce:

1. O tipo é sorteado entre os que faltam (quem tem mais peixes por nascer tem mais chance), e depois o andar, a altura e a posição.
2. O lugar precisa ser seguro: longe do mergulhador, longe dos outros peixes e com a cauda fora da parede. Sem lugar seguro, o nascimento espera e tenta de novo a cada 0,2 s.
3. As bolhas do prefab `Assets/Prefabs/AvisoDePeixe.prefab` sobem de onde ele vai aparecer. Perto do piso de cima elas duram menos, para não passar dele.
4. Se o lugar deixar de ser seguro durante o aviso, o aviso recomeça do zero em outro, o mais demorado de alcançar entre os sorteados. Quem nada atrás das bolhas pode fazer isso acontecer várias vezes seguidas.
5. O peixe aparece aos poucos. Isso é só desenho: ele já nada, causa dano e leva golpe desde o primeiro instante.

A distância segura sai das velocidades do mergulhador e do peixe e do **Tempo Para Reagir**. Com os valores atuais, de centro a centro, são 3,2 unidades para os lados no passivo e 3,6 no agressivo. Na vertical são 3,8, ou 5,3 enquanto ele troca de andar, para o caminho inteiro ficar livre. O peixe só precisa estar longe numa das duas direções. Se você mudar uma velocidade, a distância se ajusta sozinha.

Com o jogo pausado nada nasce, e o aviso espera junto. Depois da vitória ou da derrota também não nasce mais nenhum.

Para mostrar na tela quantos faltam, o `PosicionadorDePeixes` tem `Vivos`, `EmAviso`, `PorNascer` e `Restantes` (a soma dos três), e o evento `AoMudarContagem`, que dispara quando algum muda.

## Combo

O componente `Combo`, no objeto `GerenciadorDaFase` da cena, conta os peixes derrotados em sequência. Quem mostra a conta é o [HUD](#hud).

- Cada peixe derrotado soma 1 e enche a barra de tempo. Dois no mesmo golpe somam 2.
- A barra esvazia em 2 segundos. Vazia, o combo volta a zero de uma vez.
- Levar dano não muda o combo. Cada fase começa com ele em zero.
- O jogo pausado congela a barra, que continua do mesmo ponto.
- Depois do último peixe, a caminho do baú, a barra continua e o combo acaba sozinho, como em qualquer outra hora. Na vitória ele para como está. Na derrota, o valor e a barra ficam parados até o jogador sair da fase.

O tempo fica em `Assets/Settings/ConfigCombo.asset`:

| Campo | Valor | Efeito |
|---|---|---|
| Tempo Da Barra | 2 | Segundos até a barra esvaziar depois de cada peixe derrotado. Se mudar com o jogo rodando, vale por inteiro a partir do próximo peixe |
| Os campos de **Na tela** | | Não mudam a conta, só o que aparece: veja o [HUD](#hud) |

Para quem precisa do combo, o `Combo` tem:

| Membro | O que informa |
|---|---|
| `int Valor` | Peixes do combo atual. Zero é sem combo |
| `float Resta` | Quanto resta da barra, de 0 a 1. Muda a cada quadro: leia no `Update` |
| `event Action<int> AoMudar` | O valor novo, a cada peixe somado, e 0 quando o combo acaba |
| `event Action<int> AoAcabar` | O valor que o combo tinha, quando a barra esvazia. Vem logo depois do `AoMudar` com 0 |

O `AoAcabar` não dispara no fim da fase. Quem precisar do combo em andamento nessa hora lê o `Valor` no `AoVencer` ou no `AoPerder`.

Para acompanhar pelo Console, o `Combo` escreve `[Combo] 3` ao somar e `[Combo] fim em 3` ao acabar. **Log No Editor** vem ligado e vale ao jogar no Editor. **Log No Build** vem desligado e só vale em build de desenvolvimento: o build final nunca escreve.

## HUD

O objeto `Hud` da cena é a barra do topo: a vida do mergulhador, os peixes que faltam, o combo, as pérolas da fase e o botão de pausa, no canto de cima, à direita.

| Objeto | O que faz |
|---|---|
| `Hud` | Canvas por cima do jogo, com 360 unidades de largura em qualquer tela. 1 pixel da arte vale 2 unidades |
| `Hud/AreaSegura` | O componente `AreaSegura` ajusta este painel à área segura da tela, e o recorte da câmera nunca cobre o que está nele. O que for novo no HUD entra aqui |
| `Hud/AreaSegura/Vida` | O componente `VidaNaTela` mostra um coração por ponto da vida máxima do mergulhador. O coração esvazia a cada dano. A placa cresce com a **Vida Maxima**, mas só 3 corações cabem antes da placa do combo |
| `Hud/AreaSegura/Peixes` | O componente `PeixesNaTela` mostra quantos faltam derrotar: os vivos, o que está em aviso e os que vão nascer. Vai até 99 |
| `Hud/AreaSegura/Perolas` | O componente `PerolasNaTela` mostra as pérolas pegas nesta fase, até 9999. A placa fica presa à direita e cresce para a esquerda |
| `Hud/AreaSegura/Combo` | O componente `ComboNaTela` escuta o `Combo` e desenha a placa, o número e a barra. Tem um Canvas só dele, para a barra não refazer o resto do HUD |
| `Hud/AreaSegura/Pausa` | O botão de pausa (componente `Botao`), 40x36 dp, com uma área de toque de 56x52 dp que vai até o canto da área segura. Montado pelo `MontarTelas`. Fica pressionado enquanto a pausa está aberta e não aperta fora do `Jogando` e do `RumoAoBau` |

O que aparece do combo:

| Momento | Na tela |
|---|---|
| Combo 1 | Nada, mas o tempo já conta |
| 2 a 4, 5 a 9, 10 ou mais | Placa escura, laranja e dourada |
| Cada peixe derrotado | Placa creme e maior por um instante, com a barra cheia |
| Último meio segundo | Aro branco em volta da placa |
| Fim do combo | O número final apagado e a barra vazia, e depois some. Um peixe nesse meio tempo começa outro combo |
| Pausa e vitória | Tudo parado, como estava |
| Derrota | Número e barra parados até sair da fase |

A barra tem 4 casas, cada uma com um quarto do **Tempo Da Barra** (0,5 s). Os ajustes ficam em `Assets/Settings/ConfigCombo.asset`:

| Campo | Valor | Efeito |
|---|---|---|
| Minimo Na Tela | 2 | Combo a partir do qual a placa aparece |
| Inicio Do Nivel 2 | 5 | Combo a partir do qual ela fica laranja |
| Inicio Do Nivel 3 | 10 | Combo a partir do qual ela fica dourada |
| Tempo Do Acerto | 0,08 | Segundos da placa creme |
| Tempo Do Aviso | 0,5 | Segundos antes do fim em que o aro aparece. Continua valendo se o **Tempo Da Barra** mudar |
| Tempo Do Fim | 0,4 | Segundos que o número final fica na tela |

Nenhuma peça do HUD tem **Raycast Target**: o `InputGestos` ignora o dedo que começa sobre a interface, e ligar esse campo criaria uma área da tela em que o deslize não funciona. Só um botão deve ter.

**DeepDiver > Cena > Montar HUD** monta esses objetos. Pode rodar de novo: ele reaproveita os que existem, volta as medidas, as cores e as peças para as do desenho e não mexe em objetos que não são dele.

O desenho é a opção A de `design/hud`, e as medidas estão no `base.py` de lá. Para refazer as peças, rode na raiz do projeto:

```
python -X utf8 -B design/hud/hud.py
python -X utf8 -B design/hud/para_unity.py
```

O `hud.py` grava as peças em `design/hud/pecas`, as amostras em `design/amostras` e a prévia `previa.html`, que abre no navegador. Ele usa como fundo duas telas do jogo que não vão para o git, `DIVE-56-jogo-9x16.png` e `DIVE-56-jogo-9x20.png`, em `pixel-art/amostra/sprint-6`, e precisa que a pasta `design/amostras` exista. O `para_unity.py` não depende disso: ele grava em `Assets/Sprites/Hud` só as peças e os ícones que o jogo usa e desenha os algarismos do combo em branco, para a Unity pôr a cor. Os números são imagens, escritas pelo `NumeroNaTela`. Depois, rode **DeepDiver > Arte > Configurar importação** e, se uma medida mudou, ajuste `MontarHud.cs` e o componente da peça e rode **Montar HUD**.

## Pérolas

Todo peixe derrotado solta uma pérola (`Assets/Prefabs/Perola.prefab`), que nasce onde ele morreu e afunda devagar até perto do chão do andar. O mergulhador coleta ao encostar. "Pérola" é um nome provisório.

Há duas contagens:

| Contagem | O que é |
|---|---|
| Da fase (`PerolasDaFase`, em `Fase.Perolas`) | As pérolas pegas nesta fase. Aparece no [HUD](#hud) e começa em zero a cada fase |
| Total guardado (`CarteiraDePerolas`) | O que o jogador juntou em todas as fases. Fica no aparelho com PlayerPrefs, numa chave só, e continua depois de fechar o jogo. Aparece nas telas do fim da fase |

O total só recebe as pérolas da fase quando ela termina, na vitória ou na derrota, uma vez só e antes dos eventos `AoVencer` e `AoPerder`. Quem abandona a fase no meio perde as pérolas dela. Essa regra está toda em `PerolasDaFase.cs`: para o abandono também somar, basta quem sai da fase chamar o `Guardar`. Depois do fim, nenhuma pérola é coletada, nem pelo mergulhador morto afundando.

O jogo continua depois do último peixe, até o mergulhador chegar ao baú: a pérola dele dá para coletar no caminho, e entra no total guardado na vitória.

Os valores ficam em `Assets/Settings/ConfigPerola.asset`:

| Campo | Valor | Efeito |
|---|---|---|
| Valor | 1 | Quanto cada pérola vale na contagem da fase |
| Velocidade De Queda | 0,5 | Unidades por segundo ao afundar |
| Altura De Repouso | 0,2 | Altura acima do chão em que ela para |

## Começo e fim da fase

O objeto `GerenciadorDaFase` da cena decide quando a fase anda. O estado dele (`EstadoDaFase`) é um destes:

| Estado | Quando | Tempo do jogo |
|---|---|---|
| `Esperando` | A fase abriu pelo Jogar da praia, pelo Recomeçar ou pelo Jogar de novo, e a cortina ainda a cobre | Parado |
| `Jogando` | Logo ao abrir, com Play direto na fase. Pela cortina, quando ela sai | Andando |
| `RumoAoBau` | Último peixe derrotado, sem nenhum em aviso nem por nascer. O navio surge e o mergulhador vai até o baú | Andando |
| `Vencida` | Mergulhador chegou ao baú | Parado |
| `Perdida` | Mergulhador morto | Andando: ele afunda e os peixes nadam atrás da tela de derrota |

Só o `GerenciadorDaFase` mexe no `Time.timeScale`, num lugar só (`AcertarTempo`), que junta o estado e a pausa. Com o tempo parado, nada nada, nasce, avisa, ataca ou conta, e os gestos não valem. Ao sair da cena, o `GerenciadorDaFase` volta o tempo para 1: quem for da fase para a praia encontra o tempo andando.

A pausa do jogador fica por cima do estado (`Pausada`): `Pausar()` congela a fase só no `Jogando` e no `RumoAoBau` (`PodePausar`), e `Continuar()` devolve o mesmo estado. Na abertura (`Esperando`) e depois do fim (`Vencida` e `Perdida`) ela não abre. Veja [Pausa](#pausa).

Quem quiser segurar a fase chama `Esperar()` logo depois de a cena carregar (no `SceneManager.sceneLoaded`, antes do `Start` dos objetos) e `Comecar()` quando ela puder andar. A fase não sabe nada da praia.

A fase termina uma vez só:

- **Vitória:** quando o último peixe da fase morre, sem nenhum em aviso nem por nascer, o evento `AoUltimoPeixe` dispara e o jogo continua. O navio surge no andar 4 (veja [Navio e baú](#navio-e-baú)). Quando o mergulhador chega ao baú, o jogo pausa, o evento `AoVencer` dispara, o Console mostra `[Fase] Vitória` e a [tela de vitória](#vitória) abre. Numa fase sem ninguém ouvindo o `AoUltimoPeixe` (sem o `ChegadaAoBau`), a vitória vem no último peixe.
- **Derrota:** quando o mergulhador morre, mesmo a caminho do baú, o evento `AoPerder` dispara, o Console mostra `[Fase] Derrota` e, 1,2 s depois, com a animação de morte terminada, a [tela de derrota](#derrota) abre. A fase não recomeça sozinha. Morto, ele não responde aos gestos. Numa fase sem tela de derrota, o campo **Tempo Para Recomecar** do `GerenciadorDaFase` recomeça a fase depois desse tempo; o Montar telas o deixa em 0, que desliga o recomeço sozinho.

Com o jogo pausado, os gestos e as teclas não fazem nada.

## Telas da fase

As telas que abrem por cima do jogo seguem o `design/telas/` (medidas no `pecas/telas.json`, peças copiadas para `Assets/Sprites/Telas` pelo `design/telas/para_unity.py`). Monte com **DeepDiver > Cena > Montar telas**.

| Objeto da `Fase_Teste` | O que faz |
|---|---|
| `Telas` | Canvas por cima do HUD (ordem 10), na mesma escala dele |
| `Telas/Pausa` | Os componentes `TelaDaPausa` e `PainelDaTela` |
| `Telas/Pausa/Veu` | Cobre a tela inteira, por cima da fase e do HUD, e segura o dedo: com a tela aberta, nada passa para o jogo |
| `Telas/Pausa/Painel` | O painel do menu, no centro da tela inteira, com o título, os botões e o aviso das pérolas |
| `Telas/Vitoria` e `Telas/Derrota` | Os componentes `TelaDoFim` e `PainelDaTela`, com o mesmo véu e o mesmo painel |
| `Passagem` | Canvas por cima de tudo (ordem 100), com o componente `SaidaDaFase` e a cortina de água |
| `EventSystem` | Leva o toque às peças, com o Input System novo |

O `PainelDaTela` faz a entrada e a saída de toda tela, no relógio de verdade: o véu escurece em 0,15 s, o painel sobe 6 pixels da arte (12 dp) e aparece em 0,2 s, e só então os botões valem. Um dedo que encosta durante a entrada cai no véu e não aperta nada, mesmo se soltar depois em cima de um botão. Depois de um botão valer, a tela não recebe mais toque: o toque duplo vale uma vez.

O véu do desenho tem 72% de opacidade, misturado em sRGB. O projeto usa espaço linear, que mistura de outro jeito e deixa o véu mais claro: por isso o `Veu` usa 86%, a opacidade que mais se aproxima do desenho (diferença média de 5 em 255 por cor na fase de teste). O painel, os botões e o botão de pausa saem iguais ao desenho, pixel a pixel.

### Pausa

| Como abre | Quando |
|---|---|
| Botão de pausa do HUD | Só no `Jogando` e no `RumoAoBau`. Na abertura e depois do fim ele fica na tela, mas não aperta |
| Sozinha | Quando o jogo vai para o segundo plano ou perde o foco (a cortina de notificações do Android, por exemplo; no Editor, trocar de programa), nos mesmos estados |

Com a pausa aberta, o jogo fica parado (`GerenciadorDaFase.Pausar`), o botão do HUD fica pressionado e o som abaixa (veja [Sons](#sons)).

| Botão | O que faz |
|---|---|
| Continuar | O painel e o véu somem em 0,15 s e só então o jogo volta, no mesmo estado |
| Recomeçar | A cortina de água cobre a tela e a fase recomeça do andar 1, sem a abertura. A fase nova espera a cortina sair para andar |
| Menu | A cortina cobre a tela e o jogo volta para a praia, com o menu no céu e a abertura pronta para o próximo Jogar |
| Voltar do Android | Com a pausa aberta, o mesmo que Continuar. No Editor, a tecla Esc. Fora da pausa, o jogo não trata o voltar |

Quando a fase tem pérolas, o painel mostra o aviso "Sair agora perde N pérolas da fase." (no singular com 1, até 999) entre o Continuar e o Recomeçar, e o painel cresce. Recomeçar e Menu não guardam as pérolas da fase, sem pedir confirmação: só o fim da fase passa pelo `Guardar` (veja [Pérolas](#pérolas)).

Recomeçar e Menu usam a mesma cortina da abertura: o jogador já conhece essa passagem, e ela esconde a troca de cena. A `SaidaDaFase` leva o Canvas `Passagem` junto para a cena nova enquanto ela carrega e se apaga quando a cortina sai.

### Vitória

Abre assim que o mergulhador chega ao baú, com o jogo parado: "Parabéns!" e "Você achou o baú do navio!". Mostra as pérolas da fase, com o + na frente quando passam de zero (até +999), e o total guardado, que já as inclui (até 99999). As duas linhas ficam presas à direita e crescem para a esquerda (componente `LinhaDePerolas`, com os algarismos de 10 px do HUD em branco, pintados pela cor da linha).

| Botão | O que faz |
|---|---|
| Jogar de novo | A cortina cobre a tela e a fase recomeça do andar 1, sem a abertura |
| Menu | A cortina cobre a tela e o jogo volta para a praia |

O botão de pausa não aperta com a tela aberta, e o voltar do Android não faz nada nela.

### Derrota

Abre 1,2 s depois de o mergulhador morrer (campo **Espera** do `TelaDoFim` de `Telas/Derrota`), quando a animação de morte da Topete já terminou: "Que pena!" e "Os peixes venceram desta vez.". O jogo continua andando por trás do véu: ela termina de afundar e os peixes nadam. As pérolas aparecem como na vitória, já guardadas.

| Botão | O que faz |
|---|---|
| Recomeçar | A cortina cobre a tela e a fase recomeça do andar 1, sem a abertura, com a vida cheia e todos os peixes |
| Menu | A cortina cobre a tela e o jogo volta para a praia |

## Sons

Todo som sai pelo componente `SaidaDeSom`, na praia e na fase: ele toca os efeitos, mantém o som de água ao fundo e aplica os [volumes](#volumes). Na praia ele fica no objeto `Som`. Na fase, no objeto `GerenciadorDeAudio`, que escuta os eventos do jogo e diz qual efeito de `Assets/Audio` tocar. Cada som também tem um método público (`TocarBracada`, `TocarPerola` e assim por diante).

| Som | Quando toca |
|---|---|
| `bracada` | Braçada, pulo no andar do topo e subida no ar |
| `mergulho` | Mergulho para o andar de baixo e deslize para baixo na subida. Na praia, quando a cabeça da Topete entra na água |
| `ataque` e `acerto` | Juntos, quando a faca acerta alguém |
| `dano` | A cada dano no mergulhador, inclusive o último |
| `perola` | Ao coletar uma pérola |
| `vitoria` | Quando o mergulhador chega ao baú, mesmo com o jogo pausado |
| `derrota` | Quando a vida acaba. Dura 1,3 s: a tela de derrota abre perto do fim dele |

A faca está sempre ativa e não há comando de ataque. Por isso o golpe de ar (`ataque`) não toca sozinho: ele soa só quando acerta, baixo, por baixo do `acerto`.

Os ajustes ficam em `Assets/Settings/ConfigAudio.asset`:

| Campo | Valor | Efeito |
|---|---|---|
| Volume Dos Efeitos | 0,8 | Todos os efeitos, até o jogador escolher outro volume no menu |
| Volume Do Golpe | 0,35 | Volume do golpe de ar em relação aos outros efeitos |
| Volume Do Ambiente | 0,35 | Som de água ao fundo, separado dos efeitos, até o jogador escolher outro volume no menu |
| Tempo De Transicao | 1,05 | Segundos que o som de água leva do silêncio ao volume dele, e na volta, seja qual for o volume. Precisa ser menor que o tempo até a fase recomeçar |
| Ambiente Na Pausa | 0,4 | Parte do volume do som de água que continua com o jogo pausado |
| Tempo Para Abafar | 0,3 | Segundos do som de água, do silêncio ao volume todo, ao baixar na pausa e ao voltar no Continuar |

O som de água (`ambiente`, 12 s) toca sem parar e começa do silêncio. Na derrota ele some antes de a fase recomeçar, e a cena nova o começa de novo, então nunca há dois ao mesmo tempo. Na vitória ele continua. Depois do Jogar, ele some em 0,3 s enquanto a cortina cobre a praia, e o da fase volta do silêncio enquanto ela descobre.

Na pausa (`SaidaDeSom.Abafar`), o efeito que estiver tocando para onde está e volta do mesmo ponto no Continuar, e o som de água baixa para 40% do volume, sem sumir: o jogo parado continua debaixo da água. Nenhum som novo toca na pausa. Recomeçar e Menu calam o som de água enquanto a cortina cobre a tela.

### Volumes

O jogador escolhe os dois volumes no [menu](#menu-inicial). A escolha fica no aparelho com PlayerPrefs, em porcentagem, e vale para todas as cenas:

| Chave | O que guarda |
|---|---|
| `DeepDiver.VolumeDosEfeitos` | Volume dos efeitos, de 0 a 100 |
| `DeepDiver.VolumeDoAmbiente` | Volume do som de água, de 0 a 100 |

Só a `SaidaDeSom` conhece as chaves. Sem escolha guardada, valem os volumes do `ConfigAudio.asset`, que o jogo nunca altera. Depois que você mexe num volume no menu, mudar o valor dele no asset não faz mais efeito no seu PC. Para voltar ao padrão, apague as duas chaves com `PlayerPrefs.DeleteKey`. O **Edit > Clear All PlayerPrefs** também apaga o total de pérolas.

Os WAV são gerados por `python pixel-art/ferramentas/sons.py`, que usa só a biblioteca padrão do Python 3. Som novo em `Assets/Audio`: rode **DeepDiver > Arte > Configurar sons** para aplicar os ajustes de importação.

## Câmera e unidade da pixel art

- A unidade de referência é **16 pixels por unidade**. Importe os sprites com **Pixels Per Unit = 16**, **Filter Mode = Point (no filter)** e **Compression = None**.
- A área da fase é **176 x 320 pixels** da arte (11 x 20 unidades). Os 40 pixels de cima são a faixa do HUD, e abaixo dela vêm os 4 andares. O andar 1 tem 80 pixels livres (5 unidades) e os andares 2 a 4 têm 56 (3,5 unidades). Cada piso tem 8 pixels.
- Cada parede ocupa 6 pixels dentro da área da fase, e a água entre elas tem 164 pixels (10,25 unidades). Em 9:16 a câmera mostra 180 pixels de largura, e a parede aparece com 8. Em 9:20 ela mostra 176, e a parede aparece com 6.
- Os valores ficam no asset `Assets/Settings/ConfiguracaoFaseTeste.asset` (tipo `ConfiguracaoFase`, criado em **Create > DeepDiver > Configuração da fase**). Se mudar a faixa do HUD (**Altura Do Hud Em Pixels**) ou a parede (**Parede Em Pixels**), monte o cenário de novo. As pontas do piso são desenhadas para a parede de 6 pixels: com outro valor, mude também `PONTA` em `cenario.py`.
- `CameraVerticalFixa` (na Main Camera) deixa a câmera ortográfica e calcula o tamanho por `max(altura / 2, largura / (2 x aspecto))`. Em telas mais altas que 9:16 a largura manda, então a área da fase nunca é cortada. Sobra água em cima e rocha embaixo. **Sobra Embaixo Em Pixels** diz quanto desenho existe embaixo da área: a câmera não passa do fim dele, e o resto da sobra vai para cima. Na fase são 80 pixels, que bastam até 9:24. Na praia são 40.

## Arte

Os desenhos são grades de texto em `pixel-art/sprites/*.txt` (uma letra por pixel, com a paleta no começo). Os scripts em `pixel-art/ferramentas` montam os quadros e gravam os PNG direto em `Assets/Sprites`. Eles só usam a biblioteca padrão do Python 3.

| Script | O que gera |
|---|---|
| `cenario.py` | Piso, paredes, rocha da base, algas, corais, bolhas e pérola. Também copia as peças do fundo, da praia e do navio para `Fundo`, `Praia` e `Navio`, em `Assets/Sprites` |
| `personagens.py` | Copia o mergulhador (o da fase e o da praia), a faca e os peixes para `Assets/Sprites` e junta os dados deles no `pixel-art/animacoes.json` |

Para mudar um desenho, edite o `.txt` (ou o script, no caso das pontas do piso e da rocha da base) e rode na raiz do projeto. O mergulhador e a faca são desenhados em `pixel-art/protagonista/animacoes` (rode antes o `montar_folhas.py` de lá), os peixes, em `pixel-art/peixes` (rode antes o `montar_peixes.py`), o fundo, em `pixel-art/fundo` (rode antes o `fundo.py`), a praia, em `pixel-art/praia` (rode antes o `praia.py`), e o navio e o baú, em `pixel-art/navio` (rode antes o `navio.py`).

```
python pixel-art/ferramentas/cenario.py
python pixel-art/ferramentas/personagens.py
```

A Unity reimporta sozinha ao voltar para o Editor. O `cenario.py` aceita o caminho de um PNG no fim da linha, para gravar uma prévia ampliada. Imagem nova, ou folha com outro número de quadros: acrescente na lista de `Assets/Editor/Arte/ImportarArte.cs` e rode **DeepDiver > Arte > Configurar importação**, que aplica 16 pixels por unidade, Point, sem compressão, sem mipmap e Full Rect, corta as folhas em quadros e monta os atlas do fundo, da praia, do HUD e do menu.

O `animacoes.json` diz os quadros, a velocidade e a posição da faca em cada animação. Quando ele mudar, rode **DeepDiver > Arte > Montar animações**, que atualiza os clips em `Assets/Animacoes`. Os Animator Controllers são criados só na primeira vez; depois, mude as transições na janela **Animator**.

## Praia da abertura

O jogo abre na cena `Assets/Scenes/Praia.unity`, com o cenário, a Topete de pé na areia e o [menu](#menu-inicial). Ela é separada da `Fase_Teste` porque recomeçar a partida recarrega a fase, e isso não pode voltar para a praia.

**DeepDiver > Cena > Montar praia** cria a cena na primeira vez. Depois, apaga e refaz só o objeto `Praia/Cenario` e volta a Topete ao lugar e aos quadros do desenho. O resto da cena, com o menu e o som, fica como está. As posições e os ritmos vêm de `pixel-art/praia/pecas/praia.json` e de `pixel-art/protagonista/animacoes/entrada.json`.

| Peça | O que faz | Componente |
|---|---|---|
| `Acima`, `ceu-e-mar`, `ilha` e `areia` | Parados | |
| `brilhos-do-mar`, `espuma`, `coqueiro` e `planta-recife` | Trocam de quadro no lugar | `QuadrosEmLaco` |
| `nuvem-1` a `4`, `nuvens-do-horizonte` e `cardume-recife` | Andam e dão a volta fora da tela. Cada um fica dentro de um objeto no meio do caminho dele | `NadoDoCardume` |
| `raio-fino` e `raio-largo` | Balançam devagar, só embaixo da água | `BalancoDaLuz` |
| `Topete` | Fica de pé no laço de dois quadros e tem a entrada na água pronta | `QuadrosEmLaco` e `QuadrosUmaVez` |

A entrada na água toca quando o jogador solta o Jogar (veja [Abertura](#abertura-da-praia-até-a-fase)). Para ver só ela: aperte **Play**, selecione `Praia/Topete` e, no menu do componente **Quadros Uma Vez** (os três pontos), escolha **Tocar (só no Play)**. No fim, a Topete some.

O cenário tem 180 x 400 pixels. Em 9:16 a câmera mostra o meio dele. Em telas mais altas aparece mais céu e mais areia, até o fim do desenho embaixo. Daí em diante a sobra vai toda para o céu, que continua liso por mais 80 pixels (o objeto `Acima`) e cobre até 9:24. Em telas mais largas que 9:16, como as de tablet, falta desenho dos dois lados: 10 pixels de cada lado em 10:16 e 30 em 3:4.

Para refazer depois de mudar um desenho ou um lugar, rode na raiz do projeto:

```
python -X utf8 -B pixel-art/praia/praia.py
python pixel-art/ferramentas/cenario.py
```

Depois, na Unity, rode **DeepDiver > Arte > Configurar importação** e **DeepDiver > Cena > Montar praia**.

## Menu inicial

| Objeto da cena `Praia` | O que faz |
|---|---|
| `Menu` | Canvas na mesma escala do HUD |
| `Menu/Bloco` | O componente `MenuInicial`. Fica preso ao centro da tela inteira, e não ao da área segura, para continuar no céu em qualquer proporção |
| `Menu/Bloco/Jogar` | O componente `Botao`: vale quando o dedo solta, e não vale se o dedo sair antes |
| `Menu/Bloco/Efeitos` e `Ambiente` | O componente `ControleDeVolume`, de 5 em 5%. Cada um segue só o primeiro dedo que encostar nele e guarda o [volume](#volumes) quando o dedo solta |
| `EventSystem` | Leva o toque às peças, com o Input System novo |
| `Som` | O som de água e o efeito que toca ao soltar o volume dos efeitos |
| `Abertura` | Canvas por cima de tudo, com o componente `PassagemParaAFase`, que leva da praia à fase |
| `Abertura/Cortina` | A cortina de água (componente `Cortina`), desligada até o Jogar |

Só o Jogar e os dois trilhos têm **Raycast Target**. A área de toque do trilho é maior que o desenho: ela fica no **Raycast Padding** da imagem.

Ao soltar o Jogar, o menu para de receber toque na hora, avisa pelo evento `AoJogar` e some em 0,25 s. Quem escuta é só o `PassagemParaAFase`.

### Abertura: da praia até a fase

No `AoJogar`, ao mesmo tempo que o menu some:

1. A Topete toca a entrada na água (7 quadros a 10 por segundo). No quadro 3, a cabeça entra na água e toca o som `mergulho`.
2. No quadro 6 (o anel na água, logo depois do respingo), a cortina sobe de baixo e cobre a tela em 0,3 s. O som de água da praia some nesse tempo.
3. Com a tela coberta, a fase abre parada (`Esperando`), com tudo no lugar.
4. A cortina continua subindo e descobre a fase em 0,3 s. Quando ela sai, a fase começa (`Jogando`). O `PassagemParaAFase` e a cortina se apagam.

Do toque até a fase jogável são cerca de 1,4 s. Acontece uma vez só: outro toque, toque duplo ou outro dedo não recomeçam nada, e gestos e teclas durante a abertura não valem nem ficam guardados para depois.

A fase é carregada em segundo plano assim que a praia abre (`LoadSceneAsync` com `allowSceneActivation` desligado), e os objetos dela só são criados com a tela coberta. Assim o carregamento não trava a praia, e o primeiro quadro da fase, o mais demorado, passa por baixo da cortina. Por isso, enquanto a praia estiver na tela, nenhum outro código deve trocar de cena: um `LoadScene` ali termina antes a fase que estava esperando. Para voltar da fase à praia (o botão Menu, por exemplo), basta `SceneManager.LoadScene("Praia")`.

Os ajustes ficam no Inspector:

| Objeto | Campo | Valor | O que faz |
|---|---|---|---|
| `Abertura` | Quadro Do Mergulho | 3 | Quadro da Topete, a partir de 0, em que toca o som |
| `Abertura` | Quadro Da Cortina | 6 | Quadro em que a cortina começa a subir |
| `Abertura/Cortina` | Tempo Para Cobrir e Tempo Para Descobrir | 0,3 | Segundos de cada metade, no relógio de verdade |
| `Abertura/Cortina` | Altura e Largura Da Onda, Espessura Da Espuma | 6, 36, 2 | A borda, em pixels da arte |
| `Abertura/Cortina` | Color, Cor Da Espuma e Cor Da Faixa | `#3f9fd0`, `#a5ecec`, `#63bde0` | Cores da paleta da água |

A cortina é desenhada por código, na grade de pixels da arte, e cobre o Canvas inteiro, recorte da câmera incluído, em qualquer proporção. O **Montar menu** volta as peças e as cores a cada vez. Os tempos, a onda e os quadros ficam como estiverem no Inspector.

Com Play direto na `Fase_Teste` não há cortina nem espera: a fase começa na hora. Saindo da fase (Recomeçar, Jogar de novo ou Menu), a [cortina de saída](#telas-da-fase) faz o mesmo caminho, sem a Topete.

**DeepDiver > Cena > Montar menu** monta esses objetos e põe a praia e a fase na lista do build. Pode rodar de novo: ele reaproveita os que existem e volta as medidas e as peças para as do desenho.

Para outra tela com toque, como a da pausa, o montador dela pode usar o `PecasDaInterface`: o `MontarCanvas` acerta a escala e o `AceitarToque` põe o raycaster e o `EventSystem`. O `Botao` e o `ControleDeVolume` também servem para lá.

O desenho é a opção A de `design/menu`, e as medidas estão em `design/menu/pecas/menu.json`. Para refazer as peças, rode na raiz do projeto:

```
python -X utf8 -B design/menu/menu.py
python -X utf8 -B design/menu/para_unity.py
```

Depois, na Unity, rode **DeepDiver > Arte > Configurar importação** e **DeepDiver > Cena > Montar menu**.

## Andares e paredes

O chão e as paredes são Tilemaps em grades separadas, porque as medidas não cabem numa grade só:

| Grade | Célula | Tilemaps |
|---|---|---|
| `Fase/Grade` | 1 x 0,5 unidade (tile de 16x8 px) | Um `Chao_Andar_N` por andar (camada Chao) e `Enfeites` |
| `Fase/Paredes` | 0,5 x 1 unidade (tile de 8x16 px) | `Parede_Esquerda` e `Parede_Direita` (camada Parede) |

Cada Tilemap de parede é deslocado para a face de dentro ficar em x = -5,125 e 5,125. O desenho e o colisor andam juntos. Chão e paredes têm Tilemap Collider 2D e Composite Collider 2D. O chão de cada andar tem o próprio colisor, para poder ser desligado sozinho. O Tilemap `Enfeites` tem as algas e os corais e não tem colisor.

O piso e a parede são Rule Tiles com três desenhos: meio, ponta esquerda e ponta direita. O colisor é sempre a célula inteira (Collider Type = Grid), sem seguir o recorte do desenho. O piso passa por trás da parede e avança 1 pixel sobre a borda dela, então não abre fresta. As paredes sobem 5 unidades acima da fase e têm colunas a mais para fora, que só aparecem em telas mais largas que 9:16.

O cenário escurece com a profundidade por uma tinta azulada nos tiles: 0%, 12%, 26% e 40% do andar 1 ao 4. Os valores e a posição dos enfeites ficam no começo de `Assets/Editor/Cena/MontarAndares.cs`.

### Fundo

Cada andar tem um lugar: recife, ruínas, caverna e abismo. O objeto `Fase/Fundo` é só desenho, sem colisor. **DeepDiver > Cena > Montar fundo** apaga e refaz esse objeto: rode depois de mudar a altura de um andar ou de mexer na arte do fundo. De trás para a frente, ele tem:

| Peça | O que faz | Componente |
|---|---|---|
| `Acima` e `Fundo_Andar_1` a `4` | Água lisa do HUD e o cenário de cada andar, parados | |
| Plantas, cristais e fumaça | Balançam no lugar, com 2 ou 3 quadros por segundo | `QuadrosEmLaco` |
| Cardumes | Atravessam a tela de 4 a 8 pixels por segundo, somem atrás de uma parede e voltam pela outra | `QuadrosEmLaco` e `NadoDoCardume` |
| `Raio` (três) | Descem do alto da tela até o piso do andar 1 e balançam devagar | `BalancoDaLuz` |
| `Base` | Rocha embaixo da fase | |

Os três componentes usam o tempo do jogo: com o jogo pausado tudo para, e depois continua do mesmo ponto. A velocidade, a onda do cardume e o ritmo dos quadros ficam no Inspector, mas **Montar fundo** volta tudo aos valores do `fundo.json`. Para guardar uma mudança, altere `ENFEITES`, `CARDUMES` ou `RAIOS` no `fundo.py` e refaça o fundo.

Para refazer o fundo depois de mudar um desenho ou um lugar, rode na raiz do projeto:

```
python -X utf8 -B pixel-art/fundo/fundo.py
python pixel-art/ferramentas/cenario.py
```

Depois, na Unity, rode **DeepDiver > Arte > Configurar importação** e **DeepDiver > Cena > Montar fundo**. O `fundo.py` grava as peças e o `fundo.json` (quadros, ritmo e lugar de cada uma) em `pixel-art/fundo/pecas`, e também uma prévia animada, o `previa.html`, que abre no navegador. O `contraste.py` mede se os personagens continuam se destacando. Todas as peças vão para um atlas só, o `Assets/Sprites/Fundo/Fundo.spriteatlasv2`, para o celular desenhar o fundo de uma vez. O desenho de cada andar tem a altura exata dele: se mudar a altura, **Montar fundo** avisa no Console que o desenho precisa de ajuste.

A faixa `Acima` continua a água 5 unidades acima da fase. Embaixo, a `Base` é a rocha que aparece em telas mais altas que 9:16: ela desce 5 unidades e escurece a cada 8 pixels. Os dois, e os raios, cobrem telas de até 9:24. O fundo tem 15 unidades de largura e a câmera mostra 11,25 em 9:16.

### Navio e baú

O prefab `Assets/Prefabs/NavioComBau.prefab` tem o navio naufragado e o baú do andar 4. É só desenho, sem colisor: o navio não barra o nado nem empurra ninguém. A origem é o meio da fase, na altura do chão.

- `Navio` surge em 8 quadros, do vulto em pontilhado ao desenho, e para no último (`QuadrosUmaVez`). Os quadros já vêm com o tom do andar 4: deixe a cor do Sprite Renderer em branco. Ele fica na frente do fundo e atrás das paredes, do piso e dos enfeites.
- `Bau` brilha em laço (`QuadrosEmLaco`). Ele fica na frente dos enfeites e atrás dos peixes e do mergulhador: a Topete passa na frente dele.

Na fase, quem cuida do navio é o componente `ChegadaAoBau`, no objeto `GerenciadorDaFase`. A fase começa sem navio. No último peixe, ele cria o prefab em `(0, Fase.AlturaDoAndar(4))`, e o navio surge em 2,7 s. Quando o navio termina, o baú aparece aos poucos em 0,4 s e, no mesmo tempo, o coral do piso do andar 4 some aos poucos. Daí em diante, o mergulhador que chegar perto do baú vence a fase, e quem já estava ali vence na hora. Passar perto antes disso não vale. Morrer no caminho é derrota normal, e a fase recomeça sem o navio.

| Campo do `ChegadaAoBau` | Valor | O que faz |
|---|---|---|
| Andar | 4 | Andar em que o navio fica |
| Tempo Do Navio | 2,7 | Segundos do navio surgindo |
| Tempo Do Bau | 0,4 | Segundos do baú aparecendo e do coral saindo, depois do navio |
| Distancia Do Bau | 0,5 | Distância, em unidades (8 pixels da arte), entre o corpo do mergulhador e o desenho do baú com o brilho. Dá cerca de meio corpo de folga |
| Enfeites e Coral | | O Tilemap dos enfeites e o tile do coral que sai |

A aparição segue o tempo do jogo: com o jogo pausado, ela espera junto.

O lugar e o desenho vêm de `pixel-art/navio/pecas/navio.json`. Depois de mudar o desenho, rode o `navio.py` e o `cenario.py` e, na Unity, **DeepDiver > Arte > Configurar importação** e **DeepDiver > Cena > Montar navio e baú**. Esse montador também liga o `ChegadaAoBau` na `Fase_Teste`, só com as referências: os tempos, o andar e a distância ficam como estiverem no Inspector. A `navio.png`, sem o tom do andar, e a `bau.png`, sem o brilho, estão importadas, mas o prefab não usa.

### Alturas dos andares

As alturas ficam na lista **Alturas Dos Andares** do componente `Fase`, do topo para o fundo:

| Andar | Altura do chão |
|---|---|
| 1 (topo) | 2,5 |
| 2 | -1,5 |
| 3 | -5,5 |
| 4 (fundo) | -9,5 |

Todos os chãos são sólidos dos dois lados. Os dos andares 1 a 3 têm o componente `PlataformaAndar`, que abre o chão só para o corpo que pediu. O `Mergulhador` abre o de cima na braçada e o de baixo no mergulho, e fecha assim que sai do chão. No ar, um deslize para cima abre o piso de cima, mas nenhum deslize abre o de baixo. O chão do andar 4 não abre.

O objeto `Superficie` é o limite de cima da água: um Box Collider 2D sem desenho na altura 7,5, para o mergulhador nunca entrar na faixa do HUD. A água continua desenhada acima dele. Ele fica na camada Default, que colide com o mergulhador mas não conta como chão nem como parede.

Para mudar a altura de um andar, edite a lista com múltiplos de 0,5 e rode **DeepDiver > Cena > Montar andares e paredes**, que apaga e repinta os tiles e os enfeites e põe o limite da água no lugar. Depois rode **Montar fundo**. Pintura feita à mão nesses Tilemaps se perde. A posição inicial do mergulhador não muda sozinha: se mexer no andar 1, ajuste o objeto `Mergulhador` na cena.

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
4. Confira em **File > Build Profiles > Scene List** se a lista tem a `Praia` e a `Fase_Teste`, nessa ordem. O app abre na primeira. Para refazer a lista, rode **DeepDiver > Configuração > Cenas do build**.

O projeto não tem script que gera o APK: o build usa essa lista.

## Menu DeepDiver (scripts de editor)

Cada um pode ser rodado de novo pelo menu ou em batchmode com `-executeMethod`:

| Menu | Método | O que faz |
|---|---|---|
| DeepDiver > Configuração > Player Settings do Android | `DeepDiver.EditorTools.ConfigurarBuildAndroid.Configurar` | Nome, pacote, retrato, IL2CPP, ARM64 e API mínima |
| DeepDiver > Configuração > Camadas e matriz de colisão 2D | `DeepDiver.EditorTools.ConfigurarFisica2D.Configurar` | Camadas 6 a 11 e a matriz acima |
| DeepDiver > Configuração > Cenas do build | `DeepDiver.EditorTools.ConfigurarCenasDoBuild.Configurar` | Põe a `Praia` e a `Fase_Teste` no começo da lista de cenas do build |
| DeepDiver > Cena > Criar Fase_Teste | `DeepDiver.EditorTools.CriarFaseTeste.Criar` | Cria o cenário de teste: câmera, luz, andares, paredes e fundo (não sobrescreve se a cena existir) |
| DeepDiver > Cena > Montar andares e paredes | `DeepDiver.EditorTools.MontarAndares.MontarNaFaseTeste` | Repinta os andares, as paredes e os enfeites pela lista de alturas e posiciona o limite da água |
| DeepDiver > Cena > Montar fundo | `DeepDiver.EditorTools.MontarFundo.MontarNaFaseTeste` | Refaz o fundo (cenários, plantas, cardumes, raios de luz e rocha da base) pela lista de alturas e pelo `fundo.json`, e ajusta a cor da câmera |
| DeepDiver > Cena > Montar praia | `DeepDiver.EditorTools.MontarPraia.Montar` | Cria a cena `Praia` na primeira vez e refaz o cenário e a Topete dela pelos JSON |
| DeepDiver > Cena > Montar menu | `DeepDiver.EditorTools.MontarMenu.Montar` | Monta na `Praia` o menu, o toque, o som e a abertura (cortina e passagem para a fase) pelo `menu.json`, e acerta as cenas do build |
| DeepDiver > Cena > Montar navio e baú | `DeepDiver.EditorTools.MontarNavio.Montar` | Cria ou ajusta o prefab `NavioComBau` pelo `navio.json` e liga o fim da fase no baú (`ChegadaAoBau`) na `Fase_Teste` |
| DeepDiver > Cena > Montar HUD | `DeepDiver.EditorTools.MontarHud.MontarNaFaseTeste` | Monta o Canvas, a área segura, a vida, os peixes, as pérolas e o combo na barra do topo |
| DeepDiver > Cena > Montar telas | `DeepDiver.EditorTools.MontarTelas.MontarNaFaseTeste` | Monta na `Fase_Teste`, pelo `telas.json`, o botão de pausa no HUD, a pausa, a vitória, a derrota e a cortina de saída da fase, e desliga o recomeço sozinho na derrota. Rode depois do Montar HUD |
| DeepDiver > Arte > Configurar importação | `DeepDiver.EditorTools.ImportarArte.Importar` | Ajustes de importação da pixel art, corte das folhas em quadros e atlas do fundo, da praia, do HUD, do menu e das telas |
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
