using DeepDiver.Cenario;
using UnityEngine;

namespace DeepDiver.Jogador
{
    /// <summary>
    /// Avisa no próprio mergulhador que o oxigênio está acabando: com a Respiracao em alerta, o corpo fica azul,
    /// num pulso lento, e solta bolhinhas pela cabeça. Some quando o alerta passa, na morte e no fim da partida.
    /// O azul é uma mistura feita pelo shader do corpo, que não toca na cor nem no liga e desliga do desenho: o
    /// piscar da Vida acontece por cima, e serve qualquer sprite. A faca é outro desenho e não muda.
    /// </summary>
    public class AvisoDeFaltaDeAr : MonoBehaviour
    {
        private static readonly int CorDaMistura = Shader.PropertyToID("_CorDaMistura");
        private static readonly int ForcaDaMistura = Shader.PropertyToID("_ForcaDaMistura");

        [Tooltip("Da cena: diz quando o oxigênio está em alerta. O limite fica na ConfigRespiracao.")]
        [SerializeField] private Respiracao respiracao;

        [Tooltip("Da cena: diz quando a partida acabou.")]
        [SerializeField] private GerenciadorDaFase gerenciador;

        [Tooltip("Desenho do corpo, com o material Mergulhador.")]
        [SerializeField] private SpriteRenderer corpo;

        [Tooltip("Bolhinhas que sobem da cabeça durante o aviso.")]
        [SerializeField] private ParticleSystem bolhinhas;

        [Header("Azul")]
        [SerializeField] private Color cor = new Color32(0x2F, 0xA0, 0xFF, 255);

        [Tooltip("Quanto da cor entra no desenho no momento mais fraco do pulso.")]
        [SerializeField, Range(0f, 1f)] private float forcaMinima = 0.45f;

        [Tooltip("Quanto da cor entra no desenho no momento mais forte do pulso.")]
        [SerializeField, Range(0f, 1f)] private float forcaMaxima = 0.75f;

        [Tooltip("Segundos de um pulso completo, no tempo do jogo.")]
        [SerializeField, Min(0.1f)] private float tempoDoPulso = 1.2f;

        private MaterialPropertyBlock propriedades;
        private float comecouEm;

        /// <summary>Verdadeiro enquanto o aviso está na tela.</summary>
        public bool Avisando { get; private set; }

        private void Awake()
        {
            propriedades = new MaterialPropertyBlock();
        }

        private void Start()
        {
            if (respiracao == null || gerenciador == null)
            {
                Debug.LogWarning("[DeepDiver] O aviso de falta de ar está sem a Respiracao ou o GerenciadorDaFase: " +
                                 "rode DeepDiver > Cena > Ligar aviso de falta de ar.", this);
                enabled = false;
            }
        }

        private void OnDisable()
        {
            if (Avisando)
            {
                Mudar(false);
            }
        }

        private void LateUpdate()
        {
            // Na morte a fase vai para Perdida.
            bool acabou = gerenciador.Estado == EstadoDaFase.Perdida || gerenciador.Estado == EstadoDaFase.Vencida;
            bool avisar = respiracao.EmAlerta && !acabou;
            if (avisar != Avisando)
            {
                Mudar(avisar);
            }
            if (Avisando)
            {
                // Começa no mais fraco, vai ao mais forte e volta.
                float onda = 0.5f - 0.5f * Mathf.Cos((Time.time - comecouEm) / tempoDoPulso * 2f * Mathf.PI);
                Pintar(Mathf.Lerp(forcaMinima, forcaMaxima, onda));
            }
        }

        private void Mudar(bool avisar)
        {
            Avisando = avisar;
            if (avisar)
            {
                comecouEm = Time.time;
                bolhinhas.Play();
                return;
            }
            Pintar(0f);
            // As que já saíram terminam de subir.
            bolhinhas.Stop(true, ParticleSystemStopBehavior.StopEmitting);
        }

        private void Pintar(float forca)
        {
            corpo.GetPropertyBlock(propriedades);
            propriedades.SetColor(CorDaMistura, cor);
            propriedades.SetFloat(ForcaDaMistura, forca);
            corpo.SetPropertyBlock(propriedades);
        }
    }
}
