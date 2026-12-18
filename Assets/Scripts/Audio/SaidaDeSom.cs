using UnityEngine;

namespace DeepDiver.Audio
{
    /// <summary>
    /// Por onde sai todo som do jogo, na praia e na fase: os efeitos e o som de água ao fundo, cada um no
    /// volume que o jogador escolheu. Só este componente conhece as chaves dos volumes.
    /// </summary>
    public class SaidaDeSom : MonoBehaviour
    {
        private const string ChaveDosEfeitos = "DeepDiver.VolumeDosEfeitos";
        private const string ChaveDoAmbiente = "DeepDiver.VolumeDoAmbiente";

        // O primeiro quadro depois de carregar a cena é longo e pularia a subida do volume.
        private const float MaiorQuadro = 0.1f;

        [SerializeField] private ConfigAudio config;
        [SerializeField] private AudioSource saidaDosEfeitos;
        [SerializeField] private AudioSource saidaDoAmbiente;
        [SerializeField] private AudioClip ambiente;

        // Quanto do volume escolhido o ambiente já alcançou, de 0 a 1.
        private float subida;
        private bool calado;
        private bool abafado;
        // Segundos da mudança de volume em andamento, do silêncio ao volume todo.
        private float tempoDaMudanca;

        public VolumeEscolhido VolumeDosEfeitos { get; private set; }
        public VolumeEscolhido VolumeDoAmbiente { get; private set; }

        private void Awake()
        {
            VolumeDosEfeitos = new VolumeEscolhido(ChaveDosEfeitos, () => config.VolumeDosEfeitos);
            VolumeDoAmbiente = new VolumeEscolhido(ChaveDoAmbiente, () => config.VolumeDoAmbiente);
        }

        // Este objeto morre com a cena: em cada cena há sempre um ambiente só, que volta do silêncio.
        private void OnEnable()
        {
            calado = false;
            abafado = false;
            tempoDaMudanca = config.TempoDeTransicao;
            subida = 0f;
            saidaDoAmbiente.clip = ambiente;
            saidaDoAmbiente.loop = true;
            saidaDoAmbiente.volume = 0f;
            saidaDoAmbiente.Play();
        }

        private void Update()
        {
            float alvo = calado ? 0f : abafado ? config.AmbienteNaPausa : 1f;
            float passo = Mathf.Min(Time.unscaledDeltaTime, MaiorQuadro) / tempoDaMudanca;
            subida = Mathf.MoveTowards(subida, alvo, passo);
            saidaDoAmbiente.volume = subida * VolumeDoAmbiente.Valor;
        }

        /// <summary>Toca um efeito. O volume é em relação aos outros efeitos.</summary>
        public void Tocar(AudioClip som, float volume = 1f)
        {
            saidaDosEfeitos.PlayOneShot(som, volume * VolumeDosEfeitos.Valor);
        }

        /// <summary>
        /// Leva o ambiente ao silêncio, para a troca de cena não cortar o som no meio. Sem o tempo, usa o da subida.
        /// </summary>
        public void CalarAmbiente(float? segundos = null)
        {
            calado = true;
            tempoDaMudanca = Mathf.Max(segundos ?? config.TempoDeTransicao, 0.01f);
        }

        /// <summary>
        /// Na pausa: os efeitos param onde estão e o som de água baixa, sem sumir. Com falso, tudo volta.
        /// </summary>
        public void Abafar(bool abafar)
        {
            if (abafar == abafado)
            {
                return;
            }
            abafado = abafar;
            tempoDaMudanca = config.TempoParaAbafar;
            if (abafar)
            {
                saidaDosEfeitos.Pause();
            }
            else
            {
                saidaDosEfeitos.UnPause();
            }
        }
    }
}
