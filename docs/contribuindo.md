# Contribuindo

Como o trabalho entra no repositório.

## Cards e sprints

- Cada tarefa é um card com código `DIVE-123`. Cada sprint tem código `DIVE-S13`.
- Uma branch e uma pull request por sprint, a partir da `main`: `DIVE-S13-slug`, com o slug curto em português e sem acento (exemplo: `DIVE-S9-respiracao-drops`).
- Todos os cards da sprint entram na mesma branch.

## Commits

Formato: `tipo(DIVE-123): mensagem`, com a mensagem em português, no imperativo da terceira pessoa e em minúsculas.

| Tipo | Quando |
|---|---|
| `feat` | Funcionalidade nova |
| `fix` | Correção |
| `docs` | Só documentação |
| `refactor` | Mudança de estrutura sem mudar o comportamento |
| `chore` | Configuração, pacotes e arquivos de projeto |

Exemplos do histórico:

```text
feat(DIVE-92): troca a barra de ar pelo aviso no mergulhador
fix(DIVE-92): traz de volta a barra de oxigênio no HUD
docs(DIVE-93): documenta arquitetura, regras, inimigos e itens
```

- Um assunto por commit. Adicione arquivo por arquivo; não use `git add .` nem `git add -A`.
- Todo asset vai com o `.meta` dele no mesmo commit.
- Não versione `Library/`, `Temp/`, `Logs/`, `UserSettings/`, `Builds/` nem os arquivos de IDE (veja o `.gitignore`).

## Pull request e merge

- A PR da sprint vai para a `main` quando todos os cards estão aprovados.
- O merge é feito pelo dono do repositório, com **merge commit** (não squash nem rebase), para manter o código do card em cada commit.
- Depois do merge, a próxima sprint sai de uma `main` atualizada.

## Documentação junto com a mudança

Quem muda uma regra ou um valor atualiza o documento correspondente no mesmo commit:

| Mudou | Atualize |
|---|---|
| Um valor em `Assets/Settings` ou num campo de cena ou prefab listado lá | [balanceamento.md](balanceamento.md) |
| Uma regra do jogo, um controle ou um tempo | [jogabilidade.md](jogabilidade.md) |
| Um inimigo, ou a forma de criar um | [inimigos.md](inimigos.md) |
| Um item, o baú, ou a forma de criar um | [itens.md](itens.md) |
| Uma classe, um evento, uma pasta ou uma camada | [arquitetura.md](arquitetura.md) |
| Um menu **DeepDiver**, a ordem deles ou a montagem das cenas | [cena-e-editor.md](cena-e-editor.md) |
| Um script de arte, uma medida, a importação ou um som | [arte-e-audio.md](arte-e-audio.md) |
| O build, a instalação ou os testes | [build-e-testes.md](build-e-testes.md) |
| Uma regra visual do HUD, do menu ou das telas | [design/guia-de-design.md](../design/guia-de-design.md) |

Os documentos descrevem o jogo como ele está. O que ainda não existe fica numa seção "Planejado (não implementado)" ou fora dos documentos.

## Projeto Unity

- Asset Serialization em **Force Text** e Version Control em **Visible Meta Files**: cenas e prefabs são texto e todo asset tem `.meta`.
- Imagens e sons vão pelo Git LFS: rode `git lfs install` uma vez na máquina antes de clonar.
- Pastas vazias têm um `.gitkeep`, para o `.meta` da pasta não ficar órfão num clone novo.
- Todo número ajustável fica num ScriptableObject em `Assets/Settings`, não fixo no código.
- Um arquivo por classe. Os namespaces seguem as pastas de `Assets/Scripts` (veja [arquitetura.md](arquitetura.md)).
- Antes de abrir a PR, confira a cena no Play Mode e, se mexeu em toque ou tela, no celular.
