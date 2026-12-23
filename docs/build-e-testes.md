# Build e testes

Como testar no PC, gerar o APK e instalar no celular.

## Testar no PC

1. Abra `Assets/Scenes/Praia.unity` para começar pelo menu, como no celular, ou `Assets/Scenes/Fase_Teste.unity` para ir direto à fase.
2. Na aba **Game**, troque para **Simulator** no menu do canto superior esquerdo. O mesmo está em **Window > General > Device Simulator**.
3. Escolha o aparelho de referência na barra do Simulator: **Huawei P40 Pro** (1200 x 2640, cerca de 20:9). A lista da Unity não tem um aparelho de exatamente 20:9.
4. Deixe a orientação em retrato.
5. Aperte **Play**. O clique do mouse na tela simulada vira toque no Input System (um dedo só: o Simulator não faz multitoque).
6. As setas e o espaço funcionam direto, com a janela do Game ou do Simulator em foco. Os controles estão em [jogabilidade.md](jogabilidade.md#controles).

O mapa `Controles` tem o mouse junto do toque, então arrastar e clicar funciona também na aba Game comum.

### Proporções

A câmera tem de mostrar a área inteira da fase (as duas paredes, o chão e a faixa do HUD) em qualquer proporção em retrato. Confira estas:

| Proporção | Como ver |
|---|---|
| 16:9 | Game view com resolução fixa **1080x1920** (menu de resolução > **+** > Fixed Resolution) |
| 19,5:9 | Simulator > **Google Pixel 5** (1080 x 2340) |
| 20:9 | Simulator > **Huawei P40 Pro**, ou Game view com **1080x2400** |

A câmera se ajusta sozinha quando a resolução muda, inclusive fora do Play Mode. O contorno ciano do gizmo da `CameraVerticalFixa`, na Scene view, marca a área da fase.

### Atalhos de teste

Com o jogo rodando, selecione o objeto `GerenciadorDaFase` e abra o menu do componente **Respiracao** (os três pontos):

| Item | O que faz |
|---|---|
| Testar: barra em 30% | Põe a barra em 30%, logo acima do alerta |
| Testar: barra em 10% | Põe a barra em 10%, já no alerta |
| Testar: barra vazia | Esvazia a barra, para ver o dano por falta de ar |
| Testar: repor uma bolha | Repõe o mesmo que uma bolha grande |

### O que olhar no Console

| Prefixo | Quem escreve | O que mostra |
|---|---|---|
| `[Fase]` | Scripts de `Assets/Scripts/Cenario` e os coletáveis | Começo, cota de cada profundidade, descida, baú, coletas e fim |
| `[Gestos]` | `InputGestos`, com **Log De Teste** ligado (já vem ligado na cena) | Cada gesto reconhecido |
| `[Combo]` | `Combo`, com **Log No Editor** ligado | Cada valor do combo e o fim |
| `[Respiração]` | `Respiracao`, com **Log No Editor** ligado | A barra a cada 10%, as reposições, o dano sem ar e os atalhos de teste |
| `[Arma]` | `Arma` | Avisos da faca |

`Combo` e `Respiracao` também têm **Log No Build**, que só escreve em build de desenvolvimento. Na cena, vem desligado.
| `[DeepDiver]` | Menus do Editor | O que cada menu fez ou o que faltou |

### Zerar o que fica salvo

As pérolas guardadas, o recorde, as compras da loja e os volumes ficam em PlayerPrefs (chaves `DeepDiver.Perolas`, `DeepDiver.Recorde`, `DeepDiver.Loja.*`, `DeepDiver.VolumeDosEfeitos` e `DeepDiver.VolumeDoAmbiente`). **Edit > Clear All PlayerPrefs** apaga tudo do projeto no seu PC.

## Gerar o APK

O Player Settings já está pronto: nome **DeepDiver**, pacote `com.nathanlucena.deepdiver`, só **Portrait**, **IL2CPP**, **ARM64** e Android mínimo 8.0 (API 26). O projeto não tem script de build: o APK sai pela janela **Build Profiles**.

1. No Unity Hub: **Installs > 6000.7.0f1 > Add modules > Android Build Support**, com OpenJDK e Android SDK & NDK Tools.
2. **File > Build Profiles > Android > Switch Platform**.
3. Confira em **Project Settings > Player > Android** se os valores acima continuam lá. Para refazê-los, rode **DeepDiver > Configuração > Player Settings do Android**.
4. Confira em **File > Build Profiles > Scene List** se a lista começa com `Praia` e `Fase_Teste`, nessa ordem. O app abre na primeira. Para refazer, rode **DeepDiver > Configuração > Cenas do build**.
5. Clique em **Build** e salve em `Builds/DeepDiver.apk`. A pasta `Builds/` fica fora do git.

## Instalar no celular

1. No celular, ligue as **Opções do desenvolvedor** e a **Depuração USB**.
2. Ligue o cabo e aceite o pedido de depuração na tela do celular.
3. Confira se o aparelho aparece:

```bash
adb devices
```

4. Instale, trocando a versão que já estiver lá (`-r`):

PowerShell:

```powershell
adb install -r .\Builds\DeepDiver.apk
```

bash:

```bash
adb install -r Builds/DeepDiver.apk
```

O `adb` vem nas Android SDK Platform Tools. O módulo Android da Unity traz uma cópia em `Editor/Data/PlaybackEngines/AndroidPlayer/SDK/platform-tools`, dentro da pasta da versão no Hub.

Para ver o log do jogo no celular:

```bash
adb logcat -s Unity
```

## Testes automatizados

O projeto não tem testes automatizados. O pacote `com.unity.test-framework` 1.9.0 está no `Packages/manifest.json`, mas não há pasta de testes nem Assembly Definition. Hoje, cada card é conferido à mão no Play Mode e no celular.

Para começar os testes, crie a pasta `Assets/Tests` com um Assembly Definition próprio, como pede o Unity Test Framework, e rode pela janela **Window > General > Test Runner**.
