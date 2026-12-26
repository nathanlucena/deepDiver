# Arquitetura

Como o código do DeepDiver está organizado e como as peças da fase se ligam. As regras do jogo estão em [jogabilidade.md](jogabilidade.md), e os números, em [balanceamento.md](balanceamento.md).

## Visão geral

- Unity 6 (6000.7.0f1), URP com 2D Renderer, Input System novo.
- Duas cenas no build, nesta ordem: `Assets/Scenes/Praia.unity` (abertura e menu) e `Assets/Scenes/Fase_Teste.unity` (o jogo).
- Toda regra ajustável fica num ScriptableObject em `Assets/Settings`. O código lê o asset; o valor do asset vale sobre o padrão escrito no C#.
- A conta pura fica em classes sem `MonoBehaviour` (`Oxigenio`, `RitmoDasBolhas`, `Recarga`, `SorteioDeDrops`, `AlturasDeNado`, `SorteioDeLugar`). Elas não leem o relógio nem sorteiam sozinhas: quem usa passa o tempo e o número sorteado.
- Os componentes conversam por eventos C# (`event Action`). Quem ouve assina no `OnEnable` e cancela no `OnDisable`.
- Os objetos da cena são montados e ligados pelos menus **DeepDiver** do Editor. Veja [cena-e-editor.md](cena-e-editor.md).

## Pastas

| Pasta | Conteúdo |
|---|---|
| `Assets/Scripts` | Código do jogo, uma pasta por namespace |
| `Assets/Editor` | Menus do Editor (`DeepDiver.EditorTools`): `Arte`, `Cena` e `Configuracao` |
| `Assets/Settings` | ScriptableObjects de configuração e os assets do URP |
| `Assets/Prefabs` | Mergulhador, peixes, alga que puxa, baiacu, enguia, tubarão, efeitos de derrota, pérola, coração, bolha de oxigênio, aviso de peixe e navio com baú |
| `Assets/Scenes` | `Praia`, `Fase_Teste` e a `SampleScene` do modelo, fora do build |
| `Assets/Sprites` | Pixel art importada, uma pasta por grupo (`Cenario`, `Coletaveis`, `Efeitos`, `Fundo`, `Hud`, `Mar`, `Menu`, `Navio`, `Personagens`, `Praia`, `Telas`) |
| `Assets/Animacoes` | Clips e Animator Controllers do mergulhador e dos peixes |
| `Assets/Audio` | Efeitos e som ambiente em WAV |
| `Assets/Input` | `Controles.inputactions` e a classe gerada `Controles.cs` |
| `Assets/Materiais` | `Bolhas.mat`, `FaltaDeAr.mat`, `Mergulhador.mat` e o shader `SpriteComMistura.shader` |
| `Assets/Tiles` | `Piso` e `Parede` (Rule Tile), `Alga` e `Coral` |
| `pixel-art` | Fontes da arte e dos sons, com os scripts Python que geram os arquivos |
| `design` | Guia de design e as peças do HUD, do menu e das telas, com os scripts Python |
| `docs` | Esta documentação |

## Namespaces

| Namespace | Pasta | O que tem |
|---|---|---|
| `DeepDiver.Cenario` | `Cenario` | Estado da fase, profundidade e cota, descida, peixes nascendo, combo, respiração, bolhas de oxigênio, baú, drops, animações do fundo e a visão por ciclo (`VeuDaVisao`, `AcimaDoVeu`) |
| `DeepDiver.Jogador` | `Jogador` | `Mergulhador`, `ConfigMergulhador`, `AnimacaoMergulhador`, `BolhasMergulhador`, `AvisoDeFaltaDeAr` |
| `DeepDiver.Peixes` | `Peixes` | `Peixe`, `PeixeAgressivo`, `ConfigPeixe`, `AlturasDeNado`, `EfeitoDeDerrota` |
| `DeepDiver.Combate` | `Combate` | `Vida`, `ConfigVida`, `Arma`, `ConfigArma`, `Recarga`, `PreenchimentoDaArma`, `DanoAoEncostar` |
| `DeepDiver.Coletaveis` | `Coletaveis` | `Coletavel`, `Perola`, `Coracao`, `PerolasDaFase`, `CarteiraDePerolas`, `ConfigPerola`, `ConfigDrops`, `SorteioDeDrops` |
| `DeepDiver.Cartas` | `Cartas` | `TipoDeCarta`, `CartaOferecida`, `ConfigCartas`, `SorteioDeCartas`, `CartasDaPartida` |
| `DeepDiver.Loja` | `Loja` | `ItemDaLoja`, `ConfigLoja`, `ComprasDaLoja`, `ItensNaPartida` |
| `DeepDiver.Entrada` | `Entrada` e `Assets/Input` | `InputGestos`, `ConfigGestos`, `Direcao`, `Controles` |
| `DeepDiver.Hud` | `Hud` | Peças do HUD: `VidaNaTela`, `OxigenioNaTela`, `PeixesNaTela`, `PerolasNaTela`, `ComboNaTela`, `NumeroNaTela`, `AreaSegura`, `PixelDaArte` |
| `DeepDiver.Telas` | `Telas` | `TelaDaPausa`, `TelaDoFim`, `TelaDaDerrota`, `TelaDasCartas`, `TelaDaLoja`, `TelaDoSom`, `PainelDaTela`, `SaidaDaFase`, `LinhaDePerolas`, `PrecoNaTela` |
| `DeepDiver.Interface` | `Interface` | `Botao`, `ControleDeVolume`, `Cortina`, `ToqueInterrompido` |
| `DeepDiver.Menu` | `Menu` | `MenuInicial`, `PassagemParaAFase` |
| `DeepDiver.Audio` | `Audio` | `GerenciadorDeAudio`, `SaidaDeSom`, `VolumeEscolhido`, `ConfigAudio` |
| `DeepDiver.Tela` | `Tela` | `CameraVerticalFixa`, `ConfiguracaoFase` |
| `DeepDiver.EditorTools` | `Assets/Editor` | Menus de montagem, importação e configuração |

## ScriptableObjects de configuração

Todos ficam em `Assets/Settings`. Para criar outro, use **Create > DeepDiver > ...** com o nome do menu da tabela.

| Classe | Asset | Menu de criação | Quem lê |
|---|---|---|---|
| `ConfigFase` | `ConfigFaseTeste` | Config dos peixes da fase | `PosicionadorDePeixes`, `ProfundidadeDaPartida`, `DescidaDosAndares`, `ChegadaAoBau` |
| `ConfigRespiracao` | `ConfigRespiracao` | Config da respiração | `Respiracao`, `SoltadorDeBolhas`, `BolhaDeOxigenio` |
| `ConfigVisao` | `ConfigVisao` | Escuridão e água turva por ciclo | `VeuDaVisao` |
| `ConfigCombo` | `ConfigCombo` | Config do combo | `Combo`, `ComboNaTela`, `DropsDaFase` |
| `ConfigDrops` | `ConfigDrops` | Config dos drops | `DropsDaFase`, `Coracao` |
| `ConfigPerola` | `ConfigPerola` | Config da pérola | `Perola`, `Coracao` |
| `ConfigMergulhador` | `ConfigMergulhador` | Config do mergulhador | `Mergulhador` |
| `ConfigVida` | `VidaMergulhador`, `VidaPeixePassivo`, `VidaPeixeAgressivo`, `VidaPeixeEspada`, `VidaAlgaQuePuxa`, `VidaBaiacu`, `VidaEnguia`, `VidaTubarao` | Config de vida | `Vida` |
| `ConfigArma` | `ConfigArpaoDeMadeira`, `ConfigArpaoDeFerro`, `ConfigTridenteDeNetuno` | Config da arma | `Arma`, `ConfigLoja` |
| `ConfigLoja` | `ConfigLoja` | Config da loja | `ComprasDaLoja` |
| `ConfigPeixe` | `ConfigPeixePassivo`, `ConfigPeixeAgressivo`, `ConfigPeixeEspada`, `ConfigPeixeAlgaQuePuxa`, `ConfigPeixeBaiacu`, `ConfigPeixeEnguia`, `ConfigPeixeTubarao` | Config de peixe | `Peixe` e quem herda dele |
| `ConfigAlgaQuePuxa` | `ConfigAlgaQuePuxa` | Config da alga que puxa | `AlgaQuePuxa` |
| `ConfigBaiacu` | `ConfigBaiacu` | Config do baiacu | `Baiacu` |
| `ConfigEnguia` | `ConfigEnguia` | Config da enguia | `Enguia` |
| `ConfigTubarao` | `ConfigTubarao` | Config do tubarão | `Tubarao` |
| `ConfigGestos` | `ConfigGestos` | Config dos gestos | `InputGestos` |
| `ConfigAudio` | `ConfigAudio` | Config do áudio | `SaidaDeSom`, `GerenciadorDeAudio` |
| `ConfiguracaoFase` | `ConfiguracaoFaseTeste`, `ConfiguracaoPraia` | Configuração da fase | `CameraVerticalFixa` |

Não confunda `ConfigFase` (peixes, cota, descida e baú) com `ConfiguracaoFase` (tamanho da área para a câmera).

## Objetos da `Fase_Teste`

| Objeto | Componentes principais |
|---|---|
| `GerenciadorDaFase` | `GerenciadorDaFase`, `Combo`, `ChegadaAoBau`, `ProfundidadeDaPartida`, `DescidaDosAndares`, `Respiracao`, `SoltadorDeBolhas`, `DropsDaFase` |
| `Fase` | `Fase` (alturas dos andares) e `PosicionadorDePeixes`, com os filhos `Grade`, `Paredes`, `Fundo` e `Superficie` |
| `Mergulhador` | Instância de `Assets/Prefabs/Mergulhador.prefab` |
| `Gestos` | `InputGestos` |
| `GerenciadorDeAudio` | `GerenciadorDeAudio` e `SaidaDeSom` |
| `Hud` | Canvas da barra do topo, com `AreaSegura` e as peças `Vida`, `Oxigenio`, `Peixes`, `Perolas`, `Combo` e `Pausa` |
| `Telas` | `Pausa`, `Vitoria` e `Derrota` |
| `Passagem` | `SaidaDaFase` e a cortina de saída |
| Main Camera | `CameraVerticalFixa` |

## Estados da fase (`GerenciadorDaFase`)

O enum `EstadoDaFase` tem seis valores. Só o `GerenciadorDaFase` muda o `Time.timeScale`, no método `AcertarTempo`.

| Estado | Quando | Tempo do jogo |
|---|---|---|
| `Esperando` | A fase abriu por baixo da cortina e espera o `Comecar` | Parado |
| `Jogando` | Jogo normal | Andando |
| `Descendo` | O cenário sobe um andar depois de uma cota | Parado (a descida anda no relógio real) |
| `RumoAoBau` | A cota de uma profundidade de baú foi cumprida; o navio surge e o mergulhador nada até o baú | Andando |
| `Vencida` | Existe no enum e no código, mas nada chama a vitória na descida infinita | Parado |
| `Perdida` | O mergulhador morreu | Andando |

A pausa do jogador fica por cima do estado (`Pausada`). `PodePausar` só é verdadeiro no `Jogando`, no `Descendo` e no `RumoAoBau`. `Continuar` devolve o mesmo estado.

Métodos públicos: `Esperar`, `Comecar`, `Pausar`, `Continuar`, `ComecarDescida`, `TerminarDescida`, `ChegarAoBau` e `SairDoBau`.

Eventos: `AoPedirBau`, `AoAbrirBau`, `AoVencer` (nunca dispara hoje) e `AoPerder`.

## Fluxo de eventos

```
Peixe morre
  -> Fase.AvisarMorte -> Fase.AoPeixeMorrer
       Combo.Somar                  (ordem -10)
       DropsDaFase.Soltar           (ordem -5)
       ProfundidadeDaPartida.Contar
       PosicionadorDePeixes.DescontarPeixe

Peixe sai sem morrer (Peixe.Sair: o tubarão que passou; Peixe.SerLevado: quem ele pegou, com a animação de derrota)
  -> Fase.AvisarSaida -> Fase.AoPeixeSair
       PosicionadorDePeixes.DescontarPeixe   (só a contagem dos vivos)

ProfundidadeDaPartida.AoCumprirCota(profundidade cumprida)
  DescidaDosAndares.PedirDescida    (peixes suspensos até a descida)
  Respiracao.DevolverNaCota         (+DevolucaoPorAndar)
  GerenciadorDaFase.ConferirBau     (múltiplo de ProfundidadesEntreBaus -> RumoAoBau)

GerenciadorDaFase.AoPedirBau -> ChegadaAoBau.Surgir
ChegadaAoBau (mergulhador perto do baú) -> GerenciadorDaFase.ChegarAoBau
  -> PerolasDaFase.Guardar e AoAbrirBau -> Respiracao.Encher
ChegadaAoBau (navio saiu) -> GerenciadorDaFase.SairDoBau -> Jogando

DescidaDosAndares.Update (Jogando, sem pausa, Mergulhador.PodeDescer)
  -> GerenciadorDaFase.ComecarDescida -> câmera desce -> TerminarDescida

Vida (mergulhador).AoMorrer -> GerenciadorDaFase.Perder -> AoPerder
  Combo.Parar, GerenciadorDeAudio, TelaDaDerrota
```

A ordem de execução importa: `Combo` tem `[DefaultExecutionOrder(-10)]`, `DropsDaFase` tem `-5` e `Respiracao` tem `10`. Assim, quando a cota dispara, o último peixe já está no combo e os drops dele já estão na água; e a falta de ar é conferida depois de a cota ou o baú devolverem ar no mesmo passo de física.

## Sistemas

### Profundidade e cota (`ProfundidadeDaPartida`)

Conta os peixes derrotados na profundidade atual. Ao chegar na cota, soma 1 à `Profundidade`, zera `Derrotados` e dispara `AoCumprirCota` com a profundidade cumprida. Propriedades: `Profundidade`, `Ciclo`, `Derrotados`, `Cota`, `Faltam` e `TemBau(int)`. A cota e o ciclo vêm da `ConfigFase` (`CotaDaProfundidade`, `CicloDaProfundidade`). Peixe retirado na descida não conta.

### Nascimento dos peixes (`PosicionadorDePeixes` e `SorteioDeLugar`)

Cria `PeixesNoInicio` peixes ao começar e depois um de cada vez, sem fim, até `MaximoDeVivosNaProfundidade`. O tipo sai por peso entre as linhas da `ConfigFase` que o andar mais fundo já liberou. O `SorteioDeLugar` acha um lugar seguro (longe do mergulhador e dos outros peixes) e o prefab `AvisoDePeixe` solta bolhas no lugar antes do peixe aparecer. A propriedade `Suspenso` para os nascimentos: a `DescidaDosAndares` liga ela com descida pendente, durante a descida e no `RumoAoBau`. `SubirUmAndar` retira os peixes do andar 1 e sobe o andar dos outros. Evento: `AoMudarContagem`.

Cada linha da `ConfigFase` pode ter `Andar Minimo` e `Limite De Vivos`. O andar mínimo é contado na partida: a posição na tela mais as `Descidas` da `Fase`. O tipo só nasce depois que o mergulhador chega a esse andar (`AndarMaisFundo`) e só nas posições cujo andar já é esse ou mais fundo. O limite conta os vivos do tipo mais o que está em aviso. O lugar seguro usa o `Alcance` do inimigo, que cobre também as partes que só dão dano.

### Descida dos andares (`DescidaDosAndares`)

A cada cota cumprida, com o mergulhador de pé num chão (`Mergulhador.PodeDescer`), a fase vai para `Descendo` e a câmera (`CameraVerticalFixa.Descida`) desce um andar em `DuracaoDaDescida` segundos de relógio real. O andar do topo some e um andar novo entra pelo fundo: o chão é copiado do andar 4 como estava no começo, as algas e os corais repetem em rodízio os dos 4 andares da cena (espelhados numa volta sim, outra não) e o fundo vem do prefab daquele andar (`MoldesDoFundo`, 16 ao todo; veja [cena-e-editor.md](cena-e-editor.md#fundo)). O fundo do andar que sai não some: ele sobe com o mundo e continua o desenho acima do andar do topo. Só os três últimos ficam na cena. Peixes e bolhas do andar 1 saem sem contar; pérolas e corações do andar 1 são entregues ao jogador (`Coletavel.Recolher`). O mergulhador do andar 1 é levado (`SubirComOAndar`, `Levar`, `Soltar`) e ganha `ProtecaoDepoisDaDescida` segundos sem dano. A `Fase` guarda quantas descidas houve (`Descidas`) e recalcula `AlturaDoAndar`.

### Baú (`ChegadaAoBau`)

Ouve `AoPedirBau`. Cria o prefab `NavioComBau` no andar 4, toca o navio surgindo, mostra o baú e tira o coral do piso. Com o baú pronto, o mergulhador a até `distanciaDoBau` dele abre o baú (`ChegarAoBau`). Depois o navio some em `TempoDaSaidaDoNavio` e a fase volta ao `Jogando` (`SairDoBau`), quando a descida pendente acontece.

### Respiração (`Respiracao` e `Oxigenio`)

`Respiracao` é o componente; `Oxigenio` é a conta. A barra gasta só no `Jogando`, sem pausa e com o mergulhador vivo. O gasto depende do ciclo (`ConfigRespiracao.GastoDoCiclo`). Vazia, tira 1 coração a cada `IntervaloDoDano` (dano `OrigemDoDano.FaltaDeAr`). Repõe na cota (`DevolucaoPorAndar`), no baú (cheia) e na bolha (`ValorDaBolha`). Propriedades: `Atual`, `Maxima`, `Fracao`, `Vazia`, `EmAlerta`, `GastoPorSegundo`. Eventos: `AoRepor` e `AoEsvaziar`. O respirador da loja usa `DefinirMaxima`; a carta Guelras, `MultiplicarGasto`.

### Bolhas de oxigênio (`SoltadorDeBolhas`, `RitmoDasBolhas`, `BolhaDeOxigenio`)

O `SoltadorDeBolhas` conta o tempo só no `Jogando`. O intervalo médio sai de `ConfigRespiracao.IntervaloDasBolhas(ciclo)`, com variação sorteada. Com a `Respiracao` em alerta, a espera encurta para no máximo `SocorroMaximo`. Cada bolha nasce num andar sorteado, junto do chão, sobe e estoura sozinha ou quando o mergulhador encosta (`Respiracao.Repor`).

### Aviso de falta de ar (`AvisoDeFaltaDeAr`)

Fica no prefab do mergulhador. Com `Respiracao.EmAlerta`, mistura azul no corpo num pulso (propriedades `_CorDaMistura` e `_ForcaDaMistura` do shader `SpriteComMistura`, no `Mergulhador.mat`) e solta bolhinhas pela cabeça. Desliga na derrota.

### Combo (`Combo`)

Soma 1 a cada peixe derrotado e marca o fim da barra em `TempoDaBarra` segundos. Vazia a barra, o combo volta a zero. Propriedades: `Valor` e `Resta`. Eventos: `AoMudar(int)` e `AoAcabar(int)`. Na derrota, congela.

### Vida e combate (`Vida`, `Arma`, `DanoAoEncostar`)

`Vida` serve para o mergulhador e para os peixes. `ReceberDano(OrigemDoDano, int)` respeita a invulnerabilidade, menos para `FaltaDeAr`. `Curar(int)` e `Proteger(float)` completam. Eventos: `AoReceberDano`, `AoCurar` e `AoMorrer`. A `Arma` (filho `Faca` do mergulhador, camada `Ataque`) acerta tudo que entra na área a cada passo de física e depois recarrega. O `DanoAoEncostar` dos peixes tira 1 de vida de quem está na camada alvo.

- **Partes que só dão dano:** um filho do inimigo com `BoxCollider2D` Trigger e `DanoAoEncostar`, mas sem `Vida`. A arma o encontra e não fere, porque só fere quem tem `Vida`. O `DanoAoEncostar` usa os limites do próprio colisor, então pode ficar dentro do `Visual` e virar junto. O `Peixe.Retirar` desliga essas partes também.
- **Estado em que não morre:** `Vida.Imune`, que quem usa liga e desliga. Ligado, nenhum golpe tira vida, sem piscar. A falta de ar continua valendo.

### Drops (`DropsDaFase` e `SorteioDeDrops`)

Ouve a morte do peixe. Pelo nível do combo (`ConfigCombo.Nivel`), sorteia a pérola dupla e o coração com as chances da `ConfigDrops`. A pérola de sempre é solta pelo próprio `Peixe`. Gancho sem uso hoje: `BonusDaDupla`.

### Pérolas (`PerolasDaFase` e `CarteiraDePerolas`)

`Fase.Perolas` é a contagem da partida: `EmRisco`, `GuardadasNaPartida` e `Quantidade`. `Guardar` passa as em risco para a `CarteiraDePerolas`, o total salvo no aparelho (PlayerPrefs, chave `DeepDiver.Perolas`). `Encerrar` fecha a contagem.

### Loja (`ConfigLoja` e `ComprasDaLoja`)

`ConfigLoja` é o catálogo: 5 itens com nível e a lista de armas. `ComprasDaLoja` guarda o que o jogador tem (`Nivel`, `Valor`, `Tem`, `ArmaEmUso`) e faz as compras (`ComprarNivel`, `ComprarArma`, `Usar`). Cada compra tira as pérolas com `CarteiraDePerolas.Gastar` e grava tudo de uma vez no PlayerPrefs, nas chaves `DeepDiver.Loja.Item.<tipo>`, `DeepDiver.Loja.Arma.<chave>` e `DeepDiver.Loja.ArmaEmUso`. `AoMudar` avisa a tela.

`TelaDaLoja` (na `Praia`) mostra o catálogo e chama as compras: não guarda regra nenhuma. `Abrir()` esconde o bloco do menu e abre na aba Itens; voltar, ou o voltar do Android, fecha. Os nomes e os valores são imagens prontas (`loja-*.png`): o preço vem da `ConfigLoja`, mas mudou nome ou valor, é preciso refazer as peças.

`ItensNaPartida`, no objeto do `GerenciadorDaFase`, aplica as compras uma vez, no começo da partida: `Vida.DefinirBase`, `Respiracao.DefinirMaxima`, `VeuDaVisao.RedutorDoTurvo` e `RedutorDaEscuridao`, `Mergulhador.VelocidadeNado` e `Arma.Trocar`. O `Start` dele roda antes dos outros. As cartas do baú somam ou multiplicam por cima.

**DeepDiver > Loja > Conferir catálogo e compras** testa as regras e devolve as pérolas do computador no fim.

### HUD

Cada peça só desenha: `VidaNaTela` ouve a `Vida`, `OxigenioNaTela` lê a `Respiracao` a cada quadro, `PeixesNaTela` ouve a `ProfundidadeDaPartida` e mostra `Faltam`, `PerolasNaTela` ouve `Fase.Perolas`, `ComboNaTela` ouve o `Combo`. As medidas são em pixels da arte; `PixelDaArte.Unidades` (2) converte para unidades do Canvas. `AreaSegura` ajusta o painel à área segura da tela.

### Telas, passagem e áudio

- `TelaDaPausa` abre pelo botão do HUD ou quando o app perde o foco. `TelaDaDerrota` abre na derrota e `TelaDoFim`, na vitória, que não acontece hoje. Todas usam `PainelDaTela` e saem pela `SaidaDaFase`, que cobre a tela com a `Cortina` e troca de cena. `IrParaALoja` leva à praia com a loja já aberta.
- `RecordeDeProfundidade` guarda o andar mais fundo no PlayerPrefs (`DeepDiver.Recorde`). Quem registra é a `TelaDaDerrota`, na hora da morte: sair pela pausa não conta.
- Na praia, `MenuInicial` abre a `TelaDaLoja` e a `TelaDoSom`, que escondem o bloco do menu enquanto estão abertas. No Jogar, dispara `AoJogar` e a `PassagemParaAFase` carrega a fase por baixo da cortina, chama `Esperar` no `sceneLoaded` e `Comecar` quando a cortina sai.
- `GerenciadorDeAudio` ouve o mergulhador, a vida, a arma, as pérolas e o fim da fase e toca pelo `SaidaDeSom`, que guarda os volumes escolhidos (`VolumeEscolhido`).

### Entrada (`InputGestos`)

Lê o mapa `Jogo` de `Controles` e transforma o dedo ou o mouse em `AoTocar` e `AoDeslizar(Direcao)`. As setas imitam os deslizes e o espaço imita o toque. Com `Time.timeScale` em 0, nenhum gesto vale. O `Mergulhador` ouve só o `AoDeslizar`.

### Visão por ciclo

O `VeuDaVisao`, filho da câmera, ouve a `ProfundidadeDaPartida.AoMudar` e, quando o ciclo muda, passa em `TempoDaTroca` (no tempo do jogo) para o degrau novo. São dois quadrados brancos do tamanho da tela, com o material Sprite-Unlit (a luz 2D não os tinge): `Escuro` na ordem 16 e `Turvo` na 17. Todo o jogo fica de 15 para baixo; o HUD e as telas são Canvas em overlay e não escurecem. O `AcimaDoVeu` soma 20 à ordem dos desenhos de um prefab para ficar acima dos véus: sempre no mergulhador (a falta de ar avisa no próprio corpo), no aviso de peixe e na alga que puxa (desenhada por cima dele). A alga usa `Escurecer`, que tinge os sprites com a `VeuDaVisao.Claridade`, para escurecer junto com o mapa. A `Enguia` sobe só os raios, durante o choque. Os outros inimigos ficam debaixo dos véus e escurecem com o mapa.

## Camadas e colisão 2D

Criadas por **DeepDiver > Configuração > Camadas e matriz de colisão 2D** (`ConfigurarFisica2D`).

| Número | Camada |
|---|---|
| 6 | Mergulhador |
| 7 | Peixe |
| 8 | Chao |
| 9 | Parede |
| 10 | Ataque |
| 11 | Coletavel |

Regras da matriz: `Ataque` só colide com `Peixe`; `Coletavel` só com `Mergulhador`; `Peixe` não colide com `Peixe`. O resto colide com tudo. A pérola, o coração e a bolha de oxigênio ficam na camada `Coletavel`.

A matriz é a do Physics 2D clássico (Rigidbody2D e Collider2D). O pacote `com.unity.2d.physics` tem o próprio asset (`PhysicsCoreSettings2D`), que o jogo não usa.
