using DeepDiver.Combate;
using DeepDiver.Peixes;
using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Cria a enguia elétrica (DIVE-103) a partir do peixe passivo: o prefab, o efeito de derrota, as configs, a vida
    /// e a linha dela na ConfigFaseTeste, com no máximo uma viva. Os raios do choque são um filho da raiz, fora do
    /// Visual, desenhado em modo Tiled: a Enguia estica ele na largura do andar. O que já existe não muda: depois
    /// de criado, ajuste no Inspector.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarEnguia.Montar
    /// </summary>
    public static class MontarEnguia
    {
        private const string Folha = "Personagens/enguia";
        private const string FolhaDoChoque = "Personagens/choque-da-enguia";
        private const string Prefab = "Assets/Prefabs/Enguia.prefab";
        private const string PrefabDerrotado = "Assets/Prefabs/EnguiaDerrotada.prefab";
        private const string Config = "Assets/Settings/ConfigPeixeEnguia.asset";
        private const string ConfigDaEnguia = "Assets/Settings/ConfigEnguia.asset";
        private const string ConfigVida = "Assets/Settings/VidaEnguia.asset";
        private const string Controller = "Assets/Animacoes/Enguia/Enguia.controller";
        private const string ControllerDoChoque = "Assets/Animacoes/ChoqueDaEnguia/ChoqueDaEnguia.controller";
        private const string ConfigFase = "Assets/Settings/ConfigFaseTeste.asset";
        private const float PixelsPorUnidade = 16f;

        // Do enguia.py: o corpo tem uns 44x9 px no meio do quadro de 64x32, sem a ponta fina do rabo.
        private static readonly Vector2 Corpo = new Vector2(44f, 9f) / PixelsPorUnidade;

        // Na frente do mergulhador (9 a 12): os raios passam por cima dele.
        private const int OrdemDoChoque = 14;

        private const int QuadroDaDerrota = 12;
        private const int AndarMinimo = 1;
        private const int Peso = 4;
        private const int LimiteDeVivos = 1;

        [MenuItem("DeepDiver/Inimigos/Montar enguia")]
        public static void Montar()
        {
            Copiar("Assets/Settings/ConfigPeixePassivo.asset", Config, config =>
            {
                config.FindProperty("velocidade").floatValue = 1.2f;
                // 10 px do centro até a ponta das faíscas ou do rabo balançando.
                config.FindProperty("meiaAlturaDoDesenho").floatValue = 0.625f;
                config.FindProperty("folgaDaParede").floatValue = 0.35f;
            });
            Copiar("Assets/Settings/VidaPeixePassivo.asset", ConfigVida, _ => { });
            if (AssetDatabase.LoadAssetAtPath<ConfigEnguia>(ConfigDaEnguia) == null)
            {
                AssetDatabase.CreateAsset(ScriptableObject.CreateInstance<ConfigEnguia>(), ConfigDaEnguia);
            }

            var controller = AssetDatabase.LoadAssetAtPath<RuntimeAnimatorController>(Controller);
            var controllerDoChoque = AssetDatabase.LoadAssetAtPath<RuntimeAnimatorController>(ControllerDoChoque);
            Sprite parada = ImportarArte.Quadro(Folha, 0);
            Sprite derrota = ImportarArte.Quadro(Folha, QuadroDaDerrota);
            Sprite raio = ImportarArte.Quadro(FolhaDoChoque, 0);
            if (controller == null || controllerDoChoque == null || parada == null || derrota == null || raio == null)
            {
                Debug.LogError("[DeepDiver] Falta a folha ou o controller da enguia: rode Importar arte e Montar animações.");
                return;
            }

            if (AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDerrotado) == null)
            {
                GameObject raiz = PrefabUtility.LoadPrefabContents("Assets/Prefabs/PeixePassivoDerrotado.prefab");
                raiz.name = "EnguiaDerrotada";
                raiz.GetComponent<Animator>().runtimeAnimatorController = controller;
                PrefabUtility.SaveAsPrefabAsset(raiz, PrefabDerrotado);
                PrefabUtility.UnloadPrefabContents(raiz);
            }

            if (AssetDatabase.LoadAssetAtPath<GameObject>(Prefab) == null)
            {
                CriarPrefab(controller, controllerDoChoque);
            }

            // O desenho entra numa segunda passada, com o prefab já gravado: trocado na criação, o sprite
            // voltava para o do peixe passivo.
            PorDesenho(PrefabDerrotado, "", derrota);
            PorDesenho(Prefab, "Visual", parada);
            PorDesenho(Prefab, "Choque", raio);

            AdicionarNaFase();
            AssetDatabase.SaveAssets();
            Debug.Log("[DeepDiver] Enguia montada.");
        }

        private static void CriarPrefab(RuntimeAnimatorController controller, RuntimeAnimatorController controllerDoChoque)
        {
            GameObject raiz = PrefabUtility.LoadPrefabContents("Assets/Prefabs/PeixePassivo.prefab");
            raiz.name = "Enguia";
            raiz.GetComponent<BoxCollider2D>().size = Corpo;

            // O peixe vira enguia: os campos da base passam para o componente novo.
            var peixe = new SerializedObject(raiz.GetComponent<Peixe>());
            var enguia = new SerializedObject(raiz.AddComponent<Enguia>());
            foreach (string campo in new[] { "visual", "camadaParede", "perola" })
            {
                enguia.CopyFromSerializedProperty(peixe.FindProperty(campo));
            }
            Object.DestroyImmediate(raiz.GetComponent<Peixe>(), true);
            enguia.FindProperty("config").objectReferenceValue = AssetDatabase.LoadAssetAtPath<ConfigPeixe>(Config);
            enguia.FindProperty("configDaEnguia").objectReferenceValue =
                AssetDatabase.LoadAssetAtPath<ConfigEnguia>(ConfigDaEnguia);
            enguia.FindProperty("efeitoDeDerrota").objectReferenceValue =
                AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDerrotado).GetComponent<EfeitoDeDerrota>();

            Transform visual = raiz.transform.Find("Visual");
            var animator = visual.GetComponent<Animator>();
            animator.runtimeAnimatorController = controller;
            enguia.FindProperty("animador").objectReferenceValue = animator;

            var choque = new GameObject("Choque") { layer = raiz.layer };
            choque.transform.SetParent(raiz.transform, false);
            var raios = choque.AddComponent<SpriteRenderer>();
            raios.drawMode = SpriteDrawMode.Tiled;
            raios.tileMode = SpriteTileMode.Continuous;
            raios.sortingLayerID = visual.GetComponent<SpriteRenderer>().sortingLayerID;
            raios.sortingOrder = OrdemDoChoque;
            choque.AddComponent<Animator>().runtimeAnimatorController = controllerDoChoque;
            choque.SetActive(false);
            enguia.FindProperty("raios").objectReferenceValue = raios;
            enguia.ApplyModifiedPropertiesWithoutUndo();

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

        // Entra uma vez: com a enguia já na lista, os valores ficam como estão.
        private static void AdicionarNaFase()
        {
            var enguia = AssetDatabase.LoadAssetAtPath<GameObject>(Prefab).GetComponent<Peixe>();
            var fase = new SerializedObject(AssetDatabase.LoadAssetAtPath<ScriptableObject>(ConfigFase));
            SerializedProperty grupos = fase.FindProperty("peixes");
            for (int i = 0; i < grupos.arraySize; i++)
            {
                if (grupos.GetArrayElementAtIndex(i).FindPropertyRelative("tipo").objectReferenceValue == enguia)
                {
                    return;
                }
            }
            grupos.arraySize++;
            SerializedProperty grupo = grupos.GetArrayElementAtIndex(grupos.arraySize - 1);
            grupo.FindPropertyRelative("tipo").objectReferenceValue = enguia;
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
