using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Bolha grande que sobe devagar no espaço de um andar e estoura perto do piso de cima, ou depois de um
    /// tempo. O mergulhador que encosta nela recupera oxigênio, e ela estoura também. Segue
    /// o tempo do jogo: na pausa e na descida, espera.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(CircleCollider2D))]
    public class BolhaDeOxigenio : MonoBehaviour
    {
        [SerializeField] private ConfigRespiracao config;
        [SerializeField] private SpriteRenderer desenho;

        [Tooltip("A animação do estouro, no objeto do desenho. Toca ao ser pega e ao acabar o tempo.")]
        [SerializeField] private QuadrosUmaVez estouro;

        private Rigidbody2D corpo;
        private CircleCollider2D colisor;
        private Respiracao respiracao;
        private float nasceuEm;
        private float estouraEm;

        /// <summary>Raio do colisor. Funciona também no prefab.</summary>
        public float Raio => GetComponent<CircleCollider2D>().radius;

        /// <summary>
        /// Já venceu ou foi pega. O objeto ainda existe enquanto estoura: quem procura bolhas deve pular esta.
        /// </summary>
        public bool Acabou { get; private set; }

        private void Awake()
        {
            corpo = GetComponent<Rigidbody2D>();
            colisor = GetComponent<CircleCollider2D>();
        }

        /// <summary>Chame logo depois de instanciar.</summary>
        /// <param name="teto">Altura, no mundo, que ela não passa: a base do piso de cima.</param>
        public void Nascer(Respiracao quemRespira, float teto)
        {
            respiracao = quemRespira;
            float subida = Mathf.Max(0f, teto - colisor.radius - transform.position.y);
            nasceuEm = Time.time;
            estouraEm = nasceuEm + Mathf.Min(config.TempoDaBolha, subida / config.VelocidadeDaBolha);
            MudarOpacidade();
        }

        private void Update() => MudarOpacidade();

        private void FixedUpdate()
        {
            if (Time.time >= estouraEm)
            {
                Estourar();
                return;
            }
            corpo.MovePosition(corpo.position + Vector2.up * (config.VelocidadeDaBolha * Time.fixedDeltaTime));
        }

        private void OnTriggerEnter2D(Collider2D outro)
        {
            if (enabled && outro.TryGetComponent(out Mergulhador _) && respiracao.Repor(config.ValorDaBolha))
            {
                Estourar();
            }
        }

        // Desligada, ela para onde está e não repõe duas vezes. O objeto se apaga no fim da animação.
        private void Estourar()
        {
            Acabou = true;
            Retirar();
            // Pega ainda aparecendo, ela estouraria meio transparente.
            PorOpacidade(1f);
            estouro.AoTerminar += Apagar;
            estouro.Tocar();
        }

        private void Apagar() => Destroy(gameObject);

        /// <summary>
        /// Tira a bolha do jogo, sem repor nada: ela para e não pode mais ser pega. Quem chamou a apaga, na hora
        /// que quiser.
        /// </summary>
        public void Retirar()
        {
            colisor.enabled = false;
            enabled = false;
        }

        // Aparece aos poucos. É só visual: ela já pode ser pega.
        private void MudarOpacidade()
        {
            PorOpacidade(Mathf.Clamp01((Time.time - nasceuEm) / config.TempoParaSurgirDaBolha));
        }

        private void PorOpacidade(float opacidade)
        {
            Color cor = desenho.color;
            cor.a = opacidade;
            desenho.color = cor;
        }
    }
}
