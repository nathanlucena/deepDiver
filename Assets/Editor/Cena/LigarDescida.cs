using DeepDiver.Cenario;
using DeepDiver.Hud;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Põe na Fase_Teste a profundidade da partida (DIVE-65), no objeto do GerenciadorDaFase, e liga quem a lê.
    /// Pode rodar de novo: só acerta as referências.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.LigarDescida.LigarNaFaseTeste
    /// </summary>
    public static class LigarDescida
    {
        [MenuItem("DeepDiver/Cena/Ligar profundidade e descida")]
        public static void LigarNaFaseTeste()
        {
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out GameObject raiz, out _))
            {
                return;
            }
            var gerenciador = Object.FindAnyObjectByType<GerenciadorDaFase>();
            var peixes = Object.FindAnyObjectByType<PosicionadorDePeixes>();
            var peixesNaTela = Object.FindAnyObjectByType<PeixesNaTela>();
            var fase = raiz.GetComponent<Fase>();
            if (gerenciador == null || peixes == null || peixesNaTela == null || fase == null)
            {
                Debug.LogError("[DeepDiver] Faltou o GerenciadorDaFase, o PosicionadorDePeixes, o PeixesNaTela ou a " +
                               "Fase na cena. Nada foi alterado.");
                return;
            }

            Object config = new SerializedObject(peixes).FindProperty("config").objectReferenceValue;
            ProfundidadeDaPartida profundidade = Obter<ProfundidadeDaPartida>(gerenciador.gameObject);
            Ligar(profundidade, ("config", config), ("fase", fase));
            Ligar(peixesNaTela, ("profundidade", profundidade));

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Profundidade da partida ligada na Fase_Teste.");
        }

        private static T Obter<T>(GameObject objeto) where T : Component
        {
            return objeto.TryGetComponent(out T componente) ? componente : objeto.AddComponent<T>();
        }

        private static void Ligar(Object alvo, params (string campo, Object valor)[] campos)
        {
            var ajustes = new SerializedObject(alvo);
            foreach ((string campo, Object valor) in campos)
            {
                SerializedProperty propriedade = ajustes.FindProperty(campo);
                if (propriedade == null || valor == null)
                {
                    Debug.LogError($"[DeepDiver] {alvo.GetType().Name}: não consegui ligar o campo {campo}.", alvo);
                    continue;
                }
                propriedade.objectReferenceValue = valor;
            }
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
