using System.IO;
using DeepDiver.Cenario;
using DeepDiver.Tela;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta o fundo vivo (DIVE-56 e DIVE-110): um prefab por andar, com a fatia do panorama, as plantas, os bichos e,
    /// no andar 1, a água de cima e os raios de luz. A cada 4 andares as fatias formam um desenho só. Os 4 primeiros
    /// prefabs vão para a cena; os outros entram na descida (DescidaDosAndares). O lugar de cada peça vem do
    /// panoramas.json. Apaga e refaz o objeto Fase/Fundo: rode depois o Ligar profundidade e descida.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarFundo.MontarNaFaseTeste
    /// </summary>
    public static class MontarFundo
    {
        private const string Nome = "Fundo";
        public const string CaminhoQuadrado = "Assets/Sprites/Quadrado.png";
        private const string Pasta = "Mar";
        private const string PastaDosPrefabs = "Assets/Prefabs/Fundo";

        // A arte do fundo tem 32 pixels por unidade. A velocidade dos cardumes é em pixels do jogo, de 16.
        private const float PixelsPorUnidade = 32f;
        private const float PixelsDoJogoPorUnidade = 16f;
        private const float LarguraDoCenario = 480f;

        /// <summary>Andares com fundo próprio. Depois do último, a descida recomeça do segundo panorama.</summary>
        public const int Andares = 16;

        // Atrás de tudo, uma camada por ordem. As paredes escondem os cardumes na hora de dar a volta.
        private const int OrdemDoCenario = -20;
        private const int OrdemDosEnfeites = -19;
        private const int OrdemDosCardumes = -18;
        private const int OrdemDosRaios = -17;

        // Na frente das paredes, do piso, das algas e dos corais: na descida, os do andar novo sobem por trás dela.
        // Atrás dos peixes, que começam na ordem 5.
        private const int OrdemDaBase = 3;

        // Quanto o cardume passa da face da parede antes de trocar de lado, em pixels do jogo.
        private const float FolgaAtrasDaParede = 12f;

        // A água acima do andar 1 é a do alto da primeira fatia. O tom mais escuro é a cor da câmera.
        private static readonly Color AguaDeCima = new Color32(0x63, 0xBD, 0xE0, 255);
        private static readonly Color TomDoFundo = new Color32(0x10, 0x26, 0x54, 255);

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
            float origem = raiz.transform.position.y;
            float meiaAltura = configuracao.AlturaEmUnidades * 0.5f;
            float largura = configuracao.LarguraEmUnidades + 2f * MontarAndares.SobraDosLados;

            MontarPrefabs(fase, configuracao, largura, meiaAltura + MontarAndares.SobraVertical - (fase.AlturaDoAndar(1) - origem));
            for (int andar = 1; andar <= fase.QuantidadeDeAndares; andar++)
            {
                var pecas = (GameObject)PrefabUtility.InstantiatePrefab(Molde(andar), fundo);
                pecas.transform.localPosition = new Vector3(0f, fase.AlturaDoAndar(andar) - origem, 0f);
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

        public static string NomeDoAndar(int andar) => $"Fundo_Andar_{andar:00}";

        /// <summary>Os prefabs do fundo, do andar 1 ao último.</summary>
        public static Object[] Moldes()
        {
            var moldes = new Object[Andares];
            for (int andar = 1; andar <= Andares; andar++)
            {
                moldes[andar - 1] = Molde(andar);
            }
            return moldes;
        }

        private static string CaminhoDoMolde(int andar) => $"{PastaDosPrefabs}/{NomeDoAndar(andar)}.prefab";

        private static GameObject Molde(int andar) => AssetDatabase.LoadAssetAtPath<GameObject>(CaminhoDoMolde(andar));

        // A origem de cada prefab é o meio da fase, na altura do chão do andar. Salvar por cima mantém o ID do arquivo.
        private static void MontarPrefabs(Fase fase, ConfiguracaoFase configuracao, float largura, float topoDaAgua)
        {
            Directory.CreateDirectory(PastaDosPrefabs);
            var dados = new DadosDoFundo();
            for (int andar = 1; andar <= Andares; andar++)
            {
                Transform molde = new GameObject(NomeDoAndar(andar)).transform;
                Sprite fatia = ImportarArte.Imagem($"{Pasta}/mar-{andar:00}");
                float altura = fatia.bounds.size.y;
                if (andar > 1 && !Mathf.Approximately(altura, fase.DistanciaEntreAndares))
                {
                    Debug.LogWarning($"[DeepDiver] A fatia do andar {andar} tem {altura} unidades de altura, e os andares " +
                                     $"têm {fase.DistanciaEntreAndares}. Ajuste o desenho em pixel-art/panoramas.");
                }
                // A fatia termina na base do piso.
                float topo = altura - MontarAndares.AlturaDoPiso;
                Criar(molde, "Fatia", fatia, new Vector2(0f, topo - altura * 0.5f), OrdemDoCenario);
                if (andar == 1)
                {
                    SpriteRenderer acima = Criar(molde, "Acima", AssetDatabase.LoadAssetAtPath<Sprite>(CaminhoQuadrado),
                        new Vector2(0f, (topo + topoDaAgua) * 0.5f), OrdemDoCenario);
                    acima.transform.localScale = new Vector3(largura, topoDaAgua - topo, 1f);
                    acima.color = AguaDeCima;
                    MontarRaios(molde, dados, topoDaAgua);
                }
                MontarEnfeites(molde, dados, andar, topo);
                MontarCardumes(molde, dados, andar, topo, configuracao);
                PrefabUtility.SaveAsPrefabAsset(molde.gameObject, CaminhoDoMolde(andar));
                Object.DestroyImmediate(molde.gameObject);
            }
        }

        private static void MontarRaios(Transform molde, DadosDoFundo dados, float topoDaAgua)
        {
            foreach ((string peca, int[] valores) in dados.Lista("raios"))
            {
                Sprite raio = ImportarArte.Imagem($"{Pasta}/{peca}");
                Criar(molde, "Raio", raio, new Vector2(Horizontal(valores[0], raio), topoDaAgua - raio.bounds.extents.y),
                    OrdemDosRaios).gameObject.AddComponent<BalancoDaLuz>();
            }
        }

        // Valores: andar, x da esquerda e y do topo, na fatia, adiantamento em quadros e espelho.
        private static void MontarEnfeites(Transform molde, DadosDoFundo dados, int andar, float topo)
        {
            foreach ((string peca, int[] valores) in dados.Lista("enfeites"))
            {
                if (valores[0] != andar)
                {
                    continue;
                }
                SpriteRenderer desenho = CriarAnimado(molde, dados, peca, valores[3], OrdemDosEnfeites);
                desenho.transform.localPosition = Lugar(valores, desenho.sprite, topo);
                desenho.flipX = valores[4] != 0;
            }
        }

        // Valores: andar, x de partida e y do topo, na fatia, pixels do jogo por segundo (negativo vai para a
        // esquerda) e onda em pixels do jogo.
        private static void MontarCardumes(Transform molde, DadosDoFundo dados, int andar, float topo,
            ConfiguracaoFase configuracao)
        {
            int numero = 0;
            foreach ((string peca, int[] valores) in dados.Lista("cardumes"))
            {
                numero++;
                if (valores[0] != andar)
                {
                    continue;
                }
                SpriteRenderer desenho = CriarAnimado(molde, dados, peca, numero, OrdemDosCardumes);
                desenho.transform.localPosition = Lugar(valores, desenho.sprite, topo);
                PorParaNadar(desenho.gameObject, valores[3], valores[4],
                    (configuracao.LarguraEntreParedes * 0.5f + desenho.sprite.bounds.extents.x) * PixelsDoJogoPorUnidade
                    + FolgaAtrasDaParede);
            }
        }

        private static Vector3 Lugar(int[] valores, Sprite peca, float topo)
        {
            return new Vector3(Horizontal(valores[1], peca), topo - valores[2] / PixelsPorUnidade - peca.bounds.extents.y, 0f);
        }

        /// <summary>Põe um NadoDoCardume no objeto. Medidas em pixels do jogo.</summary>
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

        // O x do panoramas.json conta da borda esquerda do cenário até a da peça, em pixels.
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
