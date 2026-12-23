using DeepDiver.Combate;
using DeepDiver.Loja;
using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Põe em cada ConfigArma da loja o desenho dela na mão (DIVE-114) e deixa o prefab do mergulhador com a arma
    /// inicial, que a partida troca pela arma em uso. Não mexe nos números das armas.
    /// -executeMethod DeepDiver.EditorTools.LigarArmas.Ligar
    /// </summary>
    public static class LigarArmas
    {
        private const string CaminhoDaLoja = "Assets/Settings/ConfigLoja.asset";
        private const string CaminhoDoMergulhador = "Assets/Prefabs/Mergulhador.prefab";

        // A chave da arma na loja é também o nome do desenho. A coluna é o inicio_da_carga do pixel-art/armas/armas.json.
        private static readonly (string chave, int inicioDaCarga)[] Desenhos =
        {
            ("arpao-de-madeira", 16), ("arpao-de-ferro", 16), ("tridente-de-netuno", 18),
        };

        [MenuItem("DeepDiver/Loja/Ligar armas na mão")]
        public static void Ligar()
        {
            var loja = AssetDatabase.LoadAssetAtPath<ConfigLoja>(CaminhoDaLoja);
            foreach (ConfigLoja.ArmaDaLoja arma in loja.Armas)
            {
                int i = System.Array.FindIndex(Desenhos, d => d.chave == arma.Chave);
                Sprite desenho = i < 0 ? null : ImportarArte.Imagem($"Personagens/{arma.Chave}");
                if (desenho == null)
                {
                    Debug.LogError($"[DeepDiver] {arma.Nome}: sem desenho na mão. Rode Configurar importação e " +
                                   "confira a lista do LigarArmas.");
                    continue;
                }
                var config = new SerializedObject(arma.Config);
                config.FindProperty("desenho").objectReferenceValue = desenho;
                config.FindProperty("inicioDaCarga").intValue = Desenhos[i].inicioDaCarga;
                config.ApplyModifiedPropertiesWithoutUndo();
            }

            GameObject mergulhador = PrefabUtility.LoadPrefabContents(CaminhoDoMergulhador);
            var naMao = new SerializedObject(mergulhador.GetComponentInChildren<Arma>(true));
            var inicial = (ConfigArma)naMao.FindProperty("config").objectReferenceValue;
            var desenhoNaMao = (SpriteRenderer)naMao.FindProperty("desenhoDaArma").objectReferenceValue;
            desenhoNaMao.sprite = inicial.Desenho;
            PrefabUtility.SaveAsPrefabAsset(mergulhador, CaminhoDoMergulhador);
            PrefabUtility.UnloadPrefabContents(mergulhador);
            AssetDatabase.SaveAssets();
            Debug.Log("[DeepDiver] Armas ligadas na mão do mergulhador.");
        }
    }
}
