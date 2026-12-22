using System;
using System.Collections;
using System.Collections.Generic;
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
    /// morte do mergulhador: a descida é infinita. A cada cota de uma profundidade de baú, a fase vai RumoAoBau
    /// até o mergulhador abrir o baú, que guarda as pérolas, e depois volta ao Jogando. O estado Vencida e a
    /// tela de vitória ficam no projeto, mas nada chama a vitória.
    /// </summary>
    public class GerenciadorDaFase : MonoBehaviour
    {
        [SerializeField] private Fase fase;
        [SerializeField] private ProfundidadeDaPartida profundidade;
        [SerializeField] private Vida vidaDoMergulhador;

        [Tooltip("Só na fase sem tela de derrota: segundos entre a derrota e o recomeço. Com 0, a fase fica no fim.")]
        [SerializeField, Min(0f)] private float tempoParaRecomecar = 2f;

        /// <summary>
        /// Dispara quando a cota de uma profundidade de baú é cumprida, já no RumoAoBau. O jogo continua: quem
        /// ouve põe o baú na tela e chama o ChegarAoBau e o SairDoBau. Sem ninguém ouvindo, não há baú.
        /// </summary>
        public event Action AoPedirBau;

        /// <summary>
        /// Dispara quando o mergulhador abre o baú, com as pérolas já guardadas e a fase ainda no RumoAoBau.
        /// </summary>
        public event Action AoAbrirBau;

        /// <summary>
        /// Dispara na vitória, com o jogo já pausado e as pérolas guardadas. Na descida infinita, nada vence.
        /// </summary>
        public event Action AoVencer;

        /// <summary>
        /// Dispara quando o mergulhador morre, com as pérolas em risco já perdidas. O jogo continua: o mergulhador
        /// afunda e os peixes nadam. Quem decide o que vem depois é a tela de derrota.
        /// </summary>
        public event Action AoPerder;

        public EstadoDaFase Estado { get; private set; } = EstadoDaFase.Jogando;

        /// <summary>
        /// Pausa do jogador, por cima do estado: ela congela o Jogando, o Descendo ou o RumoAoBau e devolve o
        /// mesmo estado no Continuar. Com o tempo parado, nada na fase muda o estado enquanto ela dura.
        /// </summary>
        public bool Pausada { get; private set; }

        /// <summary>Só o jogo andando pausa: não na abertura, nem depois do fim, nem já pausado.</summary>
        public bool PodePausar => !Pausada && !Escolhendo && (Estado == EstadoDaFase.Jogando
                                                              || Estado == EstadoDaFase.Descendo
                                                              || Estado == EstadoDaFase.RumoAoBau);

        /// <summary>
        /// A escolha das cartas do baú, por cima do RumoAoBau: o tempo para e a pausa não abre até o TerminarEscolha.
        /// </summary>
        public bool Escolhendo { get; private set; }

        /// <summary>A profundidade cumprida que trouxe o baú da vez. 0 antes do primeiro.</summary>
        public int ProfundidadeDoBau { get; private set; }

        // Cotas de baú cumpridas fora do Jogando, à espera da volta a ele, com a profundidade de cada uma.
        private readonly Queue<int> bausPendentes = new Queue<int>();

        // A fase começa na hora, a menos que alguém chame o Esperar antes do Start.
        private void Awake() => MudarEstado(EstadoDaFase.Jogando);

        // O timeScale não volta sozinho: quem sai da fase com ela parada encontra o tempo andando.
        private void OnDestroy() => Time.timeScale = 1f;

        private void OnEnable()
        {
            vidaDoMergulhador.AoMorrer += Perder;
            profundidade.AoCumprirCota += ConferirBau;
        }

        private void OnDisable()
        {
            vidaDoMergulhador.AoMorrer -= Perder;
            profundidade.AoCumprirCota -= ConferirBau;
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
                VoltarAJogar();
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
                PedirBauGuardado();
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
                VoltarAJogar();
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
            bool parada = Pausada || Escolhendo || Estado == EstadoDaFase.Esperando || Estado == EstadoDaFase.Descendo
                          || Estado == EstadoDaFase.Vencida;
            Time.timeScale = parada ? 0f : 1f;
        }

        // A cota de uma profundidade de baú vira o baú, e não a vitória. A descida espera o baú ser aberto.
        // Cumprida fora do Jogando (no caminho de outro baú, por exemplo), ela fica guardada até a volta.
        private void ConferirBau(int cumprida)
        {
            if (!profundidade.TemBau(cumprida) || AoPedirBau == null)
            {
                return;
            }
            if (Estado == EstadoDaFase.Perdida || Estado == EstadoDaFase.Vencida)
            {
                return;
            }
            bausPendentes.Enqueue(cumprida);
            Debug.Log($"[Fase] Profundidade {cumprida} cumprida: o baú vai aparecer.");
            PedirBauGuardado();
        }

        // Só no Jogando o baú aparece. Chamado na cota e a cada volta ao Jogando.
        private void PedirBauGuardado()
        {
            if (Estado != EstadoDaFase.Jogando || Pausada || bausPendentes.Count == 0 || AoPedirBau == null)
            {
                return;
            }
            ProfundidadeDoBau = bausPendentes.Dequeue();
            MudarEstado(EstadoDaFase.RumoAoBau);
            AoPedirBau.Invoke();
        }

        // Toda volta ao Jogando passa por aqui, para o baú guardado aparecer antes de a descida começar.
        private void VoltarAJogar()
        {
            MudarEstado(EstadoDaFase.Jogando);
            PedirBauGuardado();
        }

        /// <summary>
        /// O mergulhador abriu o baú: as pérolas em risco vão para o total salvo. A fase continua RumoAoBau até o
        /// SairDoBau. Chamar de novo não guarda nada a mais.
        /// </summary>
        public void ChegarAoBau()
        {
            if (Estado == EstadoDaFase.RumoAoBau)
            {
                fase.Perolas.Guardar();
                Debug.Log($"[Fase] Baú aberto. Pérolas guardadas na partida: {fase.Perolas.GuardadasNaPartida}.");
                AoAbrirBau?.Invoke();
            }
        }

        /// <summary>
        /// Para o tempo para a escolha das cartas, com o baú já aberto. Devolve falso fora do RumoAoBau, na pausa ou
        /// com outra escolha aberta.
        /// </summary>
        public bool ComecarEscolha()
        {
            if (Estado != EstadoDaFase.RumoAoBau || Pausada || Escolhendo)
            {
                return false;
            }
            Escolhendo = true;
            AcertarTempo();
            return true;
        }

        /// <summary>A carta foi escolhida e a tela fechou: o tempo volta a andar, e o navio sai.</summary>
        public void TerminarEscolha()
        {
            if (Escolhendo)
            {
                Escolhendo = false;
                AcertarTempo();
            }
        }

        /// <summary>O navio já saiu: a partida volta ao Jogando, e a descida pedida pela cota acontece.</summary>
        public void SairDoBau()
        {
            if (Estado == EstadoDaFase.RumoAoBau)
            {
                VoltarAJogar();
            }
        }

        // Ninguém chama a vitória na descida infinita: ela fica para um modo com fim.
        private void Vencer()
        {
            Terminar(EstadoDaFase.Vencida);
            Debug.Log("[Fase] Vitória: o mergulhador chegou ao baú.");
            AoVencer?.Invoke();
        }

        private void Perder()
        {
            // Morrer a caminho do baú é derrota como outra qualquer, e na descida também: o TerminarDescida não
            // desfaz o Perdida. Depois da vitória, não conta mais.
            if (Estado != EstadoDaFase.Jogando && Estado != EstadoDaFase.RumoAoBau
                && Estado != EstadoDaFase.Descendo)
            {
                return;
            }
            bausPendentes.Clear();
            Escolhendo = false;
            // As em risco ficam de fora: só o que um baú guardou vai para o total.
            MudarEstado(EstadoDaFase.Perdida);
            fase.Perolas.Encerrar();
            Debug.Log($"[Fase] Derrota: o mergulhador morreu na profundidade {profundidade.Profundidade}.");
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
            fase.Perolas.Encerrar();
        }

        private IEnumerator Recomecar()
        {
            yield return new WaitForSeconds(tempoParaRecomecar);
            SceneManager.LoadScene(gameObject.scene.name);
        }
    }
}
