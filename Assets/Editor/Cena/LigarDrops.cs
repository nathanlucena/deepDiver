using DeepDiver.Cenario;
using DeepDiver.Coletaveis;
using DeepDiver.Combate;
using DeepDiver.Jogador;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta o prefab do coração (DIVE-73), cria a ConfigDrops se ela não existir e põe na Fase_Teste quem solta
    /// o coração e a pérola dupla, no objeto do Combo. Rode depois do Configurar importação. Pode rodar de novo:
    /// só acerta o prefab e as referências, e os valores da config ficam como estão.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.LigarDrops.LigarNaFaseTeste
    /// </summary>
    public static class LigarDrops
    {
        private const string CaminhoConfig = "Assets/Settings/ConfigDrops.asset";
        private const string CaminhoCoracao = "Assets/Prefabs/Coracao.prefab";
        private const string CaminhoPerola = "Assets/Prefabs/Perola.prefab";
        private const float Raio = 0.25f;

        [MenuItem("DeepDiver/Cena/Ligar coração e pérola dupla")]
        public static void LigarNaFaseTeste()
        {
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out GameObject raiz, out _))
            {
                return;
            }
            var combo = Object.FindAnyObjectByType<Combo>();
            var mergulhador = Object.FindAnyObjectByType<Mergulhador>();
            var perola = AssetDatabase.LoadAssetAtPath<Perola>(CaminhoPerola);
            if (combo == null || mergulhador == null || perola == null)
            {
                Debug.LogError($"[DeepDiver] Faltou na cena o Combo ou o Mergulhador, ou o {CaminhoPerola}. Nada foi " +
                               "alterado.");
                return;
            }
            if (AssetDatabase.LoadAssetAtPath<ConfigDrops>(CaminhoConfig) == null)
            {
                AssetDatabase.CreateAsset(ScriptableObject.CreateInstance<ConfigDrops>(), CaminhoConfig);
                AssetDatabase.SaveAssets();
                AssetDatabase.ImportAsset(CaminhoConfig, ImportAssetOptions.ForceSynchronousImport);
            }
            // Recarrega do disco: a instância em memória pode ser trocada na importação.
            var config = AssetDatabase.LoadAssetAtPath<ConfigDrops>(CaminhoConfig);

            var coracao = PrefabDeColetavel.Montar<Coracao>(CaminhoCoracao, ImportarArte.Imagem("Coletaveis/coracao-drop"),
                Raio, (campos, desenho) =>
                {
                    campos.FindProperty("config").objectReferenceValue = config;
                    campos.FindProperty("configDaPerola").objectReferenceValue =
                        new SerializedObject(perola).FindProperty("config").objectReferenceValue;
                    campos.FindProperty("visual").objectReferenceValue = desenho.transform;
                });

            var ajustes = new SerializedObject(PecasDaInterface.Obter<DropsDaFase>(combo.gameObject));
            ajustes.FindProperty("config").objectReferenceValue = config;
            ajustes.FindProperty("configDoCombo").objectReferenceValue =
                new SerializedObject(combo).FindProperty("config").objectReferenceValue;
            ajustes.FindProperty("fase").objectReferenceValue = raiz.GetComponent<Fase>();
            ajustes.FindProperty("vidaDoMergulhador").objectReferenceValue = mergulhador.GetComponent<Vida>();
            ajustes.FindProperty("perola").objectReferenceValue = perola;
            ajustes.FindProperty("coracao").objectReferenceValue = coracao;
            ajustes.ApplyModifiedPropertiesWithoutUndo();

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Coração e pérola dupla ligados na Fase_Teste.");
        }
    }
}
