# DeepDiver

Jogo mobile 2D, em tela vertical, de um mergulhador que caça peixes num mar de 4 andares. A cada cota de peixes cumprida, o cenário desce um andar, sem fim. O oxigênio acaba com o tempo e volta com as bolhas grandes e com o baú, que aparece a cada 4 profundidades e guarda as pérolas da partida.

Feito em Unity 6 com URP e 2D Renderer, para Android em retrato.

## Requisitos

- Unity **6000.7.0f1**. Use exatamente essa versão: outra versão migra o projeto.
- Git com **Git LFS** (`git lfs install` uma vez na máquina). Imagens e sons vão pelo LFS.
- Para gerar o APK: o módulo **Android Build Support**, com OpenJDK e Android SDK & NDK Tools. Não é preciso para testar no PC.
- Para refazer arte e sons: Python 3 (só a biblioteca padrão).

## Abrir e rodar

1. Clone com o LFS instalado:

```bash
git lfs install
git clone https://github.com/nathanlucena/deepDiver.git
```

   Se clonou antes de instalar o LFS, rode `git lfs pull` dentro da pasta.

2. No Unity Hub: **Projects > Add > Add project from disk** e escolha a pasta `deepDiver`. O projeto fica na raiz do repositório.
3. Abra com a 6000.7.0f1. Na primeira vez a Unity importa tudo e cria a `Library/`, o que leva alguns minutos.
4. Abra `Assets/Scenes/Fase_Teste.unity` para ir direto à fase, ou `Assets/Scenes/Praia.unity` para começar pelo menu, como no celular.
5. Troque a aba **Game** para **Simulator**, em retrato, e aperte **Play**. As setas e o espaço funcionam no PC; o clique do mouse vira toque.

Aparelhos de referência e o APK estão em [docs/build-e-testes.md](docs/build-e-testes.md).

## Pastas

| Pasta | Conteúdo |
|---|---|
| `Assets/Scripts` | Código do jogo, no namespace `DeepDiver.*` |
| `Assets/Scenes` | `Praia` (abertura e menu) e `Fase_Teste` (o jogo), nessa ordem no build |
| `Assets/Settings` | Configs de jogo (ScriptableObjects) e os assets do URP |
| `Assets/Prefabs` | Mergulhador, peixes, itens, navio e efeitos |
| `Assets/Sprites`, `Assets/Animacoes`, `Assets/Tiles`, `Assets/Materiais` | Arte importada, animações, tiles e materiais |
| `Assets/Audio` | Sons em WAV |
| `Assets/Input` | Mapa de controles `Controles.inputactions` e a classe gerada |
| `Assets/Editor` | Scripts do menu **DeepDiver** |
| `pixel-art` | Fontes da arte e dos sons e os scripts Python que os geram |
| `design` | Guia de design e as peças do HUD, do menu e das telas |
| `docs` | Documentação |

## Documentação

| Documento | O que tem |
|---|---|
| [docs/jogabilidade.md](docs/jogabilidade.md) | Regras do jogo: controles, movimento, combate, cota, combo, descida, baú, oxigênio, pérolas, pausa e fim |
| [docs/inimigos.md](docs/inimigos.md) | Peixe passivo e agressivo, nascimento e como criar um inimigo novo |
| [docs/itens.md](docs/itens.md) | Pérola, coração, bolha de oxigênio, baú, chances de drop e como criar um item novo |
| [docs/balanceamento.md](docs/balanceamento.md) | Todos os números de `Assets/Settings`, com arquivo, campo e efeito |
| [docs/arquitetura.md](docs/arquitetura.md) | Pastas, namespaces, configs, objetos da cena, estados, eventos e camadas de colisão |
| [docs/cena-e-editor.md](docs/cena-e-editor.md) | Menus **DeepDiver**, ordem de rodar, batchmode e montagem das cenas |
| [docs/arte-e-audio.md](docs/arte-e-audio.md) | Scripts de arte e som, medidas, importação e áudio |
| [docs/build-e-testes.md](docs/build-e-testes.md) | Teste no PC, APK, instalação por `adb` e testes automatizados |
| [docs/contribuindo.md](docs/contribuindo.md) | Branches, commits, PR e a regra de atualizar a documentação |
| [design/guia-de-design.md](design/guia-de-design.md) | Regras visuais do HUD, do menu e das telas |
