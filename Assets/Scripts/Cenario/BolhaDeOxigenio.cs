using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Bolha grande que sobe devagar no espaço de um andar e some perto do piso de cima, ou depois de um tempo. O
    /// mergulhador que encosta nela recupera oxigênio. Segue o tempo do jogo: na pausa e na descida, espera.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(CircleCollider2D))]
    public class BolhaDeOxigenio : MonoBehaviour
    {
        [SerializeField] private ConfigRespiracao config;
        [SerializeField] private SpriteRenderer desenho;

        private Rigidbody2D corpo;
        private CircleCollider2D colisor;
        private Respiracao respiracao;
        private float nasceuEm;
        private float someEm;

        /// <summary>Raio do colisor. Funciona também no prefab.</summary>
        public float Raio => GetComponent<CircleCollider2D>().radius;

        /// <summary>
        /// Já venceu ou foi pega. O objeto ainda existe até o fim do quadro: quem procura bolhas deve pular esta.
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
            someEm = nasceuEm + Mathf.Min(config.TempoDaBolha, subida / config.VelocidadeDaBolha);
            MudarOpacidade();
        }

        private void Update() => MudarOpacidade();

        private void FixedUpdate()
        {
            if (Time.time >= someEm)
            {
                Acabar();
                return;
            }
            corpo.MovePosition(corpo.position + Vector2.up * (config.VelocidadeDaBolha * Time.fixedDeltaTime));
        }

        private void OnTriggerEnter2D(Collider2D outro)
        {
            if (enabled && outro.TryGetComponent(out Mergulhador _) && respiracao.Repor(config.ValorDaBolha))
            {
                Acabar();
            }
        }

        // O Destroy só vale no fim do quadro: desligada, ela não repõe duas vezes.
        private void Acabar()
        {
            Acabou = true;
            Retirar();
            Destroy(gameObject);
        }

        /// <summary>
        /// Tira a bolha do jogo, sem repor nada: ela para e não pode mais ser pega. Quem chamou a apaga, na hora
        /// que quiser.
        /// </summary>
        public void Retirar()
        {
            colisor.enabled = false;
            enabled = false;
        }

        // Aparece e some aos poucos. É só visual: ela já pode ser pega, e ainda pode até o fim.
        private void MudarOpacidade()
        {
            float parte = Mathf.Min(Time.time - nasceuEm, someEm - Time.time) / config.TempoParaSurgirDaBolha;
            Color cor = desenho.color;
            cor.a = Mathf.Clamp01(parte);
            desenho.color = cor;
        }
    }
}
