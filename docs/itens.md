# Itens

O que o mergulhador pega na fase: a pérola, o coração e a bolha grande de oxigênio. O baú é um objetivo, mas aparece aqui porque também é pego ao chegar perto. Todos ficam na camada `Coletavel`, que só colide com o `Mergulhador`.

## Pérola

| Item | Valor |
|---|---|
| Prefab | `Assets/Prefabs/Perola.prefab` |
| Classe | `Perola` (herda de `Coletavel`) |
| Config | `Assets/Settings/ConfigPerola.asset` |
| Arte | `Assets/Sprites/Coletaveis/perola.png` |
| Colisor | Círculo de raio 0,2, em `Trigger` |

- Todo peixe derrotado solta uma pérola onde morreu (`Peixe.Morrer`).
- Ela afunda a 0,5 unidade por segundo e para a 0,2 unidade do chão do andar.
- Pega ao encostar, soma 1 (`Valor`) nas pérolas em risco da partida (`PerolasDaFase.Coletar`).
- As em risco vão para o total do aparelho só ao abrir um baú. Na morte, ou saindo pela pausa, elas se perdem.
- O total fica em PlayerPrefs, na chave `DeepDiver.Perolas` (`CarteiraDePerolas`). Mudar a chave zera o total de quem já jogou.
- Depois do fim da partida (`Encerrar`), nenhuma pérola é pega: ela fica onde está.
- "Pérola" é nome provisório da moeda.

### Pérola dupla

O `DropsDaFase` pode soltar uma segunda pérola, 0,55 unidade para o lado da primeira. A chance depende do nível do combo (veja [Chances de drop](#chances-de-drop)).

## Coração

| Item | Valor |
|---|---|
| Prefab | `Assets/Prefabs/Coracao.prefab` |
| Classe | `Coracao` (herda de `Coletavel`) |
| Config | `Assets/Settings/ConfigDrops.asset` (campos do grupo Coração) |
| Arte | `Assets/Sprites/Coletaveis/coracao-drop.png` |
| Colisor | Círculo de raio 0,25, em `Trigger` |

- O peixe derrotado às vezes solta um coração, 0,55 unidade para o lado oposto ao da pérola dupla.
- Ele afunda a 0,5 unidade por segundo e para a 0,4 unidade do chão. O desenho balança 1 pixel do jogo para cima e para baixo a cada 1,2 s.
- Pego, cura 1 coração (`Cura Do Coracao`).
- Com a vida cheia na hora do drop, sai uma pérola no lugar do coração.
- Se a vida encheu com o coração já na água, pegá-lo vale uma pérola (o `Valor` da `ConfigPerola`).
- Com o mergulhador morto, não é pego.

## Chances de drop

Sorteio do `SorteioDeDrops`, por nível do combo (veja [jogabilidade.md](jogabilidade.md#combo)). O peixe derrotado já conta no combo. O coração e a pérola dupla são independentes: os dois podem sair do mesmo peixe.

| Nível do combo | Combo | Coração | Pérola dupla |
|---|---|---|---|
| 0 | 0 ou 1 | 2% | 0% |
| 1 | 2 a 4 | 4% | 10% |
| 2 | 5 a 9 | 7% | 20% |
| 3 | 10 ou mais | 10% | 30% |

A chance da pérola dupla nunca passa de 75% (`Teto Da Dupla`), mesmo com bônus. O bônus (`DropsDaFase.BonusDaDupla`) existe para melhorias futuras e está em 0.

## Bolha grande de oxigênio

| Item | Valor |
|---|---|
| Prefab | `Assets/Prefabs/BolhaDeOxigenio.prefab` |
| Classe | `BolhaDeOxigenio` (não herda de `Coletavel`) |
| Quem solta | `SoltadorDeBolhas`, no objeto `GerenciadorDaFase` |
| Config | `Assets/Settings/ConfigRespiracao.asset` (grupo Bolhas grandes) |
| Arte | `Assets/Sprites/Coletaveis/bolha-grande-folha.png` (40x40 px por quadro) e `bolha-estouro-folha.png` (64x64), a 32 px por unidade |
| Colisor | Círculo de raio 0,55, em `Trigger` |

- Nasce sozinha num lugar livre junto ao chão de um andar sorteado e sobe a 0,3 unidade por segundo. O desenho aparece em 0,3 s, mas ela já pode ser pega.
- Estoura depois de 8 s ou perto do piso de cima, sem repor nada.
- Pega, repõe 20% da barra (`Respiracao.Repor`) e estoura.
- No máximo 2 ao mesmo tempo. O ritmo e o socorro estão em [jogabilidade.md](jogabilidade.md#bolhas-grandes).
- Na descida, a bolha do andar que sai some sem repor ar. As outras continuam subindo.
- Segue o tempo do jogo: na pausa e na descida, espera.

## Baú

| Item | Valor |
|---|---|
| Prefab | `Assets/Prefabs/NavioComBau.prefab` (só desenho, sem colisor) |
| Quem cuida | `ChegadaAoBau`, no objeto `GerenciadorDaFase` |
| Arte | `Assets/Sprites/Navio` |

- Aparece no andar 4 a cada 4 profundidades cumpridas.
- Aberto ao chegar a 0,5 unidade do desenho do baú (com o brilho): guarda as pérolas em risco e enche a barra de oxigênio.
- O passo a passo está em [jogabilidade.md](jogabilidade.md#baú).

| Campo do `ChegadaAoBau` | Valor na cena | O que faz |
|---|---|---|
| Andar | 4 | Posição na tela do andar em que o navio surge |
| Tempo Do Navio | 2,7 | Segundos do navio surgindo |
| Tempo Do Bau | 0,4 | Segundos do baú aparecendo e do coral saindo |
| Distancia Do Bau | 0,5 | Distância, em unidades, que já conta como chegar |
| Enfeites e Coral | | O Tilemap dos enfeites e o tile do coral que sai |

O tempo da saída do navio (0,5 s) vem da `ConfigFase` (`Tempo Da Saida Do Navio`).

## Cartas do baú

Cada baú oferece até 3 cartas do mar, e o jogador escolhe uma. Uma carta repetida sobe um nível, do I ao V. As cartas valem até o fim da partida: recomeçar recarrega a cena, e a partida nova começa sem nenhuma.

| Item | Valor |
|---|---|
| Config | `Assets/Settings/ConfigCartas.asset` |
| Quem guarda | `CartasDaPartida`, no objeto `GerenciadorDaFase` |
| Sorteio | `SorteioDeCartas`, que recebe o sorteador de fora (nos testes, pode ser fixo) |
| Ícones | `Assets/Sprites/Telas/icones-das-cartas.png`, na ordem do `TipoDeCarta` |

- O teto do baú é a profundidade cumprida ÷ 4: o baú da 4 oferece até o nível I, o da 8 até o II, e o da 20 em diante até o V.
- Cada carta oferecida mostra o próximo nível do jogador: carta nova é I, repetida é o nível atual + 1. Só entra a carta cujo próximo nível cabe no teto, e a carta em V sai do sorteio.
- As cartas oferecidas são sempre diferentes. Com menos de 3 possíveis, vêm as que houver.
- Ao abrir o baú: as pérolas são guardadas, o oxigênio enche, a `TelaDasCartas` desenha as sorteadas e só então o tempo para (`GerenciadorDaFase.ComecarEscolha`) e a tela abre. Tocar numa carta fecha a tela e sobe o nível dela, nessa ordem, para um erro no efeito não deixar o jogo parado; o tempo volta no `TerminarEscolha`, e só então o navio sai. A pausa e o voltar do Android não abrem por cima. Sem carta possível, o baú só guarda as pérolas.
- Quem aplica cada carta ouve `CartasDaPartida.AoEscolher` ou lê `Nivel(tipo)`. Cada nível vale o total, e não soma ao anterior.
- `EfeitosDasCartas` aplica as que só mudam números:
  - Coração de Coral: `Vida.DefinirMaximaAMais` (até o teto de 10 somando a roupa) e depois cura 1. No teto, só cura. O HUD ouve o `AoMudarMaxima`.
  - Maré Rápida: `Arma.MultiplicadorDaRecarga` = 1 − a parte que sai.
  - Guelras: `Respiracao.MultiplicarGasto(1 / (1 + bônus))`. No ciclo 0, a barra cheia passa de 33 s para 38 s no nível I.
  - Ostra da Sorte: `DropsDaFase.BonusDaDupla`, com o teto de 75% da `ConfigDrops`.
  - Concha Ímã: `ConchaIma`, na raiz do prefab do mergulhador. A cada passo, as pérolas a até o raio (em alturas do corpo, da borda do corpo até o meio da pérola) vão até ele a 10 unidades por segundo (`Velocidade Do Ima`). No V, o raio é metade da largura da tela. Os corações não vêm.
  - Bolha Escudo: `BolhaEscudo`, no filho `BolhaEscudo` do prefab, 4 px acima do meio do corpo. Pronta, ela barra o próximo golpe de qualquer inimigo (peixe, choque da enguia, baiacu, tubarão; decidido em 22/12/2026) pela porta `Vida.Bloqueio`, estoura e volta depois da recarga do nível. A falta de ar passa. Depois de barrar, o mergulhador fica invulnerável pelo tempo de um golpe, sem piscar. Os valores de cada nível estão em [balanceamento.md](balanceamento.md#cartas-do-baú).

## Itens da loja

A loja permanente (DIVE-83 e 84) tem duas abas. Em **Itens**, 5 itens com 3 níveis, comprados com pérolas em ordem. Em **Armas**, cada arma é comprada à parte, em qualquer ordem, e o jogador escolhe qual usar. Tela em `design/telas/loja.py` (DIVE-82, aprovada em 23/12/2026). Ícones em `Assets/Sprites/Telas/itens-da-loja.png` (DIVE-81, aprovados em 22/12/2026):

| Item | Nível 1 | Nível 2 | Nível 3 |
|---|---|---|---|
| Roupa | Roupa de Lona | Neoprene | Traje Abissal |
| Respirador | Snorkel | Cilindro de Ar | Pulmão de Coral |
| Máscara | Máscara Embaçada | Máscara de Vidro | Máscara de Cristal |
| Lanterna | Vela no Pote | Lanterna de Mão | Farol Abissal |
| Pés de pato | Pé de Pato Remendado | Nadadeira de Competição | Nadadeira de Arraia |

Armas: Arpão de Madeira (o jogador começa com ele), Arpão de Ferro e Tridente de Netuno. Na folha de ícones, elas são a linha 5. Preços e números em [balanceamento.md](balanceamento.md#loja).

Para criar uma arma: **Create > DeepDiver > Config da arma** em `Assets/Settings`, e uma linha nova em `Armas` da `ConfigLoja`, com uma `chave` que não muda mais (é ela que fica salva no aparelho). A primeira da lista é a arma inicial. Para a tela: o ícone na folha `itens-da-loja`, a arma em `ARMAS` no `design/telas/loja.py`, e então `loja.py`, `para_unity.py`, **Configurar importação** e **Montar loja na praia**. Com mais de 4 armas, a lista rola.

A máscara e a lanterna reduzem a água turva e a escuridão em 25%, 50% e 75% (`VeuDaVisao.RedutorDoTurvo` e `RedutorDaEscuridao`). Os itens valem desde o começo da partida (`ItensNaPartida`, DIVE-85): a roupa é a vida de partida, o respirador é o tamanho da barra, e os pés de pato mudam o nado e a distância segura em que os peixes nascem. As cartas do baú somam por cima, com a vida limitada a 10.

## Como criar um item novo

O caminho mais curto é um item que o peixe solta e que é pego ao encostar, como a pérola e o coração.

### 1. Classe

Crie `Assets/Scripts/Coletaveis/ItemNovo.cs`, no namespace `DeepDiver.Coletaveis`, herdando de `Coletavel`:

```csharp
namespace DeepDiver.Coletaveis
{
    public class ItemNovo : Coletavel
    {
        [SerializeField] private ConfigItemNovo config;

        protected override float VelocidadeDeQueda => config.VelocidadeDeQueda;
        protected override float AlturaDeRepouso => config.AlturaDeRepouso;

        // Chame logo depois de instanciar, com a altura do chão do andar.
        public void Soltar(float alturaDoChao)
        {
            CairAte(alturaDoChao);
        }

        // Devolva falso se não pode ser pego agora: ele fica onde está.
        protected override bool Entregar()
        {
            return true;
        }
    }
}
```

- O `Coletavel` já faz a queda, a coleta ao encostar e o `Recolher` da descida (o item que fica no andar que sai é entregue ao jogador).
- `Entregar` aplica o efeito. Receba no `Soltar` o que ele precisa (a `Vida`, a `PerolasDaFase`, a `Respiracao`).

### 2. Config

Crie `Assets/Scripts/Coletaveis/ConfigItemNovo.cs`, um `ScriptableObject` com `[CreateAssetMenu(fileName = "ConfigItemNovo", menuName = "DeepDiver/Config do item novo")]`. Crie o asset em `Assets/Settings`. Todo número do item fica nele.

### 3. Arte

Desenhe em `pixel-art/drops` (o `drops.py` desenha os itens de lá, a 32 px por unidade) e leve o PNG para `Assets/Sprites/Coletaveis` pelo `pixel-art/ferramentas/cenario.py`. Acrescente a `Folha`, com `pixelsPorUnidade: PixelsPorUnidadeDobrado`, em `Assets/Editor/Arte/ImportarArte.cs` e rode **DeepDiver > Arte > Configurar importação**. Veja [arte-e-audio.md](arte-e-audio.md).

### 4. Prefab

Use o `PrefabDeColetavel.Montar<ItemNovo>(caminho, sprite, raio, ajustar)` num script de editor, como o `LigarDrops` faz com o coração. Ele monta o corpo `Kinematic`, o colisor redondo em `Trigger`, a camada `Coletavel` e o desenho no filho `Visual`. Rodar de novo ajusta o prefab que já existe.

Se preferir à mão, duplique `Perola.prefab` e troque o componente.

### 5. Fazer aparecer

- Solto pelo peixe: acrescente o sorteio no `DropsDaFase.Soltar` e a chance na `ConfigDrops`. A conta do sorteio fica no `SorteioDeDrops`, que não sorteia sozinho.
- Que aparece sozinho, como a bolha: crie um componente no molde do `SoltadorDeBolhas`, no objeto `GerenciadorDaFase`, que só conta o tempo no `Jogando`.
- Um item que não herda de `Coletavel` precisa ser tratado na `DescidaDosAndares`, como as bolhas (`RetirarBolhasDoTopo`).

### 6. Conferir

1. Dê Play na `Fase_Teste` e derrote peixes até o item sair. Para testar, suba a chance no asset e volte depois.
2. Confira a queda, a coleta e o que acontece na descida.
3. Atualize este documento e o [balanceamento.md](balanceamento.md) no mesmo commit.
