using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta ou ajusta o prefab de algo que o mergulhador pega ao encostar, no molde da pérola: corpo cinemático,
    /// colisor redondo em Trigger, camada Coletavel e o desenho num filho.
    /// </summary>
    public static class PrefabDeColetavel
    {
        private const int Ordem = 7;

        /// <param name="ajustar">Recebe o componente e o desenho, para ligar os campos.</param>
        public static T Montar<T>(string caminho, Sprite sprite, float raio,
            System.Action<SerializedObject, SpriteRenderer> ajustar) where T : MonoBehaviour
        {
            // Ajusta o prefab que já existe, para não quebrar quem aponta para os objetos dele.
            bool existe = AssetDatabase.LoadAssetAtPath<GameObject>(caminho) != null;
            GameObject raiz = existe
                ? PrefabUtility.LoadPrefabContents(caminho)
                : new GameObject(System.IO.Path.GetFileNameWithoutExtension(caminho));
            int camada = LayerMask.NameToLayer("Coletavel");
            raiz.layer = camada;
            var corpo = PecasDaInterface.Obter<Rigidbody2D>(raiz);
            corpo.bodyType = RigidbodyType2D.Kinematic;
            corpo.gravityScale = 0f;
            corpo.interpolation = RigidbodyInterpolation2D.Interpolate;
            var colisor = PecasDaInterface.Obter<CircleCollider2D>(raiz);
            colisor.isTrigger = true;
            colisor.radius = raio;

            Transform visual = raiz.transform.Find("Visual");
            SpriteRenderer desenho = visual != null
                ? visual.GetComponent<SpriteRenderer>()
                : MontarFundo.Criar(raiz.transform, "Visual", sprite, Vector2.zero, Ordem);
            desenho.gameObject.layer = camada;
            desenho.sprite = sprite;
            desenho.sortingOrder = Ordem;

            var ajustes = new SerializedObject(PecasDaInterface.Obter<T>(raiz));
            ajustar(ajustes, desenho);
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            PrefabUtility.SaveAsPrefabAsset(raiz, caminho);
            if (existe)
            {
                PrefabUtility.UnloadPrefabContents(raiz);
            }
            else
            {
                Object.DestroyImmediate(raiz);
            }
            return AssetDatabase.LoadAssetAtPath<GameObject>(caminho).GetComponent<T>();
        }
    }
}
