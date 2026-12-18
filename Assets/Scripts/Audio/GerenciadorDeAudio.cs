using DeepDiver.Cenario;
using DeepDiver.Combate;
using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Audio
{
    /// <summary>
    /// Diz quais sons tocam na fase e quando. Quem toca é a SaidaDeSom. Escuta os eventos do jogo, e cada som
    /// também tem um método público.
    /// O áudio da Unity não para com o Time.timeScale, então a vitória toca com o jogo pausado.
    /// </summary>
    public class GerenciadorDeAudio : MonoBehaviour
    {
        [SerializeField] private ConfigAudio config;
        [SerializeField] private SaidaDeSom saida;

        [Header("Quem faz barulho")]
        [SerializeField] private Mergulhador mergulhador;
        [SerializeField] private Vida vidaDoMergulhador;
        [SerializeField] private Arma arma;
        [SerializeField] private GerenciadorDaFase gerenciadorDaFase;
        [SerializeField] private Fase fase;

        [Header("Efeitos")]
        [SerializeField] private AudioClip bracada;
        [SerializeField] private AudioClip mergulho;
        [SerializeField] private AudioClip ataque;
        [SerializeField] private AudioClip acerto;
        [SerializeField] private AudioClip dano;
        [SerializeField] private AudioClip perola;
        [SerializeField] private AudioClip vitoria;
        [SerializeField] private AudioClip derrota;

        private void OnEnable()
        {
            mergulhador.AoDarBracada += TocarBracada;
            mergulhador.AoMergulhar += TocarMergulho;
            arma.AoAcertar += TocarGolpeCerteiro;
            vidaDoMergulhador.AoReceberDano += TocarDano;
            fase.Perolas.AoColetar += TocarPerola;
            gerenciadorDaFase.AoVencer += TocarVitoria;
            gerenciadorDaFase.AoPerder += EncerrarComDerrota;
        }

        private void OnDisable()
        {
            mergulhador.AoDarBracada -= TocarBracada;
            mergulhador.AoMergulhar -= TocarMergulho;
            arma.AoAcertar -= TocarGolpeCerteiro;
            vidaDoMergulhador.AoReceberDano -= TocarDano;
            fase.Perolas.AoColetar -= TocarPerola;
            gerenciadorDaFase.AoVencer -= TocarVitoria;
            gerenciadorDaFase.AoPerder -= EncerrarComDerrota;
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

        // O ambiente some antes de a fase recomeçar, para o recarregamento não cortar o som no meio.
        private void EncerrarComDerrota()
        {
            TocarDerrota();
            saida.CalarAmbiente();
        }

        private void Tocar(AudioClip som, float volume = 1f) => saida.Tocar(som, volume);
    }
}
