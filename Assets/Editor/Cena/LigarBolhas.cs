using DeepDiver.Cenario;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta o prefab da bolha grande de oxigênio (DIVE-72) e põe na Fase_Teste quem solta as bolhas, no objeto
    /// do GerenciadorDaFase. Rode depois do Configurar importação e do Ligar respiração. Pode rodar de novo: só
    /// acerta o prefab e as referências.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.LigarBolhas.LigarNaFaseTeste
    /// </summary>
    public static class LigarBolhas
    {
        private const string CaminhoPrefab = "Assets/Prefabs/BolhaDeOxigenio.prefab";

        // Do pixel-art/drops/drops.json.
        // As duas folhas têm 4 quadros.
        private const int Quadros = 4;
        private const float QuadrosPorSegundo = 6f;
        private const float QuadrosPorSegundoDoEstouro = 12f;
        private const float Raio = 0.55f;

        [MenuItem("DeepDiver/Cena/Ligar bolhas de oxigênio")]
        public static void LigarNaFaseTeste()
        {
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out GameObject raiz, out _))
            {
                return;
            }
            var respiracao = Object.FindAnyObjectByType<Respiracao>();
            if (respiracao == null)
            {
                Debug.LogError("[DeepDiver] Faltou a Respiracao na cena (vem do menu DeepDiver > Cena > Ligar " +
                               "respiração). Nada foi alterado.");
                return;
            }
            var daRespiracao = new SerializedObject(respiracao);
            Object config = daRespiracao.FindProperty("config").objectReferenceValue;
            // Grava no asset os campos novos da config, com os valores padrão.
            EditorUtility.SetDirty(config);
            AssetDatabase.SaveAssetIfDirty(config);

            Sprite[] quadros = LerQuadros("Coletaveis/bolha-grande-folha");
            Sprite[] quadrosDoEstouro = LerQuadros("Coletaveis/bolha-estouro-folha");
            var prefab = PrefabDeColetavel.Montar<BolhaDeOxigenio>(CaminhoPrefab, quadros[0], Raio, (campos, desenho) =>
            {
                MontarFundo.Animar(desenho.gameObject, quadros, QuadrosPorSegundo, 0);
                var estouro = PecasDaInterface.Obter<QuadrosUmaVez>(desenho.gameObject);
                var doEstouro = new SerializedObject(estouro);
                MontarFundo.PreencherQuadros(doEstouro, quadrosDoEstouro, QuadrosPorSegundoDoEstouro);
                doEstouro.FindProperty("tocarAoLigar").boolValue = false;
                doEstouro.FindProperty("sumirNoFim").boolValue = true;
                doEstouro.ApplyModifiedPropertiesWithoutUndo();
                campos.FindProperty("estouro").objectReferenceValue = estouro;
                campos.FindProperty("config").objectReferenceValue = config;
                campos.FindProperty("desenho").objectReferenceValue = desenho;
            });

            var ajustes = new SerializedObject(PecasDaInterface.Obter<SoltadorDeBolhas>(respiracao.gameObject));
            ajustes.FindProperty("config").objectReferenceValue = config;
            ajustes.FindProperty("fase").objectReferenceValue = raiz.GetComponent<Fase>();
            ajustes.FindProperty("profundidade").objectReferenceValue =
                daRespiracao.FindProperty("profundidade").objectReferenceValue;
            ajustes.FindProperty("respiracao").objectReferenceValue = respiracao;
            ajustes.FindProperty("prefab").objectReferenceValue = prefab;
            ajustes.FindProperty("camadaParede").intValue = LayerMask.GetMask("Parede");
            ajustes.FindProperty("ocupado").intValue = LayerMask.GetMask("Mergulhador", "Peixe", "Coletavel");
            ajustes.ApplyModifiedPropertiesWithoutUndo();

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Bolhas de oxigênio ligadas na Fase_Teste.");
        }

        private static Sprite[] LerQuadros(string folha)
        {
            var quadros = new Sprite[Quadros];
            for (int i = 0; i < quadros.Length; i++)
            {
                quadros[i] = ImportarArte.Quadro(folha, i);
            }
            return quadros;
        }
    }
}
