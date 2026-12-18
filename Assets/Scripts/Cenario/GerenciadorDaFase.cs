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

        /// <summary>O cenário está subindo um andar, com o jogo parado.</summary>
        Descendo,

        RumoAoBau,
        Vencida,
        Perdida
    }

    /// <summary>
    /// Decide quando a fase começa, anda e termina. Cada fase termina uma vez só, e a partida só termina pela
    /// morte do mergulhador: a descida é infinita. O estado Vencida e a tela de vitória ficam no projeto, mas
    /// nada chama a vitória.
    /// </summary>
    public class GerenciadorDaFase : MonoBehaviour
    {
        [SerializeField] private Fase fase;
        [SerializeField] private Vida vidaDoMergulhador;

        [Tooltip("Só na fase sem tela de derrota: segundos entre a derrota e o recomeço. Com 0, a fase fica no fim.")]
        [SerializeField, Min(0f)] private float tempoParaRecomecar = 2f;

        /// <summary>
        /// Dispara quando o último peixe da fase morre, sem nenhum em aviso nem por nascer. O jogo continua: a
        /// fase só é vencida no ChegarAoBau. Fase sem ninguém ouvindo este evento vence aqui mesmo.
        /// </summary>
        public event Action AoUltimoPeixe;

        /// <summary>
        /// Dispara quando o mergulhador chega ao baú, com o jogo já pausado e as pérolas guardadas.
        /// </summary>
        public event Action AoVencer;

        /// <summary>
        /// Dispara quando o mergulhador morre, com as pérolas guardadas. O jogo continua: o mergulhador afunda e os
        /// peixes nadam. Quem decide o que vem depois é a tela de derrota.
        /// </summary>
        public event Action AoPerder;

        public EstadoDaFase Estado { get; private set; } = EstadoDaFase.Jogando;

        /// <summary>
        /// Pausa do jogador, por cima do estado: ela congela o Jogando, o Descendo ou o RumoAoBau e devolve o
        /// mesmo estado no Continuar. Com o tempo parado, nada na fase muda o estado enquanto ela dura.
        /// </summary>
        public bool Pausada { get; private set; }

        /// <summary>Só o jogo andando pausa: não na abertura, nem depois do fim, nem já pausado.</summary>
        public bool PodePausar => !Pausada && (Estado == EstadoDaFase.Jogando || Estado == EstadoDaFase.Descendo
                                               || Estado == EstadoDaFase.RumoAoBau);

        // A fase começa na hora, a menos que alguém chame o Esperar antes do Start.
        private void Awake() => MudarEstado(EstadoDaFase.Jogando);

        // O timeScale não volta sozinho: quem sai da fase com ela parada encontra o tempo andando.
        private void OnDestroy() => Time.timeScale = 1f;

        private void OnEnable() => vidaDoMergulhador.AoMorrer += Perder;

        private void OnDisable() => vidaDoMergulhador.AoMorrer -= Perder;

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

        /// <summary>Congela a fase. Devolve falso se ela não pode pausar agora.</summary>
        public bool Pausar()
        {
            if (!PodePausar)
            {
                return false;
            }
            Pausada = true;
            AcertarTempo();
            return true;
        }

        /// <summary>Solta a fase pausada, no estado em que ela estava.</summary>
        public void Continuar()
        {
            if (Pausada)
            {
                Pausada = false;
                AcertarTempo();
            }
        }

        /// <summary>Para o jogo enquanto o cenário sobe um andar. Devolve falso fora do Jogando.</summary>
        public bool ComecarDescida()
        {
            if (Estado != EstadoDaFase.Jogando)
            {
                return false;
            }
            MudarEstado(EstadoDaFase.Descendo);
            return true;
        }

        /// <summary>O cenário terminou de subir: o jogo volta a andar.</summary>
        public void TerminarDescida()
        {
            if (Estado == EstadoDaFase.Descendo)
            {
                MudarEstado(EstadoDaFase.Jogando);
            }
        }

        private void MudarEstado(EstadoDaFase novo)
        {
            Estado = novo;
            AcertarTempo();
        }

        // Só aqui se decide se o tempo do jogo anda. Com ele parado, nada nada, nasce, ataca ou conta, e os
        // gestos não valem. No RumoAoBau o tempo anda: o mergulhador ainda nada até o baú. No Descendo, não: o
        // cenário sobe no relógio de verdade, com todos parados.
        private void AcertarTempo()
        {
            bool parada = Pausada || Estado == EstadoDaFase.Esperando || Estado == EstadoDaFase.Descendo
                          || Estado == EstadoDaFase.Vencida;
            Time.timeScale = parada ? 0f : 1f;
        }

        /// <summary>O mergulhador chegou ao baú. Só vale depois do último peixe, e uma vez só.</summary>
        public void ChegarAoBau()
        {
            if (Estado == EstadoDaFase.RumoAoBau)
            {
                Vencer();
            }
        }

        private void Vencer()
        {
            Terminar(EstadoDaFase.Vencida);
            Debug.Log("[Fase] Vitória: o mergulhador chegou ao baú.");
            AoVencer?.Invoke();
        }

        private void Perder()
        {
            // Morrer a caminho do baú é derrota como outra qualquer. Depois da vitória, não conta mais.
            if (Estado != EstadoDaFase.Jogando && Estado != EstadoDaFase.RumoAoBau)
            {
                return;
            }
            Terminar(EstadoDaFase.Perdida);
            Debug.Log("[Fase] Derrota: o mergulhador morreu.");
            AoPerder?.Invoke();
            if (tempoParaRecomecar > 0f)
            {
                StartCoroutine(Recomecar());
            }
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
