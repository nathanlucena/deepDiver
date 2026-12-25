using System.Collections;
using DeepDiver.Audio;
using DeepDiver.Cenario;
using DeepDiver.Interface;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.Telas
{
    /// <summary>
    /// Sai da fase pela cortina de água: recomeça do andar 1, sem a abertura, ou volta para a praia. A cortina
    /// cobre a fase, a cena troca por baixo dela e ela sai pelo alto. A fase recomeçada só anda depois disso.
    /// Fica num Canvas só dela, por cima de tudo, que passa para a cena nova durante a troca e se apaga no fim.
    /// </summary>
    public class SaidaDaFase : MonoBehaviour
    {
        [SerializeField] private Cortina cortina;
        [SerializeField] private SaidaDeSom saida;

        [Tooltip("Cena da praia, com o menu. Ela precisa estar na lista de cenas do build.")]
        [SerializeField] private string menu = "Praia";

        private GerenciadorDaFase faseNova;
        private bool carregou;
        private bool abrirLoja;

        /// <summary>Vale do primeiro pedido até o fim: os outros pedidos são ignorados.</summary>
        public bool Saindo { get; private set; }

        private void OnDisable() => SceneManager.sceneLoaded -= Segurar;

        /// <summary>A mesma fase de novo, do começo.</summary>
        public void Recomecar() => Sair(gameObject.scene.name);

        public void IrParaOMenu() => Sair(menu);

        /// <summary>Para a praia, com a loja já aberta quando a cortina sai.</summary>
        public void IrParaALoja()
        {
            abrirLoja = !Saindo;
            Sair(menu);
        }

        private void Sair(string cena)
        {
            if (Saindo)
            {
                return;
            }
            Saindo = true;
            StartCoroutine(Passar(cena));
        }

        private IEnumerator Passar(string cena)
        {
            if (saida != null)
            {
                saida.CalarAmbiente(cortina.TempoParaCobrir);
            }
            yield return cortina.Cobrir();

            DontDestroyOnLoad(gameObject);
            SceneManager.sceneLoaded += Segurar;
            SceneManager.LoadScene(cena);
            while (!carregou)
            {
                yield return null;
            }
            SceneManager.sceneLoaded -= Segurar;
            // O primeiro quadro da cena nova é o mais demorado: passa com a tela ainda coberta.
            yield return null;
            yield return cortina.Descobrir();
            if (faseNova != null)
            {
                faseNova.Comecar();
            }
            Destroy(gameObject);
        }

        // O aviso vem depois do Awake e antes do Start dos objetos da cena nova: nada andou ainda.
        private void Segurar(Scene cena, LoadSceneMode modo)
        {
            carregou = true;
            foreach (GameObject raiz in cena.GetRootGameObjects())
            {
                TelaDaLoja loja = abrirLoja ? raiz.GetComponentInChildren<TelaDaLoja>() : null;
                if (loja != null)
                {
                    loja.Abrir();
                    return;
                }
                faseNova = raiz.GetComponentInChildren<GerenciadorDaFase>();
                if (faseNova != null)
                {
                    faseNova.Esperar();
                    return;
                }
            }
        }
    }
}
