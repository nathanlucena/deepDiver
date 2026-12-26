using DeepDiver.Cenario;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Liga a escuridão e a água turva por ciclo (DIVE-80): cria a ConfigVisao se ela não existir, põe o VeuDaVisao
    /// na câmera da Fase_Teste, com os dois véus, e o AcimaDoVeu nos prefabs que precisam ser vistos em qualquer
    /// degrau. Pode rodar de novo: só acerta as referências, e os valores da config ficam como estão. O Conferir
    /// testa os números de cada degrau sem abrir a cena.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.LigarVisao.LigarNaFaseTeste
    /// -executeMethod DeepDiver.EditorTools.LigarVisao.Conferir
    /// </summary>
    public static class LigarVisao
    {
        private const string CaminhoConfig = "Assets/Settings/ConfigVisao.asset";
        private const string MaterialSemLuz =
            "Packages/com.unity.render-pipelines.universal/Runtime/Materials/Sprite-Unlit-Default.mat";

        // Sempre acima: o mergulhador avisa a falta de ar no próprio corpo; o aviso de peixe só existe para ser visto;
        // a alga que puxa é desenhada por cima do mergulhador quando agarra, e por isso escurece pela cor. Da enguia,
        // só os raios (o filho "Choque"), durante o choque. Os outros inimigos ficam debaixo do véu.
        private static readonly (string prefab, bool sempre, bool escurecer, string filho)[] Acima =
        {
            ("Assets/Prefabs/Mergulhador.prefab", true, false, null),
            ("Assets/Prefabs/AlgaQuePuxa.prefab", true, true, null),
            ("Assets/Prefabs/AvisoDePeixe.prefab", true, false, null),
            ("Assets/Prefabs/Enguia.prefab", false, false, "Choque"),
        };

        [MenuItem("DeepDiver/Cena/Ligar escuridão por ciclo")]
        public static void LigarNaFaseTeste()
        {
            var semLuz = AssetDatabase.LoadAssetAtPath<Material>(MaterialSemLuz);
            if (semLuz == null)
            {
                Debug.LogError($"[DeepDiver] Faltou o material {MaterialSemLuz}. Nada foi alterado.");
                return;
            }
            foreach ((string prefab, bool sempre, bool escurecer, string filho) in Acima)
            {
                if (!PorAcima(prefab, sempre, escurecer, filho))
                {
                    return;
                }
            }
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out _, out _))
            {
                return;
            }
            Camera camera = Camera.main;
            var profundidade = Object.FindAnyObjectByType<ProfundidadeDaPartida>();
            if (camera == null || profundidade == null)
            {
                Debug.LogError("[DeepDiver] Faltou na cena a câmera principal ou a ProfundidadeDaPartida. " +
                               "Nada foi alterado na cena.");
                return;
            }
            Transform lugar = camera.transform.Find("VeuDaVisao");
            if (lugar == null)
            {
                lugar = new GameObject("VeuDaVisao").transform;
                lugar.SetParent(camera.transform, false);
            }
            // Na frente de tudo para a câmera; a ordem de desenho é que decide quem fica por cima.
            lugar.localPosition = new Vector3(0f, 0f, 1f);
            SpriteRenderer escuro = Veu(lugar, "Escuro", AcimaDoVeu.OrdemDoVeu, semLuz);
            SpriteRenderer turvo = Veu(lugar, "Turvo", AcimaDoVeu.OrdemDoVeu + 1, semLuz);

            var veu = new SerializedObject(PecasDaInterface.Obter<VeuDaVisao>(lugar.gameObject));
            veu.FindProperty("config").objectReferenceValue = CriarConfig();
            veu.FindProperty("profundidade").objectReferenceValue = profundidade;
            veu.FindProperty("cameraDoJogo").objectReferenceValue = camera;
            veu.FindProperty("escuro").objectReferenceValue = escuro;
            veu.FindProperty("turvo").objectReferenceValue = turvo;
            veu.ApplyModifiedPropertiesWithoutUndo();

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Escuridão por ciclo ligada na Fase_Teste.");
        }

        // Sem sprite no arquivo: o VeuDaVisao cria um quadrado branco ao abrir a cena.
        private static SpriteRenderer Veu(Transform lugar, string nome, int ordem, Material material)
        {
            Transform filho = lugar.Find(nome);
            if (filho == null)
            {
                filho = new GameObject(nome).transform;
                filho.SetParent(lugar, false);
            }
            var desenho = PecasDaInterface.Obter<SpriteRenderer>(filho.gameObject);
            desenho.sharedMaterial = material;
            desenho.sortingOrder = ordem;
            desenho.enabled = false;
            return desenho;
        }

        // Todos os desenhos do prefab (ou só os do filho dado), partículas incluídas, na ordem de agora: o AcimaDoVeu soma a subida no jogo.
        private static bool PorAcima(string caminho, bool sempre, bool escurecer, string filho)
        {
            GameObject raiz = PrefabUtility.LoadPrefabContents(caminho);
            if (raiz == null)
            {
                Debug.LogError($"[DeepDiver] Faltou o prefab {caminho}. Nada mais foi alterado.");
                return false;
            }
            Transform origem = raiz.transform;
            if (filho != null)
            {
                origem = System.Array.Find(raiz.GetComponentsInChildren<Transform>(true), t => t.name == filho);
                if (origem == null)
                {
                    Debug.LogError($"[DeepDiver] {caminho}: faltou o filho {filho}. Nada mais foi alterado.");
                    PrefabUtility.UnloadPrefabContents(raiz);
                    return false;
                }
            }
            Renderer[] desenhos = origem.GetComponentsInChildren<Renderer>(true);
            foreach (Renderer desenho in desenhos)
            {
                if (desenho.sortingOrder >= AcimaDoVeu.OrdemDoVeu)
                {
                    Debug.LogError($"[DeepDiver] {caminho}: {desenho.name} já está na ordem {desenho.sortingOrder}, " +
                                   $"acima do véu ({AcimaDoVeu.OrdemDoVeu}). Nada mais foi alterado.");
                    PrefabUtility.UnloadPrefabContents(raiz);
                    return false;
                }
            }
            var acima = new SerializedObject(PecasDaInterface.Obter<AcimaDoVeu>(raiz));
            SerializedProperty lista = acima.FindProperty("desenhos");
            lista.arraySize = desenhos.Length;
            for (int i = 0; i < desenhos.Length; i++)
            {
                lista.GetArrayElementAtIndex(i).objectReferenceValue = desenhos[i];
            }
            acima.FindProperty("sempre").boolValue = sempre;
            acima.FindProperty("escurecer").boolValue = escurecer;
            acima.ApplyModifiedPropertiesWithoutUndo();
            PrefabUtility.SaveAsPrefabAsset(raiz, caminho);
            PrefabUtility.UnloadPrefabContents(raiz);
            return true;
        }

        private static ConfigVisao CriarConfig()
        {
            if (AssetDatabase.LoadAssetAtPath<ConfigVisao>(CaminhoConfig) == null)
            {
                AssetDatabase.CreateAsset(ScriptableObject.CreateInstance<ConfigVisao>(), CaminhoConfig);
                AssetDatabase.SaveAssets();
                AssetDatabase.ImportAsset(CaminhoConfig, ImportAssetOptions.ForceSynchronousImport);
            }
            return AssetDatabase.LoadAssetAtPath<ConfigVisao>(CaminhoConfig);
        }

        /// <summary>Os números dos critérios de pronto do DIVE-80. Escreve ok ou FALHA no log.</summary>
        [MenuItem("DeepDiver/Cena/Conferir escuridão por ciclo")]
        public static void Conferir()
        {
            var config = CriarConfig();
            var fase = AssetDatabase.LoadAssetAtPath<ConfigFase>("Assets/Settings/ConfigFaseTeste.asset");
            int falhas = 0;
            void Ok(string nome, bool certo)
            {
                Debug.Log($"[Visao] {(certo ? "ok   " : "FALHA")} {nome}");
                falhas += certo ? 0 : 1;
            }
            bool Perto(float a, float b) => Mathf.Abs(a - b) < 0.0001f;

            if (fase != null)
            {
                Ok("profundidades 1 a 4 no degrau 0", fase.CicloDaProfundidade(1) == 0 && fase.CicloDaProfundidade(4) == 0);
                Ok("profundidades 5 a 8 no degrau 1", fase.CicloDaProfundidade(5) == 1 && fase.CicloDaProfundidade(8) == 1);
                Ok("profundidade 9 no degrau 2", fase.CicloDaProfundidade(9) == 2);
            }
            else
            {
                Ok("achar Assets/Settings/ConfigFaseTeste.asset", false);
            }
            Ok("degrau 0 sem escuridão nem turvo", config.Escuridao(0) == 0f && config.Turvo(0) == 0f);
            Ok("degrau 1 com 12% de escuridão", Perto(config.Escuridao(1), 0.12f));
            Ok("degrau 2 pior que o 1", config.Escuridao(2) > config.Escuridao(1) && config.Turvo(2) > config.Turvo(1));
            Ok("degrau 7 no teto de 80%", Perto(config.Escuridao(7), 0.8f));
            Ok("degrau 12 no teto de 80%", Perto(config.Escuridao(12), 0.8f));
            Ok("turvo nunca passa de 15%", config.Turvo(100) <= 0.15f + 0.0001f);
            Ok("degrau 3 com até 36% de escuridão e 7,5% de turvo",
                config.Escuridao(3) <= 0.36f + 0.0001f && config.Turvo(3) <= 0.075f + 0.0001f);
            Ok("lanterna 1, 2 e 3 tiram 25%, 50% e 75%",
                Perto(config.Escuridao(10, 0.25f), 0.6f) && Perto(config.Escuridao(10, 0.5f), 0.4f) &&
                Perto(config.Escuridao(10, 0.75f), 0.2f));
            Ok("véu de 60% de escuridão com 86,7% de opacidade em linear",
                Mathf.Abs(ConfigVisao.OpacidadeEmLinear(0.6f) - 0.8668f) < 0.001f);
            Ok("máscara 3 tira 75% do turvo", Perto(config.Turvo(10, 0.75f), 0.0375f));
            Debug.Log(falhas == 0 ? "[Visao] Escuridão conferida." : $"[Visao] {falhas} falha(s).");
        }
    }
}
