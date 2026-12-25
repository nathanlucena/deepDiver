using DeepDiver.Peixes;
using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Liga no PeixeAgressivo o Animator do filho Visual, que ele usa para abrir a boca ao perseguir. O estado
    /// Perseguindo do Controller vem do Montar animações. Rodar de novo não muda nada.
    /// -executeMethod DeepDiver.EditorTools.LigarPeixeAgressivo.Ligar
    /// </summary>
    public static class LigarPeixeAgressivo
    {
        private const string Prefab = "Assets/Prefabs/PeixeAgressivo.prefab";

        [MenuItem("DeepDiver/Inimigos/Ligar animação do peixe agressivo")]
        public static void Ligar()
        {
            GameObject raiz = PrefabUtility.LoadPrefabContents(Prefab);
            var peixe = new SerializedObject(raiz.GetComponent<PeixeAgressivo>());
            SerializedProperty animador = peixe.FindProperty("animador");
            Animator doVisual = raiz.transform.Find("Visual").GetComponent<Animator>();
            if (animador.objectReferenceValue != doVisual)
            {
                animador.objectReferenceValue = doVisual;
                peixe.ApplyModifiedPropertiesWithoutUndo();
                PrefabUtility.SaveAsPrefabAsset(raiz, Prefab);
            }
            PrefabUtility.UnloadPrefabContents(raiz);
            Debug.Log("[DeepDiver] Animação do peixe agressivo ligada.");
        }
    }
}
