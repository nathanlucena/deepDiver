using DeepDiver.Cenario;
using DeepDiver.Combate;
using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Audio
{
    /// <summary>
    /// Toca os sons da fase. Escuta os eventos do jogo, e cada som também tem um método público.
    /// O áudio da Unity não para com o Time.timeScale, então a vitória toca com o jogo pausado.
    /// </summary>
    public class GerenciadorDeAudio : MonoBehaviour
    {
        // O primeiro quadro depois de carregar a cena é longo e pularia a subida do volume.
        private const float MaiorQuadro = 0.1f;

        [SerializeField] private ConfigAudio config;

        [Header("Quem faz barulho")]
        [SerializeField] private Mergulhador mergulhador;
        [SerializeField] private Vida vidaDoMergulhador;
        [SerializeField] private Arma arma;
        [SerializeField] private GerenciadorDaFase gerenciadorDaFase;
        [SerializeField] private Fase fase;

        [Header("Efeitos")]
        [SerializeField] private AudioSource saidaDosEfeitos;
        [SerializeField] private AudioClip bracada;
        [SerializeField] private AudioClip mergulho;
        [SerializeField] private AudioClip ataque;
        [SerializeField] private AudioClip acerto;
        [SerializeField] private AudioClip dano;
        [SerializeField] private AudioClip perola;
        [SerializeField] private AudioClip vitoria;
        [SerializeField] private AudioClip derrota;

        [Header("Ambiente")]
        [SerializeField] private AudioSource saidaDoAmbiente;
        [SerializeField] private AudioClip ambiente;

        private void OnEnable()
        {
            mergulhador.AoDarBracada += TocarBracada;
            mergulhador.AoMergulhar += TocarMergulho;
            arma.AoAcertar += TocarGolpeCerteiro;
            vidaDoMergulhador.AoReceberDano += TocarDano;
            fase.Perolas.AoColetar += TocarPerola;
            gerenciadorDaFase.AoVencer += TocarVitoria;
            gerenciadorDaFase.AoPerder += TocarDerrota;
            TocarAmbiente();
        }

        private void OnDisable()
        {
            mergulhador.AoDarBracada -= TocarBracada;
            mergulhador.AoMergulhar -= TocarMergulho;
            arma.AoAcertar -= TocarGolpeCerteiro;
            vidaDoMergulhador.AoReceberDano -= TocarDano;
            fase.Perolas.AoColetar -= TocarPerola;
            gerenciadorDaFase.AoVencer -= TocarVitoria;
            gerenciadorDaFase.AoPerder -= TocarDerrota;
        }

        // Este objeto morre com a cena: ao recomeçar há sempre um ambiente só, que volta do silêncio.
        // Na derrota ele some antes, para o recarregamento não cortar o som no meio.
        private void Update()
        {
            float alvo = gerenciadorDaFase.Estado == EstadoDaFase.Perdida ? 0f : config.VolumeDoAmbiente;
            float passo = Mathf.Min(Time.unscaledDeltaTime, MaiorQuadro) / config.TempoDeTransicao;
            saidaDoAmbiente.volume = Mathf.MoveTowards(saidaDoAmbiente.volume, alvo, passo);
        }

        /// <summary>Começa o som de água, do silêncio e sem parar.</summary>
        public void TocarAmbiente()
        {
            saidaDoAmbiente.clip = ambiente;
            saidaDoAmbiente.loop = true;
            saidaDoAmbiente.volume = 0f;
            saidaDoAmbiente.Play();
        }

        public void TocarBracada() => Tocar(bracada);
        public void TocarMergulho() => Tocar(mergulho);
        public void TocarAtaque() => Tocar(ataque, config.VolumeDoGolpe);
        public void TocarAcerto() => Tocar(acerto);
        public void TocarDano() => Tocar(dano);
        public void TocarPerola() => Tocar(perola);
        public void TocarVitoria() => Tocar(vitoria);
        public void TocarDerrota() => Tocar(derrota);

        // A faca está sempre ativa e não há comando de ataque: um som de golpe sem alvo tocaria sem
        // parar. Por isso o golpe de ar só soa quando acerta, baixo, por baixo do som de acerto.
        private void TocarGolpeCerteiro()
        {
            TocarAtaque();
            TocarAcerto();
        }

        private void Tocar(AudioClip som, float volume = 1f)
        {
            saidaDosEfeitos.PlayOneShot(som, volume * config.VolumeDosEfeitos);
        }
    }
}
