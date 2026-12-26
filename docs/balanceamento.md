# Balanceamento

Todos os números ajustáveis do jogo, como estão nos assets de `Assets/Settings`. O valor do asset vale sobre o padrão escrito no C#. Quando um campo não está gravado no asset, vale o padrão do C#: esses casos estão marcados com "padrão do C#".

Os números estão com vírgula decimal. No Inspector, a Unity mostra o nome do campo separado em palavras (`gastoPorSegundo` aparece como **Gasto Por Segundo**).

Quem muda um valor atualiza esta tabela no mesmo commit (veja [contribuindo.md](contribuindo.md)).

## Peixes, cota, descida e baú

Arquivo: `Assets/Settings/ConfigFaseTeste.asset` (classe `ConfigFase`).

### Lista de peixes (`peixes`)

| Tipo | `peso` | `andares` | `andarMinimo` | `limiteDeVivos` | O que muda |
|---|---|---|---|---|---|
| `PeixePassivo` | 14 | 1, 2, 3 e 4 | 0 | 0 | Chance do tipo em cada nascimento, contra a soma dos pesos dos tipos liberados (40, com todos liberados a partir do andar 11), e onde ele pode nascer |
| `PeixeAgressivo` | 6 | 3 e 4 | 0 | 0 | Idem |
| `PeixeEspada` | 5 | 1, 2, 3 e 4 | 3 | 0 | Idem. `andarMinimo` 0 ou 1 é desde o começo; `limiteDeVivos` 0 é sem limite próprio |
| `AlgaQuePuxa` | 4 | 1, 2, 3 e 4 | 5 | 0 | Idem |
| `Baiacu` | 4 | 2 e 3 | 7 | 0 | Idem. Só nos dois andares do meio |
| `Enguia` | 4 | 1, 2, 3 e 4 | 9 | 1 | Idem. No máximo uma viva |
| `Tubarao` | 3 | 1, 2, 3 e 4 | 11 | 1 | Idem. Um por vez. Nasce sem as bolhas: o rosto dele é o aviso |

Entre 22/12/2026 e o fim da Sprint 15, os inimigos novos nasceram desde o andar 1 para os testes. Os valores acima são os do plano.

### Ritmo e lugar

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `peixesNoInicio` | 5 | Peixes já na água no começo, sem aviso |
| `maximoDeVivos` | 10 | Máximo de peixes ao mesmo tempo na profundidade 1, contando o que está em aviso |
| `aumentoDeVivosPorCiclo` | 1 | Quanto esse máximo cresce a cada ciclo |
| `tetoDeVivos` | 12 | O máximo nunca passa disto. `maximoPorAndar` vezes 4 andares também limita |
| `maximoPorAndar` | 3 | Máximo de peixes num andar. Com mais de 2, as alturas ficam mais próximas |
| `intervaloEntreNascimentos` | 1,2 | Segundos, no mínimo, entre um nascimento e o seguinte, já com o aviso |
| `tempoDeAviso` | 0,7 | Segundos de bolhas antes de o peixe aparecer |
| `tempoParaSurgir` | 0,25 | Segundos do desenho ficando opaco. O colisor vale desde o começo |
| `tempoParaReagir` | 0,5 | Nenhum peixe nasce onde o mergulhador possa encostar antes disto. Acima de 0,55, o agressivo fica sem lugar no andar do mergulhador quando ele está no meio |
| `folgaEntrePeixes` | 0,2 | Espaço livre mínimo entre dois peixes ao nascer, em unidades |
| `diferencaDeAltura` | 0,6 | Diferença mínima de altura entre dois peixes no mesmo andar. Diminui se não couber |

### Cota

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `cotaInicial` | 10 | Peixes a derrotar na profundidade 1 |
| `aumentoPorCiclo` | 2 | Quanto a cota cresce a cada ciclo |
| `profundidadesPorCiclo` | 4 | Profundidades em cada ciclo. Vale também para o máximo de peixes e para o gasto de ar |
| `tetoDaCota` | 20 | A cota nunca passa disto |

### Descida e baú

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `duracaoDaDescida` | 0,6 | Segundos do cenário subindo um andar, no relógio real. O jogo fica parado nesse tempo |
| `protecaoDepoisDaDescida` | 1 (padrão do C#) | Segundos sem dano do mergulhador levado junto na descida |
| `profundidadesEntreBaus` | 4 | O baú aparece ao cumprir a cota das profundidades múltiplas deste número |
| `tempoDaSaidaDoNavio` | 0,5 | Segundos do navio sumindo depois de o baú ser aberto |

## Oxigênio

Arquivo: `Assets/Settings/ConfigRespiracao.asset` (classe `ConfigRespiracao`).

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `barraMaxima` | 100 | Oxigênio da barra cheia |
| `gastoPorSegundo` | 3 | Gasto no ciclo 0. A barra cheia dura cerca de 33 s |
| `aumentoPorCiclo` | 0,05 | Quanto o gasto cresce por ciclo, em parte do gasto inicial (5%, 10%, 15%...) |
| `tetoDoGasto` | 4,5 | O gasto nunca passa disto. Com os valores atuais, chega nele no ciclo 10 |
| `intervaloDoDano` | 4 | Com a barra vazia, segundos entre um coração perdido e o seguinte |
| `devolucaoPorAndar` | 0,2 | Parte da barra devolvida ao cumprir uma cota |
| `fatorDeReposicao` | 0,85 | Parte do gasto que as bolhas repõem, se todas forem pegas. Abaixo de 1, a barra cai aos poucos |
| `valorDaBolha` | 0,2 | Parte da barra que cada bolha repõe |
| `variacaoDoIntervalo` | 2,5 | Segundos a mais ou a menos, no máximo, entre duas bolhas |
| `maximoNaTela` | 2 | Bolhas ao mesmo tempo na tela |
| `limiteDoSocorro` | 0,25 | Abaixo desta parte da barra: a próxima bolha vem de socorro, a barra do HUD fica vermelha e o mergulhador fica azul. O risco desenhado na barra fica em 25% mesmo se este valor mudar |
| `socorroMaximo` | 4 | Segundos, no máximo, até a bolha de socorro |
| `velocidadeDaBolha` | 0,3 | Unidades por segundo da bolha subindo |
| `tempoDaBolha` | 8 | Segundos, no máximo, da bolha na água |
| `tempoParaSurgirDaBolha` | 0,3 | Segundos do desenho da bolha aparecendo. Ela já pode ser pega |

O intervalo médio entre bolhas é `valorDaBolha x barraMaxima / (gasto do ciclo x fatorDeReposicao)`. No ciclo 0: 20 / (3 x 0,85), cerca de 7,8 s.

## Combo

Arquivo: `Assets/Settings/ConfigCombo.asset` (classe `ConfigCombo`).

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `tempoDaBarra` | 2 | Segundos até a barra esvaziar depois de cada peixe. Vazia, o combo zera |
| `minimoNaTela` | 2 | Combo a partir do qual a placa aparece (nível 1) |
| `inicioDoNivel2` | 5 | Combo a partir do qual a placa fica laranja (nível 2) |
| `inicioDoNivel3` | 10 | Combo a partir do qual a placa fica dourada (nível 3) |
| `tempoDoAcerto` | 0,08 | Segundos da placa creme e maior a cada peixe |
| `tempoDoAviso` | 0,5 | O aro branco aparece quando faltam estes segundos |
| `tempoDoFim` | 0,4 | Segundos do número final apagado na tela |

Os níveis também escolhem a linha de chances da `ConfigDrops`.

## Drops

Arquivo: `Assets/Settings/ConfigDrops.asset` (classe `ConfigDrops`).

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `porNivel[0]` | `coracao` 0,02, `perolaDupla` 0 | Chances sem combo |
| `porNivel[1]` | `coracao` 0,04, `perolaDupla` 0,1 | Chances no nível 1 |
| `porNivel[2]` | `coracao` 0,07, `perolaDupla` 0,2 | Chances no nível 2 |
| `porNivel[3]` | `coracao` 0,1, `perolaDupla` 0,3 | Chances no nível 3 |
| `tetoDaDupla` | 0,75 | A chance da pérola dupla nunca passa disto, com o bônus |
| `distanciaEntreDrops` | 0,55 | Distância para o lado entre dois drops do mesmo peixe, em unidades |
| `curaDoCoracao` | 1 | Corações recuperados ao pegar um |
| `velocidadeDoCoracao` | 0,5 | Unidades por segundo do coração afundando |
| `alturaDoCoracao` | 0,4 | Altura acima do chão em que ele para |
| `balancoEmPixels` | 1 | Quanto o desenho do coração sobe e desce, em pixels da arte |
| `tempoDoBalanco` | 1,2 | Segundos de um balanço completo |

## Pérola

Arquivo: `Assets/Settings/ConfigPerola.asset` (classe `ConfigPerola`).

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `valor` | 1 | Quanto cada pérola vale na contagem |
| `velocidadeDeQueda` | 0,5 | Unidades por segundo da pérola afundando |
| `alturaDeRepouso` | 0,2 | Altura acima do chão em que ela para |

## Mergulhador

Arquivo: `Assets/Settings/ConfigMergulhador.asset` (classe `ConfigMergulhador`).

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `velocidadeNado` | 2,5 | Unidades por segundo para os lados. Entra na distância segura do nascimento dos peixes |
| `velocidadeVertical` | 5 | Unidades por segundo para cima e para baixo: braçada, pulo, mergulho e queda |
| `folgaDaSubida` | 0,35 | Quanto os pés passam do piso de cima na braçada antes de ele descer e pousar |
| `alturaDoPulo` | 2,2 | Quanto ele sobe no pulo do andar 1 |

Mudou a velocidade vertical ou a folga? Teste a braçada e o pulo de novo.

## Vida

Arquivos: `Assets/Settings/VidaMergulhador.asset`, `VidaPeixePassivo.asset`, `VidaPeixeAgressivo.asset`, `VidaPeixeEspada.asset`, `VidaAlgaQuePuxa.asset`, `VidaBaiacu.asset`, `VidaEnguia.asset` e `VidaTubarao.asset` (classe `ConfigVida`). A alga, o baiacu e a enguia têm os mesmos valores do peixe-espada. O tubarão tem os do passivo, mas fica imune o tempo todo.

| Campo | Mergulhador | Peixe passivo | Peixe agressivo | Peixe-espada | O que muda no jogo |
|---|---|---|---|---|---|
| `vidaMaxima` | 3 | 1 | 1 | 1 | Golpes que aguenta. No mergulhador, também os corações do HUD |
| `tempoInvulneravel` | 1 | 0,3 | 0,3 | 0,3 | Segundos sem levar golpe depois de um dano |
| `intervaloPiscar` | 0,1 | 0,1 | 0,1 | 0,1 | Segundos entre aparecer e sumir enquanto pisca |

O HUD cabe 3 corações antes da placa do combo.

## Armas

Arquivos: `Assets/Settings/ConfigArpaoDeMadeira.asset`, `ConfigArpaoDeFerro.asset` e `ConfigTridenteDeNetuno.asset` (classe `ConfigArma`).

| Campo | Madeira | Ferro | Tridente | O que muda no jogo |
|---|---|---|---|---|
| `tamanhoDoGolpe` | x 1,3, y 0,9 | x 1,3, y 0,9 | x 1,9, y 1,3 | Largura e altura da área do golpe, em unidades |
| `centroDoGolpe` | x 0,65, y 0,125 | x 0,65, y 0,125 | x 0,95, y 0,125 | Centro da área em relação ao mergulhador virado para a direita. A altura acompanha a arma na mão do mergulhador |
| `dano` | 1 | 1 | 1 | Vida que cada golpe tira de cada alvo. Mais de 1 não muda nada enquanto todo inimigo tem 1 de vida |
| `tempoDeRecarga` | 0,5 | 0,35 | 0,5 | Segundos sem atingir ninguém depois de um golpe que tira vida |
| `corDescarregada` | r 0,3, g 0,3, b 0,4, a 1 | igual | igual | Cor da parte ainda não carregada do desenho da arma |
| `desenho` | `arpao-de-madeira` | `arpao-de-ferro` | `tridente-de-netuno` | A arma na mão. Quem liga é o **Ligar armas na mão** |
| `inicioDaCarga` | 16 | 16 | 18 | Coluna do desenho em que a carga começa: o cabo fica sempre aceso |

## Loja

Arquivo: `Assets/Settings/ConfigLoja.asset` (classe `ConfigLoja`). Valores aprovados em 23/12/2026.

| Item | Sem nível | Nível 1 | Nível 2 | Nível 3 | Efeito |
|---|---|---|---|---|---|
| Preço | | 100 | 300 | 800 | Pérolas, igual em todos os itens |
| Roupa | | 3 (já tem) | 4 | 5 | Corações |
| Respirador | 100 | 120 | 140 | 160 | Oxigênio |
| Máscara | 0 | 0,25 | 0,5 | 0,75 | Parte tirada da água turva |
| Lanterna | 0 | 0,25 | 0,5 | 0,75 | Parte tirada da escuridão |
| Pés de pato | 2,5 | 2,65 | 2,8 | 2,95 | Velocidade do nado |

Armas: Arpão de Madeira (já tem), Arpão de Ferro 300 e Tridente de Netuno 800. As barras `rapidez` e `alcance` (1 a 5) são só o desenho da tela: mudou a `ConfigArma`, acerte a barra.

## Peixes

Arquivos: `Assets/Settings/ConfigPeixePassivo.asset`, `ConfigPeixeAgressivo.asset` e `ConfigPeixeEspada.asset` (classe `ConfigPeixe`).

| Campo | Passivo | Agressivo | Espada | O que muda no jogo |
|---|---|---|---|---|
| `velocidade` | 1,5 | 1,5 | 1,8 | Unidades por segundo na patrulha |
| `velocidadePerseguicao` | 2 | 2 | 2 | Unidades por segundo perseguindo. Só o agressivo usa. Abaixo de 2,5 o mergulhador foge nadando |
| `fatorDaAlturaNaPerseguicao` | 0,5 | 0,5 | 0,5 | Parte da altura do mergulhador aceita acima ou abaixo do centro do peixe para perseguir. Só o agressivo usa |
| `meiaAlturaDoDesenho` | 0,6875 | 0,8125 | 0,6875 | Do centro à ponta do maior quadro. Muda as alturas permitidas |
| `ondulacao` | 0,125 | 0,125 | 0,125 | Quanto ele sobe e desce em volta da altura sorteada |
| `tempoDaOndulacao` | 2,5 | 2,5 | 2,5 | Segundos de uma ondulação completa |
| `espacoNoAndarDoTopo` | 3,9 | 3,9 | 3,9 | Altura do andar 1 que ele usa, do chão para cima |
| `faixaEvitada` | x 1,3, y 1,73 | x 1,39, y 1,82 | x 1,3, y 1,73 | Alturas do centro que ele nunca usa |
| `folgaDaParede` | 0,45 | 0,55 | 1,25 | Distância entre o colisor e a parede em que ele vira. No espada, cobre o bico |

## Alga que puxa

Arquivo: `Assets/Settings/ConfigAlgaQuePuxa.asset` (classe `ConfigAlgaQuePuxa`). A base de peixe dela fica em `ConfigPeixeAlgaQuePuxa.asset`: `velocidade` 0, `ondulacao` 0, `meiaAlturaDoDesenho` 2,5 e `folgaDaParede` 0,5, que a mantém longe da parede ao nascer; o resto é igual ao passivo.

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `larguraDoAlcance` | 1,25 | Largura da área do puxão, centrada nela |
| `alturaDoAlcance` | 2 | Altura da área do puxão, do piso para cima |
| `tempoPreso` | 1 | Segundos que o mergulhador fica preso, contados com os pés no piso |
| `tempoDeRecarga` | 1,5 | Segundos depois de soltar em que ela não pega ninguém. A ajustar no teste |

## Baiacu

Arquivo: `Assets/Settings/ConfigBaiacu.asset` (classe `ConfigBaiacu`). A base de peixe dele fica em `ConfigPeixeBaiacu.asset`: `velocidade` 1, `meiaAlturaDoDesenho` 0,5 e `folgaDaParede` 0,35; o resto é igual ao passivo.

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `tempoPequeno` | 4 | Segundos pequeno, contando o murchar. Só aí ele morre |
| `tempoDeAviso` | 1 | Segundos pulsando antes de inflar |
| `tempoGrande` | 2,5 | Segundos grande, contando o inflar |
| `tempoDeInflar` | 0,25 | Segundos em que a área de dano cresce, no começo do grande |
| `tempoDeMurchar` | 0,3 | Segundos no começo do pequeno em que ele ainda é imune |
| `raioGrande` | 2,2 | Raio da área de dano do grande, em unidades |
| `andaresQueInflam` | 2 e 3 | Posições da tela em que ele infla. Fora delas fica pequeno |

## Enguia elétrica

Arquivo: `Assets/Settings/ConfigEnguia.asset` (classe `ConfigEnguia`). A base de peixe dela fica em `ConfigPeixeEnguia.asset`: `velocidade` 1,2, `meiaAlturaDoDesenho` 0,625 e `folgaDaParede` 0,35; o resto é igual ao passivo.

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `tempoNadando` | 5 | Segundos nadando entre um choque e o aviso seguinte |
| `tempoDeAviso` | 1,5 | Segundos de faíscas, parada, antes do choque. É o tempo de fugir |
| `tempoDeChoque` | 1,5 | Segundos dos raios no andar. Tira 1 coração uma vez só |
| `alturaDoChoque` | 3,5 | Altura dos raios, em unidades, do chão do andar para cima. 3,5 é o espaço livre dos andares 2 a 4 |

## Tubarão

Arquivo: `Assets/Settings/ConfigTubarao.asset` (classe `ConfigTubarao`). A base de peixe dele fica em `ConfigPeixeTubarao.asset`: `meiaAlturaDoDesenho` 0,875 e `ondulacao` 0; a velocidade de lá não é usada.

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `tempoDeAviso` | 1 | Segundos do rosto na parede antes da passagem. É o tempo de sair da faixa |
| `tempoDaPassagem` | 1 | Segundos para ir de fora a fora. A velocidade sai daqui |
| `folgaForaDaTela` | 1 | Unidades além da parede, depois do próprio comprimento, onde ele começa e termina |
| `alturaDoAndar` | 3,5 | Espaço dividido em metade de cima e de baixo. A passagem fica a 0,875 ou a 2,625 do chão |

O intervalo entre os ataques é o mesmo dos outros nascimentos e depende do peso 3 no sorteio. Ajuste o peso ou o `limiteDeVivos` na `ConfigFaseTeste` se ele vier demais ou de menos.

## Cartas do baú

`Assets/Settings/ConfigCartas.asset`. Cada lista tem um valor por nível, do I ao V.

| Campo | Valor | O que faz |
|---|---|---|
| Cartas Por Bau | 3 | Cartas oferecidas em cada baú |
| Profundidades Por Nivel | 4 | O teto do baú é a profundidade cumprida dividida por isto, de 1 a 5 |
| Vida A Mais | 1, 2, 3, 4, 5 | Coração de Coral: corações a mais na vida máxima |
| Cura Ao Escolher | 1 | Coração de Coral: corações curados ao escolher, em qualquer nível |
| Teto De Vida | 10 | Vida máxima somando a roupa e a carta. Acima disso, a carta só cura |
| Recarga A Menos | 0,1 a 0,5 | Maré Rápida: parte da recarga do arpão que sai |
| Raio Do Ima | 0,5; 1; 1,5; 2,5; 0 | Concha Ímã: raio em corpos do mergulhador. 0 = metade da largura do andar |
| Velocidade Do Ima | 10 | Concha Ímã: unidades por segundo da pérola puxada |
| Recarga Do Escudo | 30, 25, 20, 15, 10 | Bolha Escudo: segundos para voltar depois de bloquear um golpe |
| Oxigenio A Mais | 0,15 a 0,75 | Guelras: o gasto de oxigênio é dividido por (1 + bônus) |
| Dupla A Mais | 0,1 a 0,5 | Ostra da Sorte: somado à chance da pérola dupla do combo |

## Gestos

Arquivo: `Assets/Settings/ConfigGestos.asset` (classe `ConfigGestos`).

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `distanciaMinimaPolegadas` | 0,2 | Distância do dedo, em polegadas, para contar como deslize. Menos é toque |
| `dpiPadrao` | 320 | Pontos por polegada usados quando o aparelho não informa o dpi |

## Áudio

Arquivo: `Assets/Settings/ConfigAudio.asset` (classe `ConfigAudio`).

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `volumeDosEfeitos` | 0,8 | Volume de todos os efeitos, até o jogador escolher outro no menu |
| `volumeDoGolpe` | 0,35 | Volume do golpe de ar em relação aos outros efeitos |
| `volumeDoAmbiente` | 0,35 | Volume do som de água, até o jogador escolher outro no menu |
| `tempoDeTransicao` | 1,05 | Segundos do som de água do silêncio ao volume dele |
| `ambienteNaPausa` | 0,4 (padrão do C#) | Parte do volume do som de água que continua na pausa |
| `tempoParaAbafar` | 0,3 (padrão do C#) | Segundos do som de água baixando na pausa e voltando no Continuar |

## Tela e câmera

Arquivos: `Assets/Settings/ConfiguracaoFaseTeste.asset` e `ConfiguracaoPraia.asset` (classe `ConfiguracaoFase`).

| Campo | Fase | Praia | O que muda no jogo |
|---|---|---|---|
| `pixelsPorUnidade` | 16 | 16 | Pixels da arte por unidade. Tem de ser igual ao Pixels Per Unit dos sprites |
| `larguraEmPixels` | 176 | 176 | Largura da área que a câmera sempre mostra |
| `alturaEmPixels` | 320 | 320 | Altura da área, com a faixa do HUD e os 4 andares |
| `alturaDoHudEmPixels` | 40 | 40 | Faixa do topo reservada ao HUD |
| `paredeEmPixels` | 6 | 6 | Parte de cada parede dentro da área |
| `sobraEmbaixoEmPixels` | 80 (padrão do C#) | 40 | Desenho que existe embaixo da área. Em telas mais altas, a sobra além disto vai para cima |
| `centro` | x 0, y 0 | x 0, y 0 | Centro da área no mundo |

## Visão por ciclo

Arquivo: `Assets/Settings/ConfigVisao.asset` (classe `ConfigVisao`). O degrau é o ciclo da profundidade: 0 nas profundidades 1 a 4, 1 nas 5 a 8, 2 nas 9 a 12. O desfoque do plano virou água turva: um segundo véu, que tira contraste sem borrar o pixel e sem custo no celular. A escuridão é a parte do brilho que some na tela: o `VeuDaVisao` a converte na opacidade certa para o espaço linear do projeto (`ConfigVisao.OpacidadeEmLinear`). A cor do turvo é escura porque, em linear, uma cor clara acende as partes escuras do fundo.

| Campo | Valor | O que muda no jogo |
|---|---|---|
| `escuridaoPorDegrau` | 0,12 | Parte do brilho que some a cada degrau |
| `tetoDaEscuridao` | 0,8 | A escuridão para aqui, no degrau 7 (profundidade 29) |
| `corDaEscuridao` | #050814 | Cor do véu escuro |
| `turvoPorDegrau` | 0,025 | Opacidade do véu turvo somada a cada degrau |
| `tetoDoTurvo` | 0,15 | O turvo para aqui, no degrau 6 |
| `corDoTurvo` | #1A3347 | Cor do véu turvo |
| `tempoDaTroca` | 0,6 | Segundos da passagem de um degrau ao outro, no tempo do jogo |

Redutores da loja: `VeuDaVisao.RedutorDaEscuridao` (lanterna) e `RedutorDoTurvo` (máscara) tiram 0,25, 0,5 ou 0,75 do véu.

## Valores fora de `Assets/Settings`

Alguns números ficam em componentes da cena ou dos prefabs. Mudam no Inspector.

| Onde | Campo | Valor | O que muda |
|---|---|---|---|
| `Fase` (cena) | `alturasDosAndares` | 2,5; -1,5; -5,5; -9,5 | Altura do chão de cada andar. A descida pede a mesma distância entre todos |
| `GerenciadorDaFase` (cena), `ChegadaAoBau` | `andar`, `tempoDoNavio`, `tempoDoBau`, `distanciaDoBau` | 4; 2,7; 0,4; 0,5 | Navio e baú (veja [itens.md](itens.md#baú)) |
| `GerenciadorDaFase` (cena) | `tempoParaRecomecar` | 0 | Com 0, a fase não recomeça sozinha na derrota: quem decide é a tela de derrota |
| `Telas/Derrota` (cena), `TelaDaDerrota` | `espera` | 1,2 | Segundos entre a morte e a tela de derrota |
| `Hud/AreaSegura/Oxigenio` (cena), `OxigenioNaTela` | `tempoDoPisca` | 0,25 | Segundos de cada momento do alerta da barra |
| `Mergulhador.prefab`, `AvisoDeFaltaDeAr` | `cor`, `forcaMinima`, `forcaMaxima`, `tempoDoPulso` | #2FA0FF; 0,6; 0,75; 1,2 | Azul do mergulhador sem ar e o pulso |
| `Mergulhador.prefab`, `BolhasMergulhador` | `bolhasNaBracada`, `bolhasNoDano` | 7; 5 | Rajadas de bolhas na braçada e no dano. Zero desliga |
| `AvisoDePeixe.prefab` | `bolhasNoInicio` | 4 | Bolhas que saem de uma vez no começo do aviso |
| `PeixePassivoDerrotado.prefab`, `PeixeAgressivoDerrotado.prefab` e `PeixeEspadaDerrotado.prefab` | `duracao`, `subida` | 0,5; 0,5 | Tempo e subida do efeito de derrota |
