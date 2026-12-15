using DeepDiver.Tela;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Cria a cena Fase_Teste (DIVE-5): câmera vertical fixa, luz global 2D,
    /// paredes, chão e as linhas dos 4 andares. Não sobrescreve a cena se ela existir.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.CriarFaseTeste.Criar
    /// </summary>
    public static class CriarFaseTeste
    {
        public const string CaminhoCena = "Assets/Scenes/Fase_Teste.unity";
        public const string CaminhoConfiguracao = "Assets/Settings/ConfiguracaoFaseTeste.asset";
        private const string SpriteBase = "UI/Skin/UISprite.psd";
        private const float Espessura = 0.5f;
        private const int Andares = 4;

        [MenuItem("DeepDiver/Cena/Criar Fase_Teste")]
        public static void Criar()
        {
            if (AssetDatabase.LoadAssetAtPath<SceneAsset>(CaminhoCena) != null)
            {
                Debug.LogWarning($"[DeepDiver] {CaminhoCena} já existe. Nada foi alterado.");
                return;
            }

            // A cena nova vem antes de carregar a configuração: o NewScene descarrega
            // assets sem uso da memória, e a referência ficaria vazia.
            Scene cena = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            ConfiguracaoFase configuracao = ObterConfiguracao();
            if (configuracao == null)
            {
                return;
            }

            CriarCamera(configuracao);
            CriarLuzGlobal();
            CriarFase(configuracao);

            EditorSceneManager.SaveScene(cena, CaminhoCena);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(CaminhoCena, true) };
            AssetDatabase.SaveAssets();
            Debug.Log($"[DeepDiver] Cena criada em {CaminhoCena} e definida como a cena do build.");
        }

        private static ConfiguracaoFase ObterConfiguracao()
        {
            var configuracao = AssetDatabase.LoadAssetAtPath<ConfiguracaoFase>(CaminhoConfiguracao);
            if (configuracao == null)
            {
                AssetDatabase.CreateAsset(ScriptableObject.CreateInstance<ConfiguracaoFase>(), CaminhoConfiguracao);
                AssetDatabase.SaveAssets();
                AssetDatabase.ImportAsset(CaminhoConfiguracao, ImportAssetOptions.ForceSynchronousImport);
                // Recarrega do disco: a instância em memória pode ser trocada na importação,
                // e a referência na cena ficaria vazia.
                configuracao = AssetDatabase.LoadAssetAtPath<ConfiguracaoFase>(CaminhoConfiguracao);
            }
            if (configuracao == null)
            {
                Debug.LogError($"[DeepDiver] Não consegui carregar {CaminhoConfiguracao}.");
            }
            return configuracao;
        }

        private static void CriarCamera(ConfiguracaoFase configuracao)
        {
            var objeto = new GameObject("Main Camera");
            objeto.tag = "MainCamera";
            objeto.transform.position = new Vector3(0f, 0f, -10f);

            var camera = objeto.AddComponent<Camera>();
            camera.orthographic = true;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.04f, 0.16f, 0.30f);
            camera.nearClipPlane = 0.3f;
            camera.farClipPlane = 100f;
            objeto.AddComponent<AudioListener>();

            var cameraFixa = objeto.AddComponent<CameraVerticalFixa>();
            var serializado = new SerializedObject(cameraFixa);
            serializado.FindProperty("configuracao").objectReferenceValue = configuracao;
            serializado.ApplyModifiedPropertiesWithoutUndo();
            if (serializado.FindProperty("configuracao").objectReferenceValue == null)
            {
                Debug.LogError("[DeepDiver] A câmera ficou sem a ConfiguracaoFase.");
            }
            cameraFixa.Ajustar();
        }

        private static void CriarLuzGlobal()
        {
            var objeto = new GameObject("Global Light 2D");
            var luz = objeto.AddComponent<Light2D>();
            luz.lightType = Light2D.LightType.Global;
            luz.intensity = 1f;
        }

        private static void CriarFase(ConfiguracaoFase configuracao)
        {
            Sprite sprite = AssetDatabase.GetBuiltinExtraResource<Sprite>(SpriteBase);
            float largura = configuracao.LarguraEmUnidades;
            float altura = configuracao.AlturaEmUnidades;
            Vector2 centro = configuracao.Centro;
            var raiz = new GameObject("Fase").transform;
            raiz.position = new Vector3(centro.x, centro.y, 0f);

            int parede = LayerMask.NameToLayer("Parede");
            int chao = LayerMask.NameToLayer("Chao");
            var corParede = new Color(0.35f, 0.40f, 0.45f);

            CriarBloco(raiz, "Parede_Esquerda", sprite, corParede, parede, true,
                new Vector2(-largura * 0.5f + Espessura * 0.5f, 0f), new Vector2(Espessura, altura));
            CriarBloco(raiz, "Parede_Direita", sprite, corParede, parede, true,
                new Vector2(largura * 0.5f - Espessura * 0.5f, 0f), new Vector2(Espessura, altura));
            CriarBloco(raiz, "Chao", sprite, new Color(0.76f, 0.66f, 0.45f), chao, true,
                new Vector2(0f, -altura * 0.5f + Espessura * 0.5f), new Vector2(largura, Espessura));
            CriarBloco(raiz, "Superficie", sprite, new Color(0.55f, 0.85f, 1f, 0.6f), 0, false,
                new Vector2(0f, altura * 0.5f - 0.05f), new Vector2(largura, 0.1f));

            // Linhas de referência entre os andares (sem colisor).
            float alturaAndar = altura / Andares;
            for (int i = 1; i < Andares; i++)
            {
                float y = altura * 0.5f - alturaAndar * i;
                CriarBloco(raiz, $"Limite_Andar_{i}_{i + 1}", sprite, new Color(1f, 1f, 1f, 0.15f), 0, false,
                    new Vector2(0f, y), new Vector2(largura - Espessura * 2f, 0.05f));
            }
        }

        private static void CriarBloco(Transform pai, string nome, Sprite sprite, Color cor, int camada,
            bool comColisor, Vector2 posicao, Vector2 tamanho)
        {
            var objeto = new GameObject(nome);
            objeto.layer = camada < 0 ? 0 : camada;
            objeto.transform.SetParent(pai, false);
            objeto.transform.localPosition = posicao;

            var renderer = objeto.AddComponent<SpriteRenderer>();
            renderer.sprite = sprite;
            renderer.drawMode = SpriteDrawMode.Sliced;
            renderer.size = tamanho;
            renderer.color = cor;

            if (comColisor)
            {
                var colisor = objeto.AddComponent<BoxCollider2D>();
                colisor.size = tamanho;
            }
        }
    }
}
