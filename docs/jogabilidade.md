# Jogabilidade

Regras do jogo como estão no código hoje. Os valores citados vêm dos assets de `Assets/Settings`; a tabela completa está em [balanceamento.md](balanceamento.md).

## Resumo

O mergulhador nada sozinho para os lados num mar de 4 andares visíveis. A arma ataca sozinha quem fica na frente dele. Cada profundidade tem uma cota de peixes: cumprida a cota, o cenário desce um andar e a próxima profundidade começa. A descida não tem fim. A partida só acaba quando o mergulhador morre, por dano dos peixes ou por falta de ar.

## Controles

O jogo só responde a deslizes. O toque na tela (e o espaço) não faz nada: o evento `AoTocar` existe, sem ninguém ouvindo.

| Gesto | Tecla | O que faz |
|---|---|---|
| Deslize para o lado livre, parado na parede | Seta esquerda ou direita | Volta a nadar nessa direção |
| Deslize para o lado oposto, nadando | Seta oposta | Vira na hora e segue nadando. Vale também no ar, e a subida ou descida continua. Deslizar para o mesmo lado não muda nada |
| Deslize para cima, andares 2 a 4 | Seta para cima | Braçada: sobe um andar. Vale no chão e também descendo. O nado para os lados continua |
| Deslize para cima, andar 1 | Seta para cima | Pulo: sobe e volta para o mesmo andar, para se esquivar |
| Deslize para baixo, no chão | Seta para baixo | Mergulho: atravessa o chão e desce um andar. No andar 4 não faz nada |
| Deslize para baixo, subindo | Seta para baixo | Passa a descer na hora e pousa no andar em que está |

- Um deslize é o dedo andar pelo menos 0,2 polegada (`ConfigGestos`). Menos que isso é toque.
- Só a parede faz ele parar. Parado nela, o deslize em direção à parede não faz nada.
- Com o jogo parado (abertura, pausa, descida), nenhum gesto vale. O dedo que encostou com o jogo parado também não vale depois.
- O dedo que começa sobre um botão ou uma tela aberta não vira gesto.

### Subir e descer no ar

O andar em que ele está muda quando o corpo passa por inteiro pelo piso.

| Onde ele está | Deslize para cima, descendo | Deslize para baixo, subindo |
|---|---|---|
| Antes do piso, ou ainda no meio dele | Volta ao andar de onde saiu | Volta ao andar de onde saiu |
| Já por inteiro no andar novo | Sobe para o andar de cima | Desce e pousa no andar novo |
| Caindo depois de uma braçada | Sobe mais um andar | Já está descendo: nada muda |
| No andar 1 | Dá outro pulo. O limite da água o segura | Antecipa a volta ao chão |

- Dois deslizes para cima na mesma subida sobem um andar só.
- No ar, deslizar para baixo nunca leva a um andar abaixo. Para descer mais um, ele precisa pousar antes.
- Voltando pelo meio de um piso, outro deslize é ignorado até ele sair.

### Tempos de movimento

O mergulhador não usa gravidade: o `Mergulhador` define a velocidade vertical a cada passo (5 unidades por segundo), freando só perto do alto da subida. Morto, ele afunda à metade dessa velocidade. Medição registrada com Velocidade Vertical 5, Folga Da Subida 0,35, Altura Do Pulo 2,2, 4 unidades entre andares e passo de física de 0,02 s:

| Movimento | Tempo até pousar |
|---|---|
| Subir um andar | 1,06 s: 0,88 s subindo e 0,18 s da virada até o chão |
| Descer um andar | 0,82 s |
| Pulo no andar 1 | 1,00 s |
| Do andar 4 ao 1, emendando os deslizes no ar | 2,8 a 3,1 s |

Se mudar a velocidade ou a distância entre andares, teste a braçada e o pulo de novo.

## Arma

- Está sempre ativa: atinge todo peixe que entra na área na frente do mergulhador, sem toque nem tecla. Por trás ela não atinge.
- A arma em uso é a escolhida na loja: Arpão de Madeira (a inicial), Arpão de Ferro ou Tridente de Netuno. Ela aparece na mão do mergulhador. A área e a recarga de cada uma estão em [balanceamento.md](balanceamento.md#armas). Todas tiram 1 de vida.
- Depois de um golpe que tira vida, recarrega (0,5 s no Arpão de Madeira) e não atinge ninguém nesse tempo. O desenho da arma mostra a carga, da mão até a ponta.
- Vários peixes no mesmo passo são um golpe só: todos levam dano e a recarga começa uma vez.
- Com o mergulhador morto, a arma é guardada.

## Vida e corações

- O mergulhador tem 3 corações (`VidaMergulhador`). Cada dano tira 1.
- Depois de um dano de peixe, ele fica 1 s sem levar dano, piscando.
- O peixe tira 1 coração ao encostar. Enquanto continuar encostado, tira outro quando a invulnerabilidade acaba.
- A falta de ar tira coração mesmo durante a invulnerabilidade e não dá invulnerabilidade.
- O coração que o peixe solta cura 1 (veja [itens.md](itens.md)).
- A alga que puxa não tira coração: ela puxa o mergulhador para o piso e o prende por 1 s, sem arma e sem gestos (veja [inimigos.md](inimigos.md#alga-que-puxa)).
- O baiacu grande tira coração de quem encosta, também pelo andar vizinho, e não leva golpe: só morre pequeno (veja [inimigos.md](inimigos.md#baiacu)).
- O choque da enguia tira 1 coração de quem estiver no andar dela, uma vez por choque. Dá para fugir trocando de andar ou matando a enguia antes (veja [inimigos.md](inimigos.md#enguia-elétrica)).
- O tubarão avisa com o rosto na parede por 1 s e atravessa o andar naquela altura em 1 s. Tira 1 coração de quem encosta e leva junto os peixes do caminho, que não contam para nada. Não morre: o jeito é sair da faixa (veja [inimigos.md](inimigos.md#tubarão)).
- O HUD mostra um coração por ponto de vida máxima, cheio ou vazio.

## Peixes, cota e profundidade

- A partida começa na profundidade 1, com 5 peixes já na água.
- Os peixes nascem sem fim, um de cada vez, no mínimo a cada 1,2 s. Bolhas avisam o lugar 0,7 s antes.
- Cada profundidade tem uma cota de peixes a derrotar. O HUD mostra quantos faltam.
- As profundidades se agrupam em ciclos de 4. A cada ciclo, a cota sobe 2, até 20, e o máximo de peixes ao mesmo tempo sobe 1, até 12.

| Profundidades | Ciclo | Cota | Máximo de peixes ao mesmo tempo |
|---|---|---|---|
| 1 a 4 | 0 | 10 | 10 |
| 5 a 8 | 1 | 12 | 11 |
| 9 a 12 | 2 | 14 | 12 |
| 13 a 16 | 3 | 16 | 12 |
| 17 a 20 | 4 | 18 | 12 |
| 21 em diante | 5 ou mais | 20 | 12 |

- Cada andar aceita no máximo 3 peixes ao mesmo tempo, contando o que está em aviso. Com 4 andares, 12 é o máximo que cabe.
- Só conta para a cota o peixe derrotado. O peixe que sai da tela na descida não conta.
- Os tipos de peixe estão em [inimigos.md](inimigos.md).

## Combo

- Cada peixe derrotado soma 1 ao combo e enche a barra de tempo. Dois no mesmo golpe somam 2.
- A barra esvazia em 2 s. Vazia, o combo volta a zero de uma vez.
- Levar dano não muda o combo.
- A pausa e a descida param a barra. A caminho do baú, a barra continua andando.
- Na derrota, o combo congela como está.

| Combo | Nível | Placa no HUD |
|---|---|---|
| 1 | 0 | Nada aparece, mas o tempo já conta |
| 2 a 4 | 1 | Escura |
| 5 a 9 | 2 | Laranja |
| 10 ou mais | 3 | Dourada |

A barra tem 4 casas de 0,5 s. A cada peixe, a placa fica creme e maior por 0,08 s. No último 0,5 s aparece um aro branco. No fim, o número fica apagado por 0,4 s e some.

O nível do combo muda a chance de drops extras (veja [itens.md](itens.md)).

## Descida

- Cumprida a cota, o jogo para (`Descendo`) e a câmera desce um andar em 0,6 s de relógio real. A tela continua com 4 andares.
- A descida espera o mergulhador estar de pé num chão. Durante uma braçada ou um mergulho, ela começa quando ele pousar.
- Durante a descida pendente, nenhum peixe novo nasce.
- O andar do topo sai da tela:
  - Os peixes dele somem sem contar para a cota e sem soltar pérola.
  - As bolhas de oxigênio dele somem sem repor ar.
  - As pérolas e os corações que ficaram nele são entregues ao jogador.
  - Se o mergulhador está nele, é levado junto até o novo andar do topo e fica 1 s sem levar dano, piscando.
- Quem está nos outros andares fica no mesmo lugar do mundo e passa a estar um andar acima na tela.

## Baú

- Ao cumprir a cota das profundidades 4, 8, 12 e assim por diante (múltiplas de 4), a fase vai para `RumoAoBau` antes da descida.
- O navio naufragado surge no andar 4 em 2,7 s. Depois o baú aparece em 0,4 s e o coral do piso daquele andar some.
- Enquanto o baú estiver na tela, nenhum peixe novo nasce. Os que estão na água continuam.
- O mergulhador que chega a 0,5 unidade do baú o abre:
  - As pérolas em risco vão para o total guardado.
  - A barra de oxigênio enche.
- O navio some em 0,5 s, o jogo volta ao `Jogando` e a descida acontece.
- No caminho do baú o tempo anda (peixes nadam, o combo esvazia), mas a barra de oxigênio não gasta.
- Morrer a caminho do baú é derrota normal.

## Oxigênio

### A barra

- A barra começa cheia, com 100.
- Ela gasta só no `Jogando`: para na pausa, na abertura, na descida e em todo o caminho até o baú.
- Gasto no ciclo 0: 3 por segundo (a barra cheia dura cerca de 33 s sem repor). A cada ciclo, o gasto sobe 5% do gasto inicial, até 4,5 por segundo.
- Repõe:
  - 20% da barra ao cumprir a cota de cada profundidade.
  - A barra inteira ao abrir o baú.
  - 20% da barra a cada bolha grande pega.

### Aviso de falta de ar

- No HUD, embaixo dos corações, a barra é azul com um risco fixo em 25%.
- Abaixo do limite do socorro (25% da barra), a barra fica vermelha e pisca em dois momentos de 0,25 s, e o risco some.
- Abaixo do mesmo limite, o próprio mergulhador avisa (`AvisoDeFaltaDeAr`): o corpo fica azul num pulso de 1,2 s e solta bolhinhas pela cabeça. A arma não muda de cor.
- O aviso some quando a barra volta acima do limite e na derrota.
- Vazia, a bolha do HUD fica apagada e a barra para de piscar.

### Sem ar

- Com a barra vazia, o mergulhador perde 1 coração a cada 4 s. O primeiro sai 4 s depois de a barra zerar.
- Qualquer reposição zera essa contagem.

### Bolhas grandes

- Bolhas grandes de oxigênio aparecem sozinhas, num lugar livre junto ao chão de um andar sorteado, e sobem devagar (0,3 unidade por segundo).
- No máximo 2 ao mesmo tempo. Com as duas na água, a próxima espera uma ser pega ou estourar.
- Cada uma estoura depois de 8 s ou ao chegar perto do piso de cima. Pega, ela estoura na hora e repõe 20% da barra.
- O intervalo médio entre bolhas é calculado para elas reporem 85% do gasto, se todas forem pegas. No ciclo 0 dá cerca de 7,8 s, com até 2,5 s a mais ou a menos.
- Com a barra abaixo de 25%, a próxima bolha vem em no máximo 4 s, se houver vaga na tela.
- O relógio das bolhas só anda no `Jogando`.

## Pérolas

- Todo peixe derrotado solta uma pérola. Ela afunda até perto do chão e é pega ao encostar.
- As pérolas pegas ficam em risco até o próximo baú. Abrir o baú guarda as em risco no total do aparelho.
- Na morte, as em risco se perdem. Sair pela pausa (Recomeçar ou Menu) também as perde.
- O HUD mostra todas as pérolas da partida, guardadas e em risco.
- A pausa avisa quantas pérolas em risco se perdem ao sair.
- A tela de derrota mostra as pérolas da partida guardadas no baú e as perdidas. O total do aparelho aparece na loja.

## Pausa e fim da partida

- A pausa abre pelo botão do HUD ou sozinha, quando o app vai para o segundo plano ou perde o foco. Só no `Jogando`, no `Descendo` e no `RumoAoBau`.
- Na pausa: Continuar (o painel some em 0,15 s e o jogo volta), Recomeçar (a fase recomeça do andar 1, sem a abertura) e Menu (volta para a praia). O voltar do Android, com a pausa aberta, é o Continuar.
- Na morte, o mergulhador afunda, os peixes continuam nadando e a tela de derrota abre 1,2 s depois.
- A tela de derrota mostra o andar alcançado, o recorde e as pérolas. O selo "Novo recorde!" só aparece quando o andar passa do recorde: igualar não conta, e morrer no andar 1 também não. Ela sai por Recomeçar, Loja (a praia com a loja aberta) ou Menu.
- A tela de vitória existe na cena, mas a descida infinita não a abre.

## Planejado (não implementado)

Itens de sprints futuras. Nenhum existe no código hoje.

- Desenho novo dos inimigos.
