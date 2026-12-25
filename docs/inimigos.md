# Inimigos

Hoje o jogo tem sete inimigos: cinco peixes (o passivo, o agressivo, o peixe-espada, o baiacu e a enguia elétrica), a alga que puxa e o tubarão, que atravessa a tela e não morre.

## Regras comuns

- O peixe nada de parede a parede no andar em que nasceu, numa altura sorteada ao nascer, com uma ondulação leve. Vira ao chegar perto da parede.
- O corpo é `Kinematic` e o colisor é `Trigger`: ele não sente gravidade e não empurra o mergulhador.
- Encostar tira 1 coração do mergulhador (componente `DanoAoEncostar`, alvo na camada `Mergulhador`). Encostado, ele tira outro quando a invulnerabilidade do mergulhador acaba.
- A arma tira 1 de vida. Todos têm 1 de vida, então morrem no primeiro golpe. A exceção é o baiacu, que fica imune enquanto avisa e está grande. Com mais de 1, um peixe só leva outro golpe depois de 0,3 s de invulnerabilidade (`Tempo Invulneravel` da `ConfigVida`).
- Ao morrer: solta uma pérola, dá lugar ao efeito de derrota e avisa a `Fase` (`AvisarMorte`), que conta para a cota, o combo e os drops.
- O efeito de derrota (`PeixePassivoDerrotado`, `PeixeAgressivoDerrotado`, `PeixeEspadaDerrotado`, `AlgaQuePuxaDerrotada`, `BaiacuDerrotado` e `EnguiaDerrotada`, componente `EfeitoDeDerrota`) toca a animação de dano, sobe até 0,5 unidade (menos perto do piso de cima) e some em 0,5 s, no relógio real. É só desenho.
- Na descida, o peixe do andar que sai da tela é retirado (`Peixe.Retirar`): não solta pérola e não conta para a cota.

## Peixe passivo

| Item | Valor |
|---|---|
| Prefab | `Assets/Prefabs/PeixePassivo.prefab` |
| Classe | `Peixe` |
| Config de movimento | `Assets/Settings/ConfigPeixePassivo.asset` |
| Config de vida | `Assets/Settings/VidaPeixePassivo.asset` |
| Quadro da arte | 64x48 px da imagem, a 32 por unidade: 2 x 1,5 unidades (`Assets/Sprites/Personagens/peixe-passivo.png`) |
| Colisor | 1,125 x 0,8125 unidade (18x13 px) |
| Andares em que nasce | 1, 2, 3 e 4 |
| Peso no sorteio | 14 (42% dos nascimentos, com todos os tipos no sorteio) |

Comportamento: só patrulha, a 1,5 unidade por segundo. Não persegue.

## Peixe agressivo

| Item | Valor |
|---|---|
| Prefab | `Assets/Prefabs/PeixeAgressivo.prefab` |
| Classe | `PeixeAgressivo` (herda de `Peixe`) |
| Config de movimento | `Assets/Settings/ConfigPeixeAgressivo.asset` |
| Config de vida | `Assets/Settings/VidaPeixeAgressivo.asset` |
| Quadro da arte | 80x64 px da imagem, a 32 por unidade: 2,5 x 2 unidades (`Assets/Sprites/Personagens/peixe-agressivo.png`) |
| Colisor | 1,3125 x 1 unidade (21x16 px) |
| Andares em que nasce | 3 e 4 |
| Peso no sorteio | 6 (18% dos nascimentos, com todos os tipos no sorteio) |

Comportamento:

- Patrulha como o passivo, a 1,5 unidade por segundo.
- Persegue quando o mergulhador está vivo, no mesmo andar e mais ou menos na mesma altura: o centro do mergulhador até meia altura dele (`Fator Da Altura Na Perseguicao` 0,5) acima ou abaixo do centro do peixe.
- Perseguindo, nada a 2 unidades por segundo, só para os lados: a altura não muda. Abaixo dos 2,5 do nado do mergulhador, dá para fugir nadando.
- Se o mergulhador sai dessa faixa, volta à patrulha.
- Perseguindo, o desenho abre a boca (estado `Perseguindo` do Animator), sem perder o ritmo da cauda. Abre na hora e, se o mergulhador só saiu da faixa de altura, fecha 0,25 s depois (`Tempo De Boca Aberta` no prefab), para não piscar no limite. É só desenho: o nado e o dano não esperam. Com o mergulhador morto ou em outro andar, fecha na hora.
- Com o jogo rodando, selecione o peixe para ver a faixa no Scene: amarela quando persegue, cinza quando não.

## Peixe-espada

| Item | Valor |
|---|---|
| Prefab | `Assets/Prefabs/PeixeEspada.prefab`, criado por `DeepDiver > Inimigos > Montar peixe-espada` (`MontarPeixeEspada`) |
| Classe | `Peixe` |
| Config de movimento | `Assets/Settings/ConfigPeixeEspada.asset` |
| Config de vida | `Assets/Settings/VidaPeixeEspada.asset` |
| Quadro da arte | 136x48 px da imagem, a 32 por unidade: 4,25 x 1,5 unidades (`Assets/Sprites/Personagens/peixe-espada.png`) |
| Colisor do corpo | 1,625 x 0,5625 unidade (26x9 px), na raiz, com a `Vida` |
| Bico | filho `Visual/Bico`, 1,125 x 0,25 unidade, centro a 1,375 à frente do corpo |
| Andares em que nasce | 1, 2, 3 e 4 da tela, a partir do andar 3 da partida (`Andar Minimo` 3) |
| Peso no sorteio | 5 (15% dos nascimentos) |
| Vivos ao mesmo tempo | Sem limite próprio (`Limite De Vivos` 0), só o máximo da fase |

Comportamento:

- Só patrulha, como o passivo, a 1,8 unidade por segundo.
- O bico só dá dano: encostar tira 1 coração, e o golpe da arma nele não faz nada, porque o bico não tem `Vida`.
- O corpo leva golpe e, como nos outros peixes, também tira 1 coração ao encostar.
- O bico passa 1,125 unidade da frente do corpo, e a arma alcança uns 0,74 à frente do mergulhador. De frente, o bico encosta antes de a arma chegar ao corpo: o jeito é atacar por trás, por cima ou por baixo.
- O bico é filho do `Visual`, então vira junto com o desenho e fica sempre à frente.
- `Folga Da Parede` 1,25 cobre o bico: ele vira antes de o bico entrar na parede.

## Alga que puxa

| Item | Valor |
|---|---|
| Prefab | `Assets/Prefabs/AlgaQuePuxa.prefab`, criado por `DeepDiver > Inimigos > Montar alga que puxa` (`MontarAlgaQuePuxa`) |
| Classe | `AlgaQuePuxa` (herda de `Peixe`) |
| Configs | `ConfigAlgaQuePuxa.asset` (o puxão), `ConfigPeixeAlgaQuePuxa.asset` (a base de peixe, parada) e `VidaAlgaQuePuxa.asset` |
| Quadro da arte | 64x80 px da imagem, a 32 por unidade: 2 x 2,5 unidades, com a base no meio de baixo (`Assets/Sprites/Personagens/alga-que-puxa.png`) |
| Colisor do corpo | 0,875 x 0,75 unidade (14x12 px), do piso para cima. A raiz fica no piso |
| Área do puxão | 1,25 de largura, centrada nela, e 2 de altura, do piso para cima |
| Andares em que nasce | 1, 2, 3 e 4 da tela, a partir do andar 5 da partida (`Andar Minimo` 5) |
| Peso no sorteio | 4 |
| Vivos ao mesmo tempo | Sem limite próprio (`Limite De Vivos` 0), só o máximo da fase |

Comportamento:

- Fica parada no piso, balançando. Não nada e não ondula.
- Um golpe no corpo a mata, como num peixe. Encostar nela não tira coração.
- Quando o corpo do mergulhador entra na área do puxão, ela dá o bote: ele é puxado para o piso e até o x dela, e fica preso por 1 s depois de pôr os pés no chão (`Mergulhador.Prender`).
- Preso, ele não nada, não atende gestos e a arma fica desligada: senão ele mataria a alga ao pousar. Os peixes continuam vindo, e esse é o perigo.
- Ela segura com os tentáculos fechados por cima dele, desenhada na frente do mergulhador.
- Depois de soltar, ela passa 1,5 s sem pegar ninguém (`Tempo De Recarga`), para dar tempo de sair.
- Não pega quem está no meio de um piso. Quem acabou de dar a braçada, ainda todo no andar dela, é pego: a travessia é cancelada e ele fica no andar.
- Nasce pelo sorteio de lugar seguro, como os peixes: nunca perto do mergulhador.
- Na descida, a do andar 1 sai como os peixes. Se ela segurava o mergulhador, ele se solta sozinho quando o tempo acaba.
- Com o jogo rodando, selecione a alga para ver a área do puxão no Scene: magenta solta, vermelha segurando.

## Baiacu

| Item | Valor |
|---|---|
| Prefab | `Assets/Prefabs/Baiacu.prefab`, criado por `DeepDiver > Inimigos > Montar baiacu` (`MontarBaiacu`) |
| Classe | `Baiacu` (herda de `Peixe`) |
| Configs | `ConfigBaiacu.asset` (o ciclo e a área do grande), `ConfigPeixeBaiacu.asset` (a base de peixe) e `VidaBaiacu.asset` |
| Quadro da arte | 160x160 px da imagem, a 32 por unidade: 5 x 5 unidades, com o centro no meio (`Assets/Sprites/Personagens/baiacu.png`) |
| Colisor do corpo | 0,75 x 0,625 unidade (12x10 px): é o corpo pequeno, que leva golpe e dá dano |
| Área do grande | Círculo de raio 2,2 em volta do centro (4,4 de diâmetro). O corpo grande tem 3,75 e os espinhos chegam a 4,75 |
| Andares em que nasce | 2 e 3 da tela, a partir do andar 7 da partida (`Andar Minimo` 7) |
| Peso no sorteio | 4 |
| Vivos ao mesmo tempo | Sem limite próprio (`Limite De Vivos` 0), só o máximo da fase |

Comportamento:

- Ciclo sem fim: pequeno por 4 s, aviso por 1 s e grande por 2,5 s. Nasce pequeno, com os 4 s inteiros.
- Pequeno, nada de parede a parede como o passivo, mais devagar (1 por segundo). É menor que os outros peixes, um alvo difícil.
- No aviso ele para e pulsa, com os espinhos começando a sair. No grande, fica parado: infla em 0,25 s e a área de dano cresce junto.
- Só morre pequeno. No aviso, no grande e nos 0,3 s do murchar, a `Vida` fica `Imune`: o golpe não tira vida e ele não pisca.
- Grande, tira 1 coração de quem estiver dentro do círculo, também pelo andar de cima ou de baixo. Andares têm 4 de distância, então o grande invade um pouco os vizinhos.
- Só infla nas posições 2 e 3 da tela (`Andares Que Inflam`). Se uma descida o leva para a posição 1, ele murcha na hora, para não cobrir o HUD nem fechar a passagem do mergulhador.
- A área do grande não é um colisor: o sorteio de lugar seguro conhece só o corpo pequeno.
- Com o jogo rodando, selecione o baiacu grande para ver o círculo de dano no Scene.

## Enguia elétrica

| Item | Valor |
|---|---|
| Prefab | `Assets/Prefabs/Enguia.prefab`, criado por `DeepDiver > Inimigos > Montar enguia` (`MontarEnguia`) |
| Classe | `Enguia` (herda de `Peixe`) |
| Configs | `ConfigEnguia.asset` (o ciclo e os raios), `ConfigPeixeEnguia.asset` (a base de peixe) e `VidaEnguia.asset` |
| Quadro da arte | 128x64 px da imagem, a 32 por unidade: 4 x 2 unidades, com o centro no meio (`Assets/Sprites/Personagens/enguia.png`) |
| Raios do choque | Quadros de 64x112 px da imagem, a 32 por unidade: 2 x 3,5 unidades (`choque-da-enguia.png`), da altura livre do andar, que se emendam lado a lado, num filho `Choque` em modo Tiled |
| Colisor do corpo | 2,75 x 0,5625 unidade (44x9 px) |
| Andares em que nasce | 1, 2, 3 e 4 da tela, a partir do andar 9 da partida (`Andar Minimo` 9) |
| Peso no sorteio | 4 |
| Vivos ao mesmo tempo | 1 (`Limite De Vivos`) |

Comportamento:

- Ciclo sem fim: nada por 5 s, para e solta faíscas amarelas por 1,5 s, e dá o choque por 1,5 s. Nasce nadando, com os 5 s inteiros.
- No choque, raios azuis e brancos tomam o andar dela inteiro, de parede a parede e do chão ao piso de cima. No andar 1, que é mais alto, cobrem os 3,5 de baixo. O fundo não é preenchido, para não virar clarão.
- O choque tira 1 coração uma vez só de quem estiver no andar dela, contado pelo centro do corpo do mergulhador. Não passa para os andares vizinhos. Se ele estava invulnerável no começo, leva quando a proteção acabar, ainda dentro do choque.
- Para fugir: trocar de andar no aviso, ou matá-la. Um golpe a mata a qualquer momento, e o aviso e o choque acabam junto, porque os raios são filhos dela.
- Encostar nela tira coração, como em qualquer peixe.
- Na descida, a do andar 1 sai como os peixes e os raios somem com ela (`Peixe.AoRetirar`).

## Valores de movimento (`ConfigPeixe`)

| Campo | Passivo | Agressivo | Efeito |
|---|---|---|---|
| Velocidade | 1,5 | 1,5 | Unidades por segundo na patrulha |
| Velocidade Perseguicao | 2 | 2 | Unidades por segundo ao perseguir. Só o agressivo usa |
| Fator Da Altura Na Perseguicao | 0,5 | 0,5 | Parte da altura do mergulhador aceita acima ou abaixo. Só o agressivo usa |
| Meia Altura Do Desenho | 0,6875 | 0,8125 | Do centro à ponta de cima ou de baixo do maior quadro. Mantém o desenho fora dos pisos |
| Ondulacao | 0,125 | 0,125 | Quanto sobe e desce em volta da altura sorteada |
| Tempo Da Ondulacao | 2,5 | 2,5 | Segundos de uma ondulação completa |
| Espaco No Andar Do Topo | 3,9 | 3,9 | Quanto do andar 1 ele usa, do chão para cima. Acima disso um pulo do chão não alcança |
| Faixa Evitada | 1,3 a 1,73 | 1,39 a 1,82 | Alturas do centro que ele nunca usa, já com a ondulação |
| Folga Da Parede | 0,45 | 0,55 | Distância entre o colisor e a parede em que ele vira. Cobre a cauda |

Os valores podem mudar no Inspector com o jogo rodando: a `ConfigPeixe` avisa pelo evento `AoMudar`, e o peixe passa para a altura permitida mais próxima.

## Altura do nado

Cada peixe sorteia ao nascer uma altura do centro, medida do chão do andar, em todo o espaço em que o desenho cabe com a ondulação, menos a faixa evitada. A conta fica em `AlturasDeNado`.

| Peixe | Andares 2 a 4 | Andar 1 |
|---|---|---|
| Passivo | 0,81 a 1,18 ou 1,86 a 2,69 | 0,81 a 1,18 ou 1,86 a 3,09 |
| Agressivo | 0,94 a 1,27 ou 1,95 a 2,56 | 0,94 a 1,27 ou 1,95 a 2,96 |

- Com o mergulhador no chão, a arma alcança os peixes da faixa de baixo. Para os da faixa de cima, é preciso subir, descer ou pular na hora certa.
- Nenhum peixe nasce entre as duas faixas: ali a arma não o alcança do chão e ele bateria de frente na cabeça do mergulhador.
- Dois peixes no mesmo andar nascem com pelo menos 0,6 unidade de diferença de altura (`Diferenca De Altura`). Se não couber, a diferença diminui.

## Como um peixe nasce

Quem cuida é o `PosicionadorDePeixes`, no objeto `Fase`, com a `ConfigFaseTeste`.

1. O tipo é sorteado pelo peso das linhas da lista **Peixes**, contando só os tipos que o andar já liberou (`Andar Minimo`). Se o tipo sorteado não tem lugar, tenta os outros.
2. O andar é sorteado entre os da linha, sem passar de 3 peixes por andar. Depois vêm a altura e a posição.
3. O lugar precisa ser seguro: longe do mergulhador (pelo **Tempo Para Reagir**, 0,5 s), longe dos outros peixes (**Folga Entre Peixes**, 0,2) e com a cauda fora da parede. Sem lugar, tenta de novo a cada 0,2 s.
4. As bolhas do prefab `Assets/Prefabs/AvisoDePeixe.prefab` sobem do lugar por 0,7 s.
5. Se o lugar deixar de ser seguro durante o aviso, o aviso recomeça em outro lugar, o mais demorado de alcançar.
6. O peixe aparece aos poucos em 0,25 s. Isso é só desenho: ele já nada, causa dano e leva golpe.

Com os valores atuais, a distância segura de centro a centro fica em cerca de 3,2 unidades para os lados no passivo e 3,6 no agressivo, e cerca de 3,8 na vertical (5,3 enquanto o mergulhador troca de andar). O peixe só precisa estar longe numa das duas direções. A distância sai das velocidades, então se ajusta sozinha.

## Como criar um inimigo novo

O exemplo é um peixe com outro jeito de nadar. Todo inimigo herda de `Peixe` e nasce pelo `PosicionadorDePeixes`, mesmo que não nade: quem fica parado no piso devolve 0 no `Nadar` e sobrescreve o `SortearAltura` e o `LimitarAltura` com a altura do piso.

### 1. Arte

1. Desenhe os quadros numa pasta própria em `pixel-art/peixes/`, como a `agressivo/`, com um `montar.py` que use o `comum/montagem.py`. Ele grava a folha e o `animacoes.json` ali. As folhas soltas em `pixel-art/peixes/` e as de `alga/`, `baiacu/`, `enguia/` e `tubarao/` são as antigas, a 16 px por unidade, e o jogo não as usa.
2. Em `pixel-art/ferramentas/personagens.py`, acrescente a folha nova na lista de cópia e no `animacoes.json` geral. Rode o script: ele copia para `Assets/Sprites/Personagens`.
3. Em `Assets/Editor/Arte/ImportarArte.cs`, acrescente uma `Folha` com a largura do quadro, como `new Folha("Personagens/peixe-agressivo", 80, pixelsPorUnidade: PixelsPorUnidadeDobrado)`. Sem o `pixelsPorUnidade`, a folha entra a 16. Rode **DeepDiver > Arte > Configurar importação**.
4. Em `Assets/Editor/Arte/MontarAnimacoes.cs`, acrescente uma chamada `MontarPeixe("NomeDoPrefab", CriarClips("nome-da-folha", "NomeDoPrefab"))`. Rode **DeepDiver > Arte > Montar animações**. O clip `Dano` é usado pelo efeito de derrota.

Detalhes dos scripts em [arte-e-audio.md](arte-e-audio.md).

### 2. Código

Crie `Assets/Scripts/Peixes/PeixeNovo.cs` (um arquivo por classe), no namespace `DeepDiver.Peixes`, herdando de `Peixe`:

```csharp
namespace DeepDiver.Peixes
{
    public class PeixeNovo : Peixe
    {
        // Maior velocidade horizontal possível: o sorteio de lugar seguro usa este valor.
        public override float VelocidadeMaxima => Config.Velocidade;

        // Velocidade horizontal deste passo de física. A base patrulha de parede a parede.
        protected override float Nadar()
        {
            return base.Nadar();
        }
    }
}
```

- `Nadar` só decide a velocidade horizontal. A altura e a ondulação continuam com o `Peixe`.
- Use `Mergulhador`, `Fase`, `Corpo`, `Config`, `Sentido`, `Andar`, `TemParede(lado)` e `Virar(lado)`, que a base expõe.
- Para comportamento além do nado, sobrescreva o `FixedUpdate` chamando o `base.FixedUpdate()`.
- **Parte que só dá dano** (um bico, um espinho): crie um filho do `Visual` com `BoxCollider2D` Trigger e `DanoAoEncostar`, sem `Vida`. A arma não a fere, e ela vira junto com o desenho. Só o colisor da raiz leva golpe.
- **Momento em que não pode morrer:** ligue e desligue `Vida.Imune`. Ligado, a arma não tira vida.
- Se o novo comportamento precisa de números, crie um ScriptableObject próprio em `Assets/Scripts/Peixes` com `[CreateAssetMenu(menuName = "DeepDiver/...")]`. Não ponha número fixo no código.
- O dano por contato é do `DanoAoEncostar`. Um dano diferente pede outro componente na pasta `Combate`.

### 3. Configs

1. **Create > DeepDiver > Config de peixe**: salve em `Assets/Settings/ConfigPeixeNovo.asset` e preencha as medidas do desenho (`Meia Altura Do Desenho`, `Faixa Evitada`, `Folga Da Parede`).
2. **Create > DeepDiver > Config de vida**: salve em `Assets/Settings/VidaPeixeNovo.asset`.

### 4. Prefabs

Duplique `PeixePassivo.prefab` e `PeixePassivoDerrotado.prefab` e ajuste a cópia:

| Peça | O que conferir |
|---|---|
| Raiz | Camada `Peixe`. `Rigidbody2D` `Kinematic`. `BoxCollider2D` com `Is Trigger`, do tamanho do corpo |
| Componente do peixe | Troque o `Peixe` pelo `PeixeNovo`. Ligue `Config`, `Visual`, `Camada Parede` (`Parede`), `Perola` (`Assets/Prefabs/Perola.prefab`) e `Efeito De Derrota` (o prefab derrotado novo) |
| `Vida` | `Config` com a `VidaPeixeNovo` e `Visual` com o filho dos sprites |
| `DanoAoEncostar` | `Alvos` na camada `Mergulhador` |
| Filho `Visual` | `SpriteRenderer` e `Animator` com o controller de `Assets/Animacoes/NomeDoPrefab` |
| Prefab derrotado | `SpriteRenderer`, `Animator` com o mesmo controller e `EfeitoDeDerrota` |

### 5. Registrar para nascer

Abra `Assets/Settings/ConfigFaseTeste.asset` e acrescente uma linha na lista **Peixes**:

| Campo | O que pôr |
|---|---|
| Tipo | O prefab novo |
| Peso | Chance contra a soma dos pesos dos tipos já liberados pelo andar. Com 0, ele não nasce |
| Andares | Posições na tela, de 1 (topo) a 4 (fundo) |
| Andar Minimo | Andar da partida a partir do qual ele aparece (a posição na tela mais as descidas). Só nasce depois que o mergulhador chega lá, e nunca num andar acima. Com 0 ou 1, desde o começo |
| Limite De Vivos | Máximo do tipo ao mesmo tempo, contando o que está em aviso. Com 0, sem limite próprio |

O `PosicionadorDePeixes` avisa no Console se a linha estiver incompleta.

### 6. Conferir

1. Abra `Assets/Scenes/Fase_Teste.unity` e dê Play.
2. Confira no Console as linhas `[Fase]` de cota e o nascimento sem aviso de linha incompleta.
3. Confira que o peixe vira antes da parede, que a arma o acerta e que ele solta a pérola.
4. Atualize este documento e o [balanceamento.md](balanceamento.md) no mesmo commit (veja [contribuindo.md](contribuindo.md)).

## Tubarão

| Item | Valor |
|---|---|
| Prefab | `Assets/Prefabs/Tubarao.prefab`, criado por `DeepDiver > Inimigos > Montar tubarão` (`MontarTubarao`) |
| Classe | `Tubarao` (herda de `Peixe`, com `VemDeFora` verdadeiro) |
| Configs | `ConfigTubarao.asset` (aviso e passagem), `ConfigPeixeTubarao.asset` (a base de peixe) e `VidaTubarao.asset` |
| Quadro da arte | 192x80 px da imagem, a 32 por unidade: 6 x 2,5 unidades, com o centro no meio (`Assets/Sprites/Personagens/tubarao.png`) |
| Rosto de aviso | Quadros de 64x80 px da imagem, a 32 por unidade: 2 x 2,5 unidades, só a cabeça (`rosto-do-tubarao.png`), com a âncora no meio da borda esquerda, num filho `Rosto` |
| Colisor do corpo | 5 x 1 unidade (80x16 px) |
| Andares em que nasce | 1, 2, 3 e 4 da tela, a partir do andar 11 da partida (`Andar Minimo` 11) |
| Peso no sorteio | 3 |
| Vivos ao mesmo tempo | 1 (`Limite De Vivos`) |

Comportamento:

- Nasce sem as bolhas de aviso e sem a conta de lugar seguro: o sorteio só escolhe o andar e a metade dele, de cima ou de baixo. O lado, esquerdo ou direito, é sorteado ao nascer.
- O rosto aparece na parede daquele lado, na altura da passagem, por 1 s, abrindo a boca. É o tempo de sair da faixa.
- Depois, ele atravessa o andar de fora a fora em 1 s, naquela altura, e some do outro lado.
- Tira 1 coração se encostar no mergulhador, uma vez por passagem. Se ele estava invulnerável, leva quando a proteção acabar, se ainda encostar.
- Os peixes do mesmo andar em que ele encosta saem do jogo com a animação de derrota (`Peixe.SerLevado`), mas não soltam pérola e não contam para a cota, o combo nem os drops.
- Não morre: a vida fica imune o tempo todo.
- Na descida, sobe junto como os peixes, e o do andar 1 sai.
