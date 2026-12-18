using System.Collections;
using DeepDiver.Audio;
using DeepDiver.Cenario;
using DeepDiver.Interface;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.Menu
{
    /// <summary>
    /// Do Jogar até a fase: a Topete mergulha, a cortina cobre a praia, a fase abre parada atrás dela e só
    /// começa quando a cortina sai. Só existe para quem vem do menu: a fase aberta direto, ou recomeçada,
    /// começa na hora. Passa de uma cena para a outra com a cortina e se apaga no fim.
    /// </summary>
    public class PassagemParaAFase : MonoBehaviour
    {
        [SerializeField] private MenuInicial menu;
        [SerializeField] private SaidaDeSom saida;
        [SerializeField] private Cortina cortina;

        [Tooltip("Nome da cena. Ela precisa estar na lista de cenas do build.")]
        [SerializeField] private string fase = "Fase_Teste";

        [Header("Entrada na água")]
        [SerializeField] private QuadrosUmaVez topete;
        [SerializeField] private AudioClip mergulho;

        [Tooltip("Quadro, a partir de 0, em que a cabeça entra na água e o som toca.")]
        [SerializeField, Min(0)] private int quadroDoMergulho = 3;

        [Tooltip("Quadro, a partir de 0, em que a cortina começa a subir. O respingo é o 5.")]
        [SerializeField, Min(0)] private int quadroDaCortina = 6;

        private AsyncOperation carga;
        private GerenciadorDaFase gerenciador;

        private void OnEnable()
        {
            menu.AoJogar += Comecar;
            SceneManager.sceneLoaded += SegurarFase;
        }

        private void OnDisable()
        {
            menu.AoJogar -= Comecar;
            SceneManager.sceneLoaded -= SegurarFase;
        }

        // Carrega a fase em segundo plano já com o menu na tela: no Jogar, ela costuma estar pronta, e o
        // mergulho não trava. Os objetos dela só são criados depois, com a tela coberta.
        private IEnumerator Start()
        {
            yield return null;
            carga = SceneManager.LoadSceneAsync(fase);
            carga.allowSceneActivation = false;
        }

        private void Comecar() => StartCoroutine(Passar());

        private IEnumerator Passar()
        {
            DontDestroyOnLoad(gameObject);
            topete.Tocar();
            yield return EsperarQuadro(quadroDoMergulho);
            saida.Tocar(mergulho);
            yield return EsperarQuadro(quadroDaCortina);
            saida.CalarAmbiente(cortina.TempoParaCobrir);
            yield return cortina.Cobrir();

            while (carga == null)
            {
                yield return null;
            }
            carga.allowSceneActivation = true;
            while (!carga.isDone)
            {
                yield return null;
            }
            // O primeiro quadro da fase é o mais demorado: passa com a tela ainda coberta.
            yield return null;
            yield return cortina.Descobrir();
            gerenciador.Comecar();
            Destroy(gameObject);
        }

        private IEnumerator EsperarQuadro(int quadro)
        {
            while (topete.Tocando && topete.Quadro < quadro)
            {
                yield return null;
            }
        }

        // O aviso vem depois do Awake e antes do Start dos objetos da fase: nada andou ainda.
        private void SegurarFase(Scene cena, LoadSceneMode modo)
        {
            if (cena.name == fase)
            {
                gerenciador = FindAnyObjectByType<GerenciadorDaFase>();
                gerenciador.Esperar();
            }
        }
    }
}
