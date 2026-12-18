using System;
using System.Collections;
using DeepDiver.Combate;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.Cenario
{
    public enum EstadoDaFase
    {
        Esperando,
        Jogando,
        Vencida,
        Perdida
    }

    /// <summary>
    /// Decide quando a fase começa, anda e termina. Cada fase termina uma vez só.
    /// </summary>
    public class GerenciadorDaFase : MonoBehaviour
    {
        [SerializeField] private Fase fase;
        [SerializeField] private PosicionadorDePeixes peixes;
        [SerializeField] private Vida vidaDoMergulhador;

        [Tooltip("Segundos entre a derrota e o recomeço da fase.")]
        [SerializeField, Min(0f)] private float tempoParaRecomecar = 2f;

        /// <summary>Dispara quando o último peixe da fase morre, com o jogo já pausado e as pérolas guardadas.</summary>
        public event Action AoVencer;

        /// <summary>Dispara quando o mergulhador morre, com as pérolas guardadas. A fase recomeça logo depois.</summary>
        public event Action AoPerder;

        public EstadoDaFase Estado { get; private set; } = EstadoDaFase.Jogando;

        // A fase começa na hora, a menos que alguém chame o Esperar antes do Start.
        private void Awake() => MudarEstado(EstadoDaFase.Jogando);

        // O timeScale não volta sozinho: quem sai da fase com ela parada encontra o tempo andando.
        private void OnDestroy() => Time.timeScale = 1f;

        private void OnEnable()
        {
            peixes.AoMudarContagem += ConferirVitoria;
            vidaDoMergulhador.AoMorrer += Perder;
        }

        private void OnDisable()
        {
            peixes.AoMudarContagem -= ConferirVitoria;
            vidaDoMergulhador.AoMorrer -= Perder;
        }

        /// <summary>
        /// Segura a fase parada, com tudo já no lugar, até o Comecar. Chame logo depois de a cena carregar.
        /// </summary>
        public void Esperar() => MudarEstado(EstadoDaFase.Esperando);

        /// <summary>Solta a fase que estava esperando.</summary>
        public void Comecar()
        {
            if (Estado == EstadoDaFase.Esperando)
            {
                MudarEstado(EstadoDaFase.Jogando);
            }
        }

        // Só aqui se decide se o tempo do jogo anda. Com ele parado, nada nada, nasce, ataca ou conta, e os
        // gestos não valem.
        private void MudarEstado(EstadoDaFase novo)
        {
            Estado = novo;
            bool parada = novo == EstadoDaFase.Esperando || novo == EstadoDaFase.Vencida;
            Time.timeScale = parada ? 0f : 1f;
        }

        // Peixe em aviso ou por nascer também conta: sem nenhum vivo, a fase pode não ter acabado.
        private void ConferirVitoria()
        {
            if (peixes.Restantes == 0 && Estado == EstadoDaFase.Jogando)
            {
                Vencer();
            }
        }

        private void Vencer()
        {
            Terminar(EstadoDaFase.Vencida);
            Debug.Log("[Fase] Vitória: todos os peixes foram derrotados.");
            AoVencer?.Invoke();
        }

        private void Perder()
        {
            // Se o último peixe e o mergulhador morrerem juntos, vale o que aconteceu primeiro.
            if (Estado != EstadoDaFase.Jogando)
            {
                return;
            }
            Terminar(EstadoDaFase.Perdida);
            Debug.Log("[Fase] Derrota: o mergulhador morreu.");
            AoPerder?.Invoke();
            StartCoroutine(Recomecar());
        }

        // Guarda antes dos eventos: quem ouvir o fim da fase, em qualquer ordem, já encontra o total certo.
        private void Terminar(EstadoDaFase fim)
        {
            MudarEstado(fim);
            fase.Perolas.Guardar();
        }

        private IEnumerator Recomecar()
        {
            yield return new WaitForSeconds(tempoParaRecomecar);
            SceneManager.LoadScene(gameObject.scene.name);
        }
    }
}
