using DeepDiver.Combate;
using DeepDiver.Peixes;
using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Cria o tubarão que atravessa (DIVE-105) a partir do peixe passivo: o prefab, as configs, a vida e a linha dele
    /// na ConfigFaseTeste, com no máximo um por vez. Ele não morre, então usa o efeito de derrota do passivo só para
    /// o campo não ficar vazio. Sai o DanoAoEncostar da raiz: o Tubarao fere uma vez por passagem. O rosto de aviso é
    /// um filho da raiz, fora do Visual. O que já existe não muda: depois de criado, ajuste no Inspector.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarTubarao.Montar
    /// </summary>
    public static class MontarTubarao
    {
        private const string Folha = "Personagens/tubarao";
        private const string FolhaDoRosto = "Personagens/rosto-do-tubarao";
        private const string Prefab = "Assets/Prefabs/Tubarao.prefab";
        private const string Config = "Assets/Settings/ConfigPeixeTubarao.asset";
        private const string ConfigDoTubarao = "Assets/Settings/ConfigTubarao.asset";
        private const string ConfigVida = "Assets/Settings/VidaTubarao.asset";
        private const string Controller = "Assets/Animacoes/Tubarao/Tubarao.controller";
        private const string ControllerDoRosto = "Assets/Animacoes/RostoDoTubarao/RostoDoTubarao.controller";
        private const string ConfigFase = "Assets/Settings/ConfigFaseTeste.asset";
        private const float PixelsPorUnidade = 16f;

        // Do tubarao.py: do rabo ao focinho são uns 80 px, e o corpo tem 16 de altura, no centro do quadro de 96x40.
        // O colisor fica centrado para valer virado para os dois lados.
        private static readonly Vector2 Corpo = new Vector2(80f, 16f) / PixelsPorUnidade;

        // Na frente do mergulhador (9 a 12) e dos peixes; o rosto na frente de tudo da fase.
        private const int OrdemDoDesenho = 13;
        private const int OrdemDoRosto = 15;

        private const int AndarMinimo = 11;
        private const int Peso = 3;
        private const int LimiteDeVivos = 1;

        [MenuItem("DeepDiver/Inimigos/Montar tubarão")]
        public static void Montar()
        {
            Copiar("Assets/Settings/ConfigPeixePassivo.asset", Config, config =>
            {
                config.FindProperty("ondulacao").floatValue = 0f;
                // 14 px do centro até a ponta da nadadeira das costas.
                config.FindProperty("meiaAlturaDoDesenho").floatValue = 0.875f;
            });
            Copiar("Assets/Settings/VidaPeixePassivo.asset", ConfigVida, _ => { });
            if (AssetDatabase.LoadAssetAtPath<ConfigTubarao>(ConfigDoTubarao) == null)
            {
                AssetDatabase.CreateAsset(ScriptableObject.CreateInstance<ConfigTubarao>(), ConfigDoTubarao);
            }

            var controller = AssetDatabase.LoadAssetAtPath<RuntimeAnimatorController>(Controller);
            var controllerDoRosto = AssetDatabase.LoadAssetAtPath<RuntimeAnimatorController>(ControllerDoRosto);
            Sprite nadando = ImportarArte.Quadro(Folha, 0);
            Sprite cara = ImportarArte.Quadro(FolhaDoRosto, 0);
            if (controller == null || controllerDoRosto == null || nadando == null || cara == null)
            {
                Debug.LogError("[DeepDiver] Falta a folha ou o controller do tubarão: rode Importar arte e Montar animações.");
                return;
            }

            if (AssetDatabase.LoadAssetAtPath<GameObject>(Prefab) == null)
            {
                CriarPrefab(controller, controllerDoRosto);
            }

            // O desenho entra numa segunda passada, com o prefab já gravado: trocado na criação, o sprite
            // voltava para o do peixe passivo.
            PorDesenho(Prefab, "Visual", nadando);
            PorDesenho(Prefab, "Rosto", cara);

            AdicionarNaFase();
            AssetDatabase.SaveAssets();
            Debug.Log("[DeepDiver] Tubarão montado.");
        }

        private static void CriarPrefab(RuntimeAnimatorController controller, RuntimeAnimatorController controllerDoRosto)
        {
            GameObject raiz = PrefabUtility.LoadPrefabContents("Assets/Prefabs/PeixePassivo.prefab");
            raiz.name = "Tubarao";
            raiz.GetComponent<BoxCollider2D>().size = Corpo;
            raiz.GetComponent<BoxCollider2D>().offset = Vector2.zero;

            // O peixe vira tubarão: os campos da base passam para o componente novo.
            var peixe = new SerializedObject(raiz.GetComponent<Peixe>());
            int alvos = new SerializedObject(raiz.GetComponent<DanoAoEncostar>()).FindProperty("alvos").intValue;
            Object.DestroyImmediate(raiz.GetComponent<DanoAoEncostar>());
            var tubarao = new SerializedObject(raiz.AddComponent<Tubarao>());
            foreach (string campo in new[] { "visual", "camadaParede", "perola", "efeitoDeDerrota" })
            {
                tubarao.CopyFromSerializedProperty(peixe.FindProperty(campo));
            }
            Object.DestroyImmediate(raiz.GetComponent<Peixe>(), true);
            tubarao.FindProperty("config").objectReferenceValue = AssetDatabase.LoadAssetAtPath<ConfigPeixe>(Config);
            tubarao.FindProperty("configDoTubarao").objectReferenceValue =
                AssetDatabase.LoadAssetAtPath<ConfigTubarao>(ConfigDoTubarao);
            tubarao.FindProperty("alvos").intValue = alvos;
            tubarao.FindProperty("presas").intValue = 1 << raiz.layer;

            Transform visual = raiz.transform.Find("Visual");
            visual.GetComponent<Animator>().runtimeAnimatorController = controller;
            var desenho = visual.GetComponent<SpriteRenderer>();
            desenho.sortingOrder = OrdemDoDesenho;

            var rosto = new GameObject("Rosto") { layer = raiz.layer };
            rosto.transform.SetParent(raiz.transform, false);
            var cara = rosto.AddComponent<SpriteRenderer>();
            cara.sortingLayerID = desenho.sortingLayerID;
            cara.sortingOrder = OrdemDoRosto;
            rosto.AddComponent<Animator>().runtimeAnimatorController = controllerDoRosto;
            rosto.SetActive(false);
            tubarao.FindProperty("rosto").objectReferenceValue = cara;
            tubarao.ApplyModifiedPropertiesWithoutUndo();

            var vida = new SerializedObject(raiz.GetComponent<Vida>());
            vida.FindProperty("config").objectReferenceValue = AssetDatabase.LoadAssetAtPath<ConfigVida>(ConfigVida);
            vida.ApplyModifiedPropertiesWithoutUndo();

            PrefabUtility.SaveAsPrefabAsset(raiz, Prefab);
            PrefabUtility.UnloadPrefabContents(raiz);
        }

        private static void PorDesenho(string caminho, string filho, Sprite sprite)
        {
            GameObject raiz = PrefabUtility.LoadPrefabContents(caminho);
            Transform alvo = filho.Length > 0 ? raiz.transform.Find(filho) : raiz.transform;
            alvo.GetComponent<SpriteRenderer>().sprite = sprite;
            PrefabUtility.SaveAsPrefabAsset(raiz, caminho);
            PrefabUtility.UnloadPrefabContents(raiz);
        }

        // Entra uma vez: com o tubarão já na lista, os valores ficam como estão.
        private static void AdicionarNaFase()
        {
            var tubarao = AssetDatabase.LoadAssetAtPath<GameObject>(Prefab).GetComponent<Peixe>();
            var fase = new SerializedObject(AssetDatabase.LoadAssetAtPath<ScriptableObject>(ConfigFase));
            SerializedProperty grupos = fase.FindProperty("peixes");
            for (int i = 0; i < grupos.arraySize; i++)
            {
                if (grupos.GetArrayElementAtIndex(i).FindPropertyRelative("tipo").objectReferenceValue == tubarao)
                {
                    return;
                }
            }
            grupos.arraySize++;
            SerializedProperty grupo = grupos.GetArrayElementAtIndex(grupos.arraySize - 1);
            grupo.FindPropertyRelative("tipo").objectReferenceValue = tubarao;
            grupo.FindPropertyRelative("peso").intValue = Peso;
            SerializedProperty andares = grupo.FindPropertyRelative("andares");
            andares.arraySize = 4;
            for (int i = 0; i < 4; i++)
            {
                andares.GetArrayElementAtIndex(i).intValue = i + 1;
            }
            grupo.FindPropertyRelative("andarMinimo").intValue = AndarMinimo;
            grupo.FindPropertyRelative("limiteDeVivos").intValue = LimiteDeVivos;
            fase.ApplyModifiedPropertiesWithoutUndo();
        }

        private static void Copiar(string origem, string destino, System.Action<SerializedObject> ajustar)
        {
            if (AssetDatabase.LoadAssetAtPath<ScriptableObject>(destino) != null)
            {
                return;
            }
            AssetDatabase.CopyAsset(origem, destino);
            var copia = new SerializedObject(AssetDatabase.LoadAssetAtPath<ScriptableObject>(destino));
            ajustar(copia);
            copia.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
