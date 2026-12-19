using DeepDiver.Cenario;
using DeepDiver.Tela;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta o fundo vivo (DIVE-56): o cenário de cada andar, as plantas, os cardumes, os raios de luz e
    /// a rocha embaixo da fase. As alturas vêm do componente Fase, e o lugar de cada peça, do fundo.json.
    /// Apaga e refaz o objeto Fase/Fundo.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarFundo.MontarNaFaseTeste
    /// </summary>
    public static class MontarFundo
    {
        private const string Nome = "Fundo";
        public const string CaminhoQuadrado = "Assets/Sprites/Quadrado.png";
        private const string Pasta = "Fundo";
        private const float PixelsPorUnidade = 16f;
        private const float LarguraDoCenario = 240f;

        // Cenário de cada andar, do topo para o fundo. Um quinto andar repetiria o último.
        private static readonly string[] Cenarios = { "fundo-recife", "fundo-ruinas", "fundo-caverna", "fundo-abismo" };

        // As raízes da caverna pendem do teto: a altura delas no fundo.json é a do topo, e não a da base.
        private const string PecaDoTeto = "planta-caverna";

        // Atrás de tudo, uma camada por ordem. As paredes escondem os cardumes na hora de dar a volta.
        private const int OrdemDoCenario = -20;
        private const int OrdemDosEnfeites = -19;
        private const int OrdemDosCardumes = -18;
        private const int OrdemDosRaios = -17;

        // Na frente das paredes, que descem até o fim da fase, e atrás do piso.
        private const int OrdemDaBase = MontarAndares.OrdemDasParedes + 1;

        // Quanto o cardume passa da face da parede antes de trocar de lado, em pixels da arte.
        private const float FolgaAtrasDaParede = 12f;

        // A água alta (a do alto) de cada cenário, na ordem dos Cenarios, e a mais escura do andar 4, que é a
        // cor da câmera (CORES, em pixel-art/fundo/cenas.py). A do andar 1 continua acima da fase em telas altas.
        public static readonly Color[] AguaDosCenarios =
        {
            new Color32(0x63, 0xBD, 0xE0, 255),
            new Color32(0x2F, 0x80, 0xC2, 255),
            new Color32(0x20, 0x55, 0x99, 255),
            new Color32(0x17, 0x38, 0x75, 255)
        };
        private static readonly Color TomDoFundo = new Color32(0x10, 0x26, 0x54, 255);

        // Atrás dos cenários: o tom do topo só aparece onde nenhum cenário cobre.
        private const int OrdemDoTopo = OrdemDoCenario - 1;

        [MenuItem("DeepDiver/Cena/Montar fundo")]
        public static void MontarNaFaseTeste()
        {
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out GameObject raiz, out ConfiguracaoFase configuracao))
            {
                return;
            }
            Montar(raiz, configuracao);
            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Fundo montado.");
        }

        public static void Montar(GameObject raiz, ConfiguracaoFase configuracao)
        {
            Transform antigo = raiz.transform.Find(Nome);
            if (antigo != null)
            {
                Object.DestroyImmediate(antigo.gameObject);
            }
            Transform fundo = new GameObject(Nome).transform;
            fundo.SetParent(raiz.transform, false);

            var fase = raiz.GetComponent<Fase>();
            var dados = new DadosDoFundo();
            float origem = raiz.transform.position.y;
            float meiaAltura = configuracao.AlturaEmUnidades * 0.5f;
            float largura = configuracao.LarguraEmUnidades + 2f * MontarAndares.SobraDosLados;

            // O tom do topo cobre a faixa do HUD e a sobra acima da fase, e desce, atrás do cenário, até o chão do
            // andar 1: na descida infinita ele fica preso à tela e cobre o espaço que o andar 1 tem a mais que os
            // outros, onde o cenário de 4 unidades que sobe para o topo não chega.
            float topoDaAgua = configuracao.TopoDaAgua - origem;
            float topoDoFundo = meiaAltura + MontarAndares.SobraVertical;
            float baseDoTopo = fase.AlturaDoAndar(1) - origem;
            SpriteRenderer acima = Criar(fundo, "Acima", AssetDatabase.LoadAssetAtPath<Sprite>(CaminhoQuadrado),
                new Vector2(0f, (baseDoTopo + topoDoFundo) * 0.5f), OrdemDoTopo);
            acima.transform.localScale = new Vector3(largura, topoDoFundo - baseDoTopo, 1f);
            acima.color = AguaDosCenarios[0];

            float[] topos = MontarCenarios(fundo, fase, origem, topoDaAgua);
            MontarEnfeites(fundo, dados, topos);
            MontarCardumes(fundo, dados, topos, configuracao);

            foreach ((string peca, int[] valores) in dados.Lista("raios"))
            {
                Sprite raio = ImportarArte.Imagem($"{Pasta}/{peca}");
                Criar(fundo, "Raio", raio, new Vector2(Horizontal(valores[0], raio), topoDoFundo - raio.bounds.extents.y),
                    OrdemDosRaios).gameObject.AddComponent<BalancoDaLuz>();
            }

            Sprite rocha = ImportarArte.Imagem("Cenario/base-rocha");
            RepetirNaHorizontal(Criar(fundo, "Base", rocha,
                new Vector2(0f, -meiaAltura - rocha.bounds.extents.y), OrdemDaBase), largura);

            if (Camera.main != null)
            {
                Camera.main.backgroundColor = TomDoFundo;
                EditorUtility.SetDirty(Camera.main);
            }
        }

        // Cada cenário termina na base do piso do andar dele. Devolve a altura do topo de cada um.
        private static float[] MontarCenarios(Transform fundo, Fase fase, float origem, float topoDaAgua)
        {
            var topos = new float[fase.QuantidadeDeAndares];
            float topoDoAndar = topoDaAgua;
            for (int andar = 1; andar <= topos.Length; andar++)
            {
                float baseDoAndar = fase.AlturaDoAndar(andar) - origem - MontarAndares.AlturaDoPiso;
                Sprite cenario = ImportarArte.Imagem($"{Pasta}/{Cenarios[Mathf.Min(andar, Cenarios.Length) - 1]}");
                float altura = cenario.bounds.size.y;
                if (!Mathf.Approximately(topoDoAndar - baseDoAndar, altura))
                {
                    Debug.LogWarning($"[DeepDiver] O andar {andar} tem {topoDoAndar - baseDoAndar} unidades de altura, " +
                                     $"e o cenário dele, {altura}. Ajuste o desenho em pixel-art/fundo/cenas.py.");
                }
                topos[andar - 1] = baseDoAndar + altura;
                Criar(fundo, $"Fundo_Andar_{andar}", cenario, new Vector2(0f, baseDoAndar + altura * 0.5f), OrdemDoCenario);
                topoDoAndar = baseDoAndar;
            }
            return topos;
        }

        // Valores: andar, x da esquerda, y da base (do topo, na peça do teto), adiantamento em quadros e espelho.
        private static void MontarEnfeites(Transform fundo, DadosDoFundo dados, float[] topos)
        {
            foreach ((string peca, int[] valores) in dados.Lista("enfeites"))
            {
                if (valores[0] > topos.Length)
                {
                    continue;
                }
                SpriteRenderer desenho = CriarAnimado(fundo, dados, peca, valores[3], OrdemDosEnfeites);
                float meia = desenho.sprite.bounds.extents.y;
                float y = topos[valores[0] - 1] - valores[2] / PixelsPorUnidade + (peca == PecaDoTeto ? -meia : meia);
                desenho.transform.localPosition = new Vector3(Horizontal(valores[1], desenho.sprite), y, 0f);
                desenho.flipX = valores[4] != 0;
            }
        }

        // Valores: andar, x de partida, y do topo, pixels por segundo (negativo vai para a esquerda) e onda em pixels.
        private static void MontarCardumes(Transform fundo, DadosDoFundo dados, float[] topos, ConfiguracaoFase configuracao)
        {
            int numero = 0;
            foreach ((string peca, int[] valores) in dados.Lista("cardumes"))
            {
                if (valores[0] > topos.Length)
                {
                    continue;
                }
                SpriteRenderer desenho = CriarAnimado(fundo, dados, peca, numero++, OrdemDosCardumes);
                Vector3 meia = desenho.sprite.bounds.extents;
                desenho.transform.localPosition = new Vector3(Horizontal(valores[1], desenho.sprite),
                    topos[valores[0] - 1] - valores[2] / PixelsPorUnidade - meia.y, 0f);

                PorParaNadar(desenho.gameObject, valores[3], valores[4],
                    (configuracao.LarguraEntreParedes * 0.5f + meia.x) * PixelsPorUnidade + FolgaAtrasDaParede);
            }
        }

        /// <summary>Põe um NadoDoCardume no objeto. Medidas em pixels da arte.</summary>
        public static void PorParaNadar(GameObject objeto, float velocidade, float onda, float alcance)
        {
            var ajustes = new SerializedObject(objeto.AddComponent<NadoDoCardume>());
            ajustes.FindProperty("velocidadeEmPixels").floatValue = velocidade;
            ajustes.FindProperty("ondaEmPixels").floatValue = onda;
            ajustes.FindProperty("alcanceEmPixels").floatValue = alcance;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        private static SpriteRenderer CriarAnimado(Transform fundo, DadosDoFundo dados, string peca, int adiantamento, int ordem)
        {
            (float ritmo, int[] numeros) = dados.Animacao(peca);
            Sprite[] quadros = System.Array.ConvertAll(numeros, numero => ImportarArte.Quadro($"{Pasta}/{peca}", numero));
            SpriteRenderer desenho = Criar(fundo, peca, quadros[adiantamento % quadros.Length], Vector2.zero, ordem);
            Animar(desenho.gameObject, quadros, ritmo, adiantamento);
            return desenho;
        }

        /// <summary>Põe ou ajusta o QuadrosEmLaco do objeto.</summary>
        public static void Animar(GameObject objeto, Sprite[] quadros, float ritmo, int adiantamento)
        {
            if (!objeto.TryGetComponent(out QuadrosEmLaco laco))
            {
                laco = objeto.AddComponent<QuadrosEmLaco>();
            }
            var ajustes = new SerializedObject(laco);
            PreencherQuadros(ajustes, quadros, ritmo);
            ajustes.FindProperty("adiantamento").intValue = adiantamento;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Os campos que o QuadrosEmLaco e o QuadrosUmaVez têm em comum.</summary>
        public static void PreencherQuadros(SerializedObject ajustes, Sprite[] quadros, float ritmo)
        {
            ajustes.FindProperty("quadrosPorSegundo").floatValue = ritmo;
            SerializedProperty lista = ajustes.FindProperty("quadros");
            lista.arraySize = quadros.Length;
            for (int i = 0; i < quadros.Length; i++)
            {
                lista.GetArrayElementAtIndex(i).objectReferenceValue = quadros[i];
            }
        }

        // O x do fundo.json conta da borda esquerda do cenário até a da peça, em pixels.
        private static float Horizontal(int x, Sprite peca)
        {
            return (x - LarguraDoCenario * 0.5f) / PixelsPorUnidade + peca.bounds.extents.x;
        }

        public static void RepetirNaHorizontal(SpriteRenderer desenho, float largura)
        {
            desenho.drawMode = SpriteDrawMode.Tiled;
            desenho.size = new Vector2(largura, desenho.sprite.bounds.size.y);
        }

        public static SpriteRenderer Criar(Transform pai, string nome, Sprite sprite, Vector2 posicao, int ordem)
        {
            var objeto = new GameObject(nome);
            objeto.transform.SetParent(pai, false);
            objeto.transform.localPosition = posicao;
            var desenho = objeto.AddComponent<SpriteRenderer>();
            desenho.sprite = sprite;
            desenho.sortingOrder = ordem;
            return desenho;
        }
    }
}
