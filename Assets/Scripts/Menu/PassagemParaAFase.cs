using DeepDiver.Audio;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.Menu
{
    /// <summary>
    /// O que acontece entre o Jogar e a fase. Por enquanto, a fase abre assim que o menu some. O mergulho da
    /// Topete, a troca de imagem e o bloqueio dos gestos (DIVE-45) entram aqui: o menu não precisa mudar.
    /// </summary>
    public class PassagemParaAFase : MonoBehaviour
    {
        [SerializeField] private MenuInicial menu;
        [SerializeField] private SaidaDeSom saida;

        [Tooltip("Nome da cena. Ela precisa estar na lista de cenas do build.")]
        [SerializeField] private string fase = "Fase_Teste";

        private void OnEnable()
        {
            menu.AoJogar += Comecar;
            menu.AoSumir += AbrirFase;
        }

        private void OnDisable()
        {
            menu.AoJogar -= Comecar;
            menu.AoSumir -= AbrirFase;
        }

        private void Comecar() => saida.CalarAmbiente(menu.TempoParaSumir);

        private void AbrirFase() => SceneManager.LoadScene(fase);
    }
}
