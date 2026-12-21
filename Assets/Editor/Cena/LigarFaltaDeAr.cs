using DeepDiver.Cenario;
using DeepDiver.Jogador;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Põe no prefab do mergulhador o aviso de falta de ar (DIVE-92): o material que mistura o azul no corpo, as
    /// bolhinhas da cabeça, copiadas das bolhas que ele já tem, e o AvisoDeFaltaDeAr. Depois liga o aviso na
    /// Fase_Teste. Rode depois do Configurar importação e do Ligar respiração. Pode rodar de novo: a cor, as
    /// forças e o ritmo ficam como estão no Inspector.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.LigarFaltaDeAr.LigarNaFaseTeste
    /// </summary>
    public static class LigarFaltaDeAr
    {
        private const string CaminhoPrefab = "Assets/Prefabs/Mergulhador.prefab";
        private const string MaterialDoCorpo = "Assets/Materiais/Mergulhador.mat";
        private const string MaterialDasBolhinhas = "Assets/Materiais/FaltaDeAr.mat";
        private const string MaterialDasBolhas = "Assets/Materiais/Bolhas.mat";
        private const string NomeDoShader = "DeepDiver/Sprite com mistura";
        private const string Folha = "Efeitos/falta-de-ar-folha";
        private const string NomeDasBolhinhas = "BolhinhasDaFaltaDeAr";

        private const int Desenhos = 3;
        private const float LadoDoDesenho = 6f / 16f;
        private const float PorSegundo = 5f;

        // Por cima do corpo, que é 11.
        private const int Ordem = 12;

        // Acima da cabeça, no meio: não depende do desenho do snorkel.
        private static readonly Vector3 Lugar = new Vector3(0f, 1f, 0f);

        [MenuItem("DeepDiver/Cena/Ligar aviso de falta de ar")]
        public static void LigarNaFaseTeste()
        {
            Shader shader = Shader.Find(NomeDoShader);
            var modelo = AssetDatabase.LoadAssetAtPath<Material>(MaterialDasBolhas);
            Sprite primeira = ImportarArte.Quadro(Folha, 0);
            if (shader == null || modelo == null || primeira == null)
            {
                Debug.LogError($"[DeepDiver] Faltou o shader {NomeDoShader}, o {MaterialDasBolhas} ou a folha {Folha}. " +
                               "Nada foi alterado.");
                return;
            }
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out _, out _))
            {
                return;
            }
            var respiracao = Object.FindAnyObjectByType<Respiracao>();
            var gerenciador = Object.FindAnyObjectByType<GerenciadorDaFase>();
            if (respiracao == null || gerenciador == null)
            {
                Debug.LogError("[DeepDiver] Faltou na cena o GerenciadorDaFase ou a Respiracao (vem do menu DeepDiver > " +
                               "Cena > Ligar respiração). Nada foi alterado.");
                return;
            }

            AjustarPrefab(ObterMaterial(MaterialDoCorpo, () => new Material(shader)),
                ObterMaterial(MaterialDasBolhinhas, () => new Material(modelo) { mainTexture = primeira.texture }));

            var aviso = Object.FindAnyObjectByType<AvisoDeFaltaDeAr>();
            var ajustes = new SerializedObject(aviso);
            ajustes.FindProperty("respiracao").objectReferenceValue = respiracao;
            ajustes.FindProperty("gerenciador").objectReferenceValue = gerenciador;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Aviso de falta de ar ligado no mergulhador e na Fase_Teste.");
        }

        private static void AjustarPrefab(Material doCorpo, Material dasBolhinhas)
        {
            GameObject raiz = PrefabUtility.LoadPrefabContents(CaminhoPrefab);
            var bolhas = (ParticleSystem)new SerializedObject(raiz.GetComponent<BolhasMergulhador>())
                .FindProperty("bolhas").objectReferenceValue;
            var corpo = ((Transform)new SerializedObject(raiz.GetComponent<Mergulhador>())
                .FindProperty("visual").objectReferenceValue).GetComponent<SpriteRenderer>();
            corpo.sharedMaterial = doCorpo;

            var ajustes = new SerializedObject(PecasDaInterface.Obter<AvisoDeFaltaDeAr>(raiz));
            ajustes.FindProperty("corpo").objectReferenceValue = corpo;
            ajustes.FindProperty("bolhinhas").objectReferenceValue = MontarBolhinhas(bolhas, dasBolhinhas);
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            PrefabUtility.SaveAsPrefabAsset(raiz, CaminhoPrefab);
            PrefabUtility.UnloadPrefabContents(raiz);
        }

        // Sobem e balançam como as bolhas do nado. Mudam o desenho, a quantidade e a vida, mais curta: quando o ar
        // volta, as últimas somem logo.
        private static ParticleSystem MontarBolhinhas(ParticleSystem bolhas, Material material)
        {
            Transform pai = bolhas.transform.parent;
            Transform existente = pai.Find(NomeDasBolhinhas);
            ParticleSystem bolhinhas = existente != null
                ? existente.GetComponent<ParticleSystem>()
                : Object.Instantiate(bolhas, pai);
            bolhinhas.name = NomeDasBolhinhas;
            bolhinhas.transform.localPosition = Lugar;

            ParticleSystem.MainModule principal = bolhinhas.main;
            principal.playOnAwake = false;
            principal.startSize = LadoDoDesenho;
            principal.startLifetime = new ParticleSystem.MinMaxCurve(0.7f, 1.1f);
            ParticleSystem.EmissionModule emissao = bolhinhas.emission;
            emissao.enabled = true;
            emissao.rateOverTime = PorSegundo;
            ParticleSystem.TextureSheetAnimationModule folha = bolhinhas.textureSheetAnimation;
            for (int i = 0; i < Desenhos; i++)
            {
                Sprite desenho = ImportarArte.Quadro(Folha, i);
                if (i < folha.spriteCount)
                {
                    folha.SetSprite(i, desenho);
                }
                else
                {
                    folha.AddSprite(desenho);
                }
            }
            var renderizador = bolhinhas.GetComponent<ParticleSystemRenderer>();
            renderizador.sharedMaterial = material;
            renderizador.sortingOrder = Ordem;
            return bolhinhas;
        }

        // O que já existe fica como está.
        private static Material ObterMaterial(string caminho, System.Func<Material> criar)
        {
            var material = AssetDatabase.LoadAssetAtPath<Material>(caminho);
            if (material == null)
            {
                material = criar();
                AssetDatabase.CreateAsset(material, caminho);
            }
            return material;
        }
    }
}
