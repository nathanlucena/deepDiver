using DeepDiver.Combate;
using DeepDiver.Peixes;
using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Cria o baiacu (DIVE-101) a partir do peixe passivo: o prefab, o efeito de derrota, as configs, a vida e a
    /// linha dele na ConfigFaseTeste, só nas posições 2 e 3 da tela e a partir do andar 7. O colisor da raiz é o
    /// do corpo pequeno, que dá dano e leva golpe; a área do grande é do próprio Baiacu. O que já existe não muda:
    /// depois de criado, ajuste no Inspector.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarBaiacu.Montar
    /// </summary>
    public static class MontarBaiacu
    {
        private const string Folha = "Personagens/baiacu";
        private const string Prefab = "Assets/Prefabs/Baiacu.prefab";
        private const string PrefabDerrotado = "Assets/Prefabs/BaiacuDerrotado.prefab";
        private const string Config = "Assets/Settings/ConfigPeixeBaiacu.asset";
        private const string ConfigDoBaiacu = "Assets/Settings/ConfigBaiacu.asset";
        private const string ConfigVida = "Assets/Settings/VidaBaiacu.asset";
        private const string Controller = "Assets/Animacoes/Baiacu/Baiacu.controller";
        private const string ConfigFase = "Assets/Settings/ConfigFaseTeste.asset";
        private const float PixelsPorUnidade = 16f;

        // Do baiacu.py: o corpo pequeno tem 14x11 px, no centro do quadro de 80x80.
        private static readonly Vector2 Corpo = new Vector2(14f, 11f) / PixelsPorUnidade;

        private const int QuadroDaDerrota = 17;
        private const int AndarMinimo = 7;
        private const int Peso = 4;
        private const int LimiteDeVivos = 0;
        private static readonly int[] Andares = { 2, 3 };

        [MenuItem("DeepDiver/Inimigos/Montar baiacu")]
        public static void Montar()
        {
            Copiar("Assets/Settings/ConfigPeixePassivo.asset", Config, config =>
            {
                config.FindProperty("velocidade").floatValue = 1f;
                // 7 px do centro até a ponta dos espinhos deitados ou do desenho tonto da derrota.
                config.FindProperty("meiaAlturaDoDesenho").floatValue = 0.5f;
                config.FindProperty("folgaDaParede").floatValue = 0.35f;
            });
            Copiar("Assets/Settings/VidaPeixePassivo.asset", ConfigVida, _ => { });
            if (AssetDatabase.LoadAssetAtPath<ConfigBaiacu>(ConfigDoBaiacu) == null)
            {
                AssetDatabase.CreateAsset(ScriptableObject.CreateInstance<ConfigBaiacu>(), ConfigDoBaiacu);
            }

            var controller = AssetDatabase.LoadAssetAtPath<RuntimeAnimatorController>(Controller);
            Sprite parado = ImportarArte.Quadro(Folha, 0);
            Sprite derrota = ImportarArte.Quadro(Folha, QuadroDaDerrota);
            if (controller == null || parado == null || derrota == null)
            {
                Debug.LogError("[DeepDiver] Falta a folha ou o controller do baiacu: rode Importar arte e Montar animações.");
                return;
            }

            if (AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDerrotado) == null)
            {
                GameObject raiz = PrefabUtility.LoadPrefabContents("Assets/Prefabs/PeixePassivoDerrotado.prefab");
                raiz.name = "BaiacuDerrotado";
                raiz.GetComponent<Animator>().runtimeAnimatorController = controller;
                PrefabUtility.SaveAsPrefabAsset(raiz, PrefabDerrotado);
                PrefabUtility.UnloadPrefabContents(raiz);
            }

            if (AssetDatabase.LoadAssetAtPath<GameObject>(Prefab) == null)
            {
                CriarPrefab(controller);
            }

            // O desenho entra numa segunda passada, com o prefab já gravado: trocado na criação, o sprite
            // voltava para o do peixe passivo.
            PorDesenho(PrefabDerrotado, "", derrota);
            PorDesenho(Prefab, "Visual", parado);

            AdicionarNaFase();
            AssetDatabase.SaveAssets();
            Debug.Log("[DeepDiver] Baiacu montado.");
        }

        private static void CriarPrefab(RuntimeAnimatorController controller)
        {
            GameObject raiz = PrefabUtility.LoadPrefabContents("Assets/Prefabs/PeixePassivo.prefab");
            raiz.name = "Baiacu";
            raiz.GetComponent<BoxCollider2D>().size = Corpo;

            // O peixe vira baiacu: os campos da base passam para o componente novo.
            var peixe = new SerializedObject(raiz.GetComponent<Peixe>());
            var baiacu = new SerializedObject(raiz.AddComponent<Baiacu>());
            foreach (string campo in new[] { "visual", "camadaParede", "perola" })
            {
                baiacu.CopyFromSerializedProperty(peixe.FindProperty(campo));
            }
            Object.DestroyImmediate(raiz.GetComponent<Peixe>(), true);
            baiacu.FindProperty("config").objectReferenceValue = AssetDatabase.LoadAssetAtPath<ConfigPeixe>(Config);
            baiacu.FindProperty("configDoBaiacu").objectReferenceValue =
                AssetDatabase.LoadAssetAtPath<ConfigBaiacu>(ConfigDoBaiacu);
            baiacu.FindProperty("efeitoDeDerrota").objectReferenceValue =
                AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDerrotado).GetComponent<EfeitoDeDerrota>();
            baiacu.FindProperty("alvos").intValue =
                new SerializedObject(raiz.GetComponent<DanoAoEncostar>()).FindProperty("alvos").intValue;

            Transform visual = raiz.transform.Find("Visual");
            var animator = visual.GetComponent<Animator>();
            animator.runtimeAnimatorController = controller;
            baiacu.FindProperty("animador").objectReferenceValue = animator;
            baiacu.ApplyModifiedPropertiesWithoutUndo();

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

        // Entra uma vez: com o baiacu já na lista, os valores ficam como estão.
        private static void AdicionarNaFase()
        {
            var baiacu = AssetDatabase.LoadAssetAtPath<GameObject>(Prefab).GetComponent<Peixe>();
            var fase = new SerializedObject(AssetDatabase.LoadAssetAtPath<ScriptableObject>(ConfigFase));
            SerializedProperty grupos = fase.FindProperty("peixes");
            for (int i = 0; i < grupos.arraySize; i++)
            {
                if (grupos.GetArrayElementAtIndex(i).FindPropertyRelative("tipo").objectReferenceValue == baiacu)
                {
                    return;
                }
            }
            grupos.arraySize++;
            SerializedProperty grupo = grupos.GetArrayElementAtIndex(grupos.arraySize - 1);
            grupo.FindPropertyRelative("tipo").objectReferenceValue = baiacu;
            grupo.FindPropertyRelative("peso").intValue = Peso;
            SerializedProperty andares = grupo.FindPropertyRelative("andares");
            andares.arraySize = Andares.Length;
            for (int i = 0; i < Andares.Length; i++)
            {
                andares.GetArrayElementAtIndex(i).intValue = Andares[i];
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
