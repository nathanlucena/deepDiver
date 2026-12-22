using DeepDiver.Combate;
using DeepDiver.Peixes;
using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Cria o peixe-espada (DIVE-97) a partir do peixe passivo: o prefab, o efeito de derrota, a config, a vida e a
    /// linha dele na ConfigFaseTeste. O corpo fica na raiz, com a Vida, e o bico é um filho do Visual que só dá
    /// dano: sem Vida, o golpe da faca nele não faz nada, e por ser filho do Visual ele vira junto com o desenho.
    /// O que já existe não muda: depois de criado, ajuste no Inspector.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarPeixeEspada.Montar
    /// </summary>
    public static class MontarPeixeEspada
    {
        private const string Folha = "Personagens/peixe-espada";
        private const string Prefab = "Assets/Prefabs/PeixeEspada.prefab";
        private const string PrefabDerrotado = "Assets/Prefabs/PeixeEspadaDerrotado.prefab";
        private const string Config = "Assets/Settings/ConfigPeixeEspada.asset";
        private const string ConfigVida = "Assets/Settings/VidaPeixeEspada.asset";
        private const string Controller = "Assets/Animacoes/PeixeEspada/PeixeEspada.controller";
        private const string ConfigFase = "Assets/Settings/ConfigFaseTeste.asset";
        private const float PixelsPorUnidade = 16f;

        // Do peixes.py, em pixels do quadro de 68x24, cujo centro é o pivô: o corpo tem 26x9 e fica no centro,
        // e o bico tem 18x2, de x 47 a 65, na altura do centro.
        private static readonly Vector2 Corpo = new Vector2(26f, 9f) / PixelsPorUnidade;
        private static readonly Vector2 CentroDoBico = new Vector2(56f - 34f, 0f) / PixelsPorUnidade;

        // O bico do desenho tem 2 px de altura. A área de dano tem 4, para o toque não depender de um pixel.
        private static readonly Vector2 Bico = new Vector2(18f, 4f) / PixelsPorUnidade;

        private const int QuadroDaDerrota = 6;
        private const int AndarMinimo = 1;
        private const int Peso = 5;
        private const int LimiteDeVivos = 0;

        [MenuItem("DeepDiver/Inimigos/Montar peixe-espada")]
        public static void Montar()
        {
            Copiar("Assets/Settings/ConfigPeixePassivo.asset", Config, config =>
            {
                config.FindProperty("velocidade").floatValue = 1.8f;
                // 11 px do centro até a ponta da vela ou da barriga virada, no maior quadro.
                config.FindProperty("meiaAlturaDoDesenho").floatValue = 0.6875f;
                // O bico passa 1,125 do corpo: a folga cobre o bico e mais um pouco.
                config.FindProperty("folgaDaParede").floatValue = 1.25f;
            });
            Copiar("Assets/Settings/VidaPeixePassivo.asset", ConfigVida, _ => { });

            var controller = AssetDatabase.LoadAssetAtPath<RuntimeAnimatorController>(Controller);
            Sprite parado = ImportarArte.Quadro(Folha, 0);
            Sprite derrota = ImportarArte.Quadro(Folha, QuadroDaDerrota);
            if (controller == null || parado == null || derrota == null)
            {
                Debug.LogError("[DeepDiver] Falta a folha ou o controller do peixe-espada: rode Importar arte e Montar animações.");
                return;
            }

            if (AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDerrotado) == null)
            {
                GameObject raiz = PrefabUtility.LoadPrefabContents("Assets/Prefabs/PeixePassivoDerrotado.prefab");
                raiz.name = "PeixeEspadaDerrotado";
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
            Debug.Log("[DeepDiver] Peixe-espada montado.");
        }

        private static void CriarPrefab(RuntimeAnimatorController controller)
        {
            GameObject raiz = PrefabUtility.LoadPrefabContents("Assets/Prefabs/PeixePassivo.prefab");
            raiz.name = "PeixeEspada";
            raiz.GetComponent<BoxCollider2D>().size = Corpo;

            var peixe = new SerializedObject(raiz.GetComponent<Peixe>());
            peixe.FindProperty("config").objectReferenceValue = AssetDatabase.LoadAssetAtPath<ConfigPeixe>(Config);
            peixe.FindProperty("efeitoDeDerrota").objectReferenceValue =
                AssetDatabase.LoadAssetAtPath<GameObject>(PrefabDerrotado).GetComponent<EfeitoDeDerrota>();
            peixe.ApplyModifiedPropertiesWithoutUndo();

            var vida = new SerializedObject(raiz.GetComponent<Vida>());
            vida.FindProperty("config").objectReferenceValue = AssetDatabase.LoadAssetAtPath<ConfigVida>(ConfigVida);
            vida.ApplyModifiedPropertiesWithoutUndo();

            Transform visual = raiz.transform.Find("Visual");
            visual.GetComponent<Animator>().runtimeAnimatorController = controller;

            var bico = new GameObject("Bico") { layer = raiz.layer };
            bico.transform.SetParent(visual, false);
            bico.transform.localPosition = CentroDoBico;
            var colisor = bico.AddComponent<BoxCollider2D>();
            colisor.isTrigger = true;
            colisor.size = Bico;
            var dano = new SerializedObject(bico.AddComponent<DanoAoEncostar>());
            dano.FindProperty("alvos").intValue =
                new SerializedObject(raiz.GetComponent<DanoAoEncostar>()).FindProperty("alvos").intValue;
            dano.ApplyModifiedPropertiesWithoutUndo();

            PrefabUtility.SaveAsPrefabAsset(raiz, Prefab);
            PrefabUtility.UnloadPrefabContents(raiz);
        }

        // Entra uma vez: com o peixe-espada já na lista, os valores ficam como estão.
        private static void AdicionarNaFase()
        {
            var peixe = AssetDatabase.LoadAssetAtPath<GameObject>(Prefab).GetComponent<Peixe>();
            var fase = new SerializedObject(AssetDatabase.LoadAssetAtPath<ScriptableObject>(ConfigFase));
            SerializedProperty grupos = fase.FindProperty("peixes");
            for (int i = 0; i < grupos.arraySize; i++)
            {
                if (grupos.GetArrayElementAtIndex(i).FindPropertyRelative("tipo").objectReferenceValue == peixe)
                {
                    return;
                }
            }
            grupos.arraySize++;
            SerializedProperty grupo = grupos.GetArrayElementAtIndex(grupos.arraySize - 1);
            grupo.FindPropertyRelative("tipo").objectReferenceValue = peixe;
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

        private static void PorDesenho(string caminho, string filho, Sprite sprite)
        {
            GameObject raiz = PrefabUtility.LoadPrefabContents(caminho);
            Transform alvo = filho.Length > 0 ? raiz.transform.Find(filho) : raiz.transform;
            alvo.GetComponent<SpriteRenderer>().sprite = sprite;
            PrefabUtility.SaveAsPrefabAsset(raiz, caminho);
            PrefabUtility.UnloadPrefabContents(raiz);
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
