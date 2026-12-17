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
    /// limite da água, paredes, o chão dos 4 andares e o fundo. Não sobrescreve a cena se ela existir.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.CriarFaseTeste.Criar
    /// </summary>
    public static class CriarFaseTeste
    {
        public const string CaminhoCena = "Assets/Scenes/Fase_Teste.unity";
        public const string CaminhoConfiguracao = "Assets/Settings/ConfiguracaoFaseTeste.asset";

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
            ConfiguracaoFase configuracao = ObterConfiguracao(CaminhoConfiguracao);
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

        /// <summary>Carrega a configuração, ou cria uma com os valores padrão.</summary>
        public static ConfiguracaoFase ObterConfiguracao(string caminho)
        {
            var configuracao = AssetDatabase.LoadAssetAtPath<ConfiguracaoFase>(caminho);
            if (configuracao == null)
            {
                AssetDatabase.CreateAsset(ScriptableObject.CreateInstance<ConfiguracaoFase>(), caminho);
                AssetDatabase.SaveAssets();
                AssetDatabase.ImportAsset(caminho, ImportAssetOptions.ForceSynchronousImport);
                // Recarrega do disco: a instância em memória pode ser trocada na importação,
                // e a referência na cena ficaria vazia.
                configuracao = AssetDatabase.LoadAssetAtPath<ConfiguracaoFase>(caminho);
            }
            if (configuracao == null)
            {
                Debug.LogError($"[DeepDiver] Não consegui carregar {caminho}.");
            }
            return configuracao;
        }

        public static void CriarCamera(ConfiguracaoFase configuracao)
        {
            var objeto = new GameObject("Main Camera");
            objeto.tag = "MainCamera";
            objeto.transform.position = new Vector3(0f, 0f, -10f);

            var camera = objeto.AddComponent<Camera>();
            camera.orthographic = true;
            camera.clearFlags = CameraClearFlags.SolidColor;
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

        public static void CriarLuzGlobal()
        {
            var objeto = new GameObject("Global Light 2D");
            var luz = objeto.AddComponent<Light2D>();
            luz.lightType = Light2D.LightType.Global;
            luz.intensity = 1f;
        }

        private static void CriarFase(ConfiguracaoFase configuracao)
        {
            Vector2 centro = configuracao.Centro;
            var raiz = new GameObject("Fase");
            raiz.transform.position = new Vector3(centro.x, centro.y, 0f);

            MontarAndares.Montar(raiz, configuracao);
            MontarFundo.Montar(raiz, configuracao);
        }
    }
}
