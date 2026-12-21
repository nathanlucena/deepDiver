using DeepDiver.Cenario;
using DeepDiver.Combate;
using DeepDiver.Jogador;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Põe na Fase_Teste o oxigênio do mergulhador (DIVE-70), no objeto do GerenciadorDaFase, e cria a
    /// ConfigRespiracao se ela não existir. Rode depois do Ligar profundidade e descida. Pode rodar de novo:
    /// só acerta as referências, e os valores da config ficam como estão.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.LigarRespiracao.LigarNaFaseTeste
    /// </summary>
    public static class LigarRespiracao
    {
        private const string CaminhoConfig = "Assets/Settings/ConfigRespiracao.asset";

        [MenuItem("DeepDiver/Cena/Ligar respiração")]
        public static void LigarNaFaseTeste()
        {
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out _, out _))
            {
                return;
            }
            var gerenciador = Object.FindAnyObjectByType<GerenciadorDaFase>();
            var profundidade = Object.FindAnyObjectByType<ProfundidadeDaPartida>();
            var mergulhador = Object.FindAnyObjectByType<Mergulhador>();
            if (gerenciador == null || profundidade == null || mergulhador == null)
            {
                Debug.LogError("[DeepDiver] Faltou na cena o GerenciadorDaFase, o Mergulhador ou o " +
                               "ProfundidadeDaPartida (este vem do menu DeepDiver > Cena > Ligar profundidade e " +
                               "descida). Nada foi alterado.");
                return;
            }
            ConfigRespiracao config = ObterConfig();
            if (config == null)
            {
                Debug.LogError($"[DeepDiver] Não consegui carregar {CaminhoConfig}. Nada foi alterado.");
                return;
            }

            if (!gerenciador.TryGetComponent(out Respiracao respiracao))
            {
                respiracao = gerenciador.gameObject.AddComponent<Respiracao>();
            }
            var ajustes = new SerializedObject(respiracao);
            ajustes.FindProperty("config").objectReferenceValue = config;
            ajustes.FindProperty("profundidade").objectReferenceValue = profundidade;
            ajustes.FindProperty("vidaDoMergulhador").objectReferenceValue = mergulhador.GetComponent<Vida>();
            ajustes.ApplyModifiedPropertiesWithoutUndo();

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Respiração ligada na Fase_Teste.");
        }

        private static ConfigRespiracao ObterConfig()
        {
            var config = AssetDatabase.LoadAssetAtPath<ConfigRespiracao>(CaminhoConfig);
            if (config == null)
            {
                AssetDatabase.CreateAsset(ScriptableObject.CreateInstance<ConfigRespiracao>(), CaminhoConfig);
                AssetDatabase.SaveAssets();
                AssetDatabase.ImportAsset(CaminhoConfig, ImportAssetOptions.ForceSynchronousImport);
                // Recarrega do disco: a instância em memória pode ser trocada na importação.
                config = AssetDatabase.LoadAssetAtPath<ConfigRespiracao>(CaminhoConfig);
            }
            return config;
        }
    }
}
