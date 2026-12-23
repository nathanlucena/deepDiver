using DeepDiver.Cenario;
using DeepDiver.Combate;
using DeepDiver.Jogador;
using DeepDiver.Loja;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Põe os ItensNaPartida (DIVE-85) na Fase_Teste, no objeto do GerenciadorDaFase, ligados a quem recebe cada
    /// item. Pode rodar de novo: só acerta as referências.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.LigarItens.LigarNaFaseTeste
    /// </summary>
    public static class LigarItens
    {
        private const string CaminhoLoja = "Assets/Settings/ConfigLoja.asset";

        [MenuItem("DeepDiver/Loja/Ligar itens na partida")]
        public static void LigarNaFaseTeste()
        {
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out _, out _))
            {
                return;
            }
            var loja = AssetDatabase.LoadAssetAtPath<ConfigLoja>(CaminhoLoja);
            var gerenciador = Object.FindAnyObjectByType<GerenciadorDaFase>();
            var mergulhador = Object.FindAnyObjectByType<Mergulhador>();
            var respiracao = Object.FindAnyObjectByType<Respiracao>();
            var visao = Object.FindAnyObjectByType<VeuDaVisao>();
            Arma arma = mergulhador != null ? mergulhador.GetComponentInChildren<Arma>(true) : null;
            if (loja == null || gerenciador == null || respiracao == null || visao == null || arma == null)
            {
                Debug.LogError("[DeepDiver] Faltou a ConfigLoja, o GerenciadorDaFase, o Mergulhador com a Arma, a " +
                               "Respiracao ou o VeuDaVisao. Nada foi alterado.");
                return;
            }
            var itens = new SerializedObject(PecasDaInterface.Obter<ItensNaPartida>(gerenciador.gameObject));
            itens.FindProperty("loja").objectReferenceValue = loja;
            itens.FindProperty("mergulhador").objectReferenceValue = mergulhador;
            itens.FindProperty("vidaDoMergulhador").objectReferenceValue = mergulhador.GetComponent<Vida>();
            itens.FindProperty("arma").objectReferenceValue = arma;
            itens.FindProperty("respiracao").objectReferenceValue = respiracao;
            itens.FindProperty("visao").objectReferenceValue = visao;
            itens.ApplyModifiedPropertiesWithoutUndo();
            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Itens da loja ligados na Fase_Teste.");
        }
    }
}
