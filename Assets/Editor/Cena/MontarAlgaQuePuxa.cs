using DeepDiver.Combate;
using DeepDiver.Peixes;
using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Cria a alga que puxa (DIVE-99) a partir do peixe passivo: o prefab, o efeito de derrota, as configs, a vida e
    /// a linha dela na ConfigFaseTeste. A raiz fica no piso, com o colisor do corpo acima dela; a alga não dá dano
    /// ao encostar. O que já existe não muda: depois de criado, ajuste no Inspector.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarAlgaQuePuxa.Montar
    /// </summary>
    public static class MontarAlgaQuePuxa
    {
        private const string Folha = "Personagens/alga-que-puxa";
        private const string Prefab = "Assets/Prefabs/AlgaQuePuxa.prefab";
        private const string PrefabDerrotado = "Assets/Prefabs/AlgaQuePuxaDerrotada.prefab";
        private const string Config = "Assets/Settings/ConfigPeixeAlgaQuePuxa.asset";
        private const string ConfigDaAlga = "Assets/Settings/ConfigAlgaQuePuxa.asset";
        private const string ConfigVida = "Assets/Settings/VidaAlgaQuePuxa.asset";
        private const string Controller = "Assets/Animacoes/AlgaQuePuxa/AlgaQuePuxa.controller";
        private const string ConfigFase = "Assets/Settings/ConfigFaseTeste.asset";
        private const float PixelsPorUnidade = 16f;

        // O bulbo e o começo dos tentáculos: 14x12 px, do piso para cima.
        private static readonly Vector2 Corpo = new Vector2(14f, 12f) / PixelsPorUnidade;

        // Na frente do mergulhador (9 a 12): preso, ele fica dentro da gaiola dos tentáculos.
        private const int OrdemDoDesenho = 13;

        private const int QuadroDaDerrota = 9;
        private const int AndarMinimo = 5;
        private const int Peso = 4;
        private const int LimiteDeVivos = 0;

        [MenuItem("DeepDiver/Inimigos/Montar alga que puxa")]
        public static void Montar()
        {
            Copiar("Assets/Settings/ConfigPeixePassivo.asset", Config, config =>
            {
                config.FindProperty("velocidade").floatValue = 0f;
                config.FindProperty("ondulacao").floatValue = 0f;
                // 40 px do desenho, do piso para cima: o desenho da derrota não sobe.
                config.FindProperty("meiaAlturaDoDesenho").floatValue = 2.5f;
                // Longe da parede, para a área do puxão não encostar nela.
                config.FindProperty("folgaDaParede").floatValue = 0.5f;
            });
            Copiar("Assets/Settings/VidaPeixePassivo.asset", ConfigVida, _ => { });
            if (AssetDatabase.LoadAssetAtPath<ConfigAlgaQuePuxa>(ConfigDaAlga) == null)
            {
                AssetDatabase.CreateAsset(ScriptableObject.CreateInstance<ConfigAlgaQuePuxa>(), ConfigDaAlga);
            }

            var controller = AssetDatabase.LoadAssetAtPath<RuntimeAnimatorController>(Controller);
            Sprite parada = ImportarArte.Quadro(Folha, 0);
            Sprite derrota = ImportarArte.Quadro(Folha, QuadroDaDerrota);
            if (controller == null || parada == null || derrota == null)
            {
                Debug.LogError("[DeepDiver] Falta a folha ou o controller da alga: rode Importar arte e Montar animações.");
                return;
            }

            if (AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDerrotado) == null)
            {
                GameObject raiz = PrefabUtility.LoadPrefabContents("Assets/Prefabs/PeixePassivoDerrotado.prefab");
                raiz.name = "AlgaQuePuxaDerrotada";
                raiz.GetComponent<Animator>().runtimeAnimatorController = controller;
                var efeito = new SerializedObject(raiz.GetComponent<EfeitoDeDerrota>());
                efeito.FindProperty("subida").floatValue = 0f;
                efeito.ApplyModifiedPropertiesWithoutUndo();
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
            PorDesenho(Prefab, "Visual", parada);

            AdicionarNaFase();
            AssetDatabase.SaveAssets();
            Debug.Log("[DeepDiver] Alga que puxa montada.");
        }

        private static void CriarPrefab(RuntimeAnimatorController controller)
        {
            GameObject raiz = PrefabUtility.LoadPrefabContents("Assets/Prefabs/PeixePassivo.prefab");
            raiz.name = "AlgaQuePuxa";
            var colisor = raiz.GetComponent<BoxCollider2D>();
            colisor.size = Corpo;
            colisor.offset = new Vector2(0f, Corpo.y * 0.5f);

            // O peixe vira alga: os campos da base passam para o componente novo.
            var peixe = new SerializedObject(raiz.GetComponent<Peixe>());
            Object.DestroyImmediate(raiz.GetComponent<DanoAoEncostar>());
            var alga = new SerializedObject(raiz.AddComponent<AlgaQuePuxa>());
            foreach (string campo in new[] { "visual", "camadaParede", "perola" })
            {
                alga.CopyFromSerializedProperty(peixe.FindProperty(campo));
            }
            Object.DestroyImmediate(raiz.GetComponent<Peixe>(), true);
            alga.FindProperty("config").objectReferenceValue = AssetDatabase.LoadAssetAtPath<ConfigPeixe>(Config);
            alga.FindProperty("configDaAlga").objectReferenceValue =
                AssetDatabase.LoadAssetAtPath<ConfigAlgaQuePuxa>(ConfigDaAlga);
            alga.FindProperty("efeitoDeDerrota").objectReferenceValue =
                AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDerrotado).GetComponent<EfeitoDeDerrota>();

            Transform visual = raiz.transform.Find("Visual");
            var animator = visual.GetComponent<Animator>();
            animator.runtimeAnimatorController = controller;
            alga.FindProperty("animador").objectReferenceValue = animator;
            alga.ApplyModifiedPropertiesWithoutUndo();
            visual.GetComponent<SpriteRenderer>().sortingOrder = OrdemDoDesenho;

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

        // Entra uma vez: com a alga já na lista, os valores ficam como estão.
        private static void AdicionarNaFase()
        {
            var alga = AssetDatabase.LoadAssetAtPath<GameObject>(Prefab).GetComponent<Peixe>();
            var fase = new SerializedObject(AssetDatabase.LoadAssetAtPath<ScriptableObject>(ConfigFase));
            SerializedProperty grupos = fase.FindProperty("peixes");
            for (int i = 0; i < grupos.arraySize; i++)
            {
                if (grupos.GetArrayElementAtIndex(i).FindPropertyRelative("tipo").objectReferenceValue == alga)
                {
                    return;
                }
            }
            grupos.arraySize++;
            SerializedProperty grupo = grupos.GetArrayElementAtIndex(grupos.arraySize - 1);
            grupo.FindPropertyRelative("tipo").objectReferenceValue = alga;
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
