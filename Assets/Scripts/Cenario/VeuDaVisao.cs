using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Escurece e turva a água a cada ciclo de 4 profundidades (DIVE-80), com dois véus da tela inteira presos à
    /// câmera: um escuro e, por cima, um turvo que tira contraste, no lugar de um desfoque (que custaria caro no
    /// celular e borraria o pixel). O HUD é um Canvas por cima de tudo e não muda. O que precisa ser visto em
    /// qualquer degrau sobe acima dos véus com o AcimaDoVeu.
    /// </summary>
    public class VeuDaVisao : MonoBehaviour
    {
        [SerializeField] private ConfigVisao config;
        [SerializeField] private ProfundidadeDaPartida profundidade;
        [SerializeField] private Camera cameraDoJogo;
        [SerializeField] private SpriteRenderer escuro;
        [SerializeField] private SpriteRenderer turvo;

        [Tooltip("Sobra além da tela, em unidades, para a borda nunca aparecer no balanço da câmera.")]
        [SerializeField, Min(0f)] private float sobra = 1f;

        private int degrau;
        private float escuridaoAgora;
        private float turvoAgora;
        private float escuridaoDe;
        private float turvoDe;
        private float inicioDaTroca = float.NegativeInfinity;

        /// <summary>Quanto a lanterna da loja tira da escuridão: 0,25, 0,5 ou 0,75 (DIVE-83).</summary>
        public float RedutorDaEscuridao { get; set; }

        /// <summary>Quanto a máscara da loja tira do turvo: 0,25, 0,5 ou 0,75 (DIVE-83).</summary>
        public float RedutorDoTurvo { get; set; }

        /// <summary>
        /// Quanto do brilho sobra debaixo dos véus agora, de 0 a 1. É para quem precisa ficar acima deles e escurecer
        /// junto (AcimaDoVeu). Sem véu na cena, 1.
        /// </summary>
        public static float Claridade { get; private set; } = 1f;

        /// <summary>O degrau de agora: o ciclo da profundidade, a partir de 0.</summary>
        public int Degrau => degrau;

        private void Awake()
        {
            // Um quadrado branco de 1 unidade: a escala dá o tamanho da tela e a cor dá o tom.
            Sprite branco = Sprite.Create(Texture2D.whiteTexture, new Rect(0f, 0f, 4f, 4f), new Vector2(0.5f, 0.5f), 4f);
            escuro.sprite = branco;
            turvo.sprite = branco;
        }

        private void OnEnable() => profundidade.AoMudar += Conferir;

        private void OnDisable()
        {
            profundidade.AoMudar -= Conferir;
            Claridade = 1f;
        }

        private void Start()
        {
            degrau = profundidade.Ciclo;
            escuridaoAgora = config.Escuridao(degrau, RedutorDaEscuridao);
            turvoAgora = config.Turvo(degrau, RedutorDoTurvo);
            Pintar();
        }

        private void Conferir()
        {
            if (profundidade.Ciclo == degrau)
            {
                return;
            }
            degrau = profundidade.Ciclo;
            escuridaoDe = escuridaoAgora;
            turvoDe = turvoAgora;
            inicioDaTroca = Time.time;
            Debug.Log($"[Visao] Degrau {degrau} na profundidade {profundidade.Profundidade}: escuridão " +
                      $"{config.Escuridao(degrau, RedutorDaEscuridao):P0}, turvo {config.Turvo(degrau, RedutorDoTurvo):P0}.");
        }

        private void LateUpdate()
        {
            // A troca anda no tempo do jogo: na escolha do baú, com o tempo parado, ela espera.
            float t = Mathf.Clamp01((Time.time - inicioDaTroca) / config.TempoDaTroca);
            float suave = t * t * (3f - 2f * t);
            escuridaoAgora = Mathf.Lerp(escuridaoDe, config.Escuridao(degrau, RedutorDaEscuridao), suave);
            turvoAgora = Mathf.Lerp(turvoDe, config.Turvo(degrau, RedutorDoTurvo), suave);
            Pintar();
        }

        private void Pintar()
        {
            float altura = cameraDoJogo.orthographicSize * 2f + sobra * 2f;
            float largura = cameraDoJogo.orthographicSize * 2f * cameraDoJogo.aspect + sobra * 2f;
            var escala = new Vector3(largura, altura, 1f);
            Pintar(escuro, config.CorDaEscuridao, ConfigVisao.OpacidadeEmLinear(escuridaoAgora), escala);
            Pintar(turvo, config.CorDoTurvo, turvoAgora, escala);
            Claridade = (1f - escuridaoAgora) * Mathf.Pow(1f - turvoAgora, 1f / 2.2f);
        }

        private static void Pintar(SpriteRenderer veu, Color cor, float opacidade, Vector3 escala)
        {
            veu.enabled = opacidade > 0.001f;
            cor.a = opacidade;
            veu.color = cor;
            veu.transform.localScale = escala;
        }
    }
}
