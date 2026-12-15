using DeepDiver.Entrada;
using UnityEngine;

namespace DeepDiver.Jogador
{
    public enum EstadoMergulhador
    {
        Parado,
        Nadando
    }

    /// <summary>
    /// Mergulhador que nada sozinho para os lados e responde aos gestos.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D))]
    public class Mergulhador : MonoBehaviour
    {
        [SerializeField] private ConfigMergulhador config;
        [SerializeField] private InputGestos gestos;

        [Tooltip("Filho com os sprites. É espelhado para virar o mergulhador.")]
        [SerializeField] private Transform visual;

        [SerializeField] private LayerMask camadaParede;

        // Folga da checagem de parede encostada, em unidades.
        private const float FolgaContato = 0.05f;

        private readonly RaycastHit2D[] batidas = new RaycastHit2D[4];
        private ContactFilter2D filtroParede;
        private Rigidbody2D corpo;
        private EstadoMergulhador estado = EstadoMergulhador.Parado;
        private int sentido = 1;

        public EstadoMergulhador Estado => estado;

        /// <summary>1 = virado para a direita, -1 = virado para a esquerda.</summary>
        public int Sentido => sentido;

        private void Awake()
        {
            corpo = GetComponent<Rigidbody2D>();
            filtroParede = CriarFiltro(camadaParede);
        }

        private void OnEnable()
        {
            gestos.AoDeslizar += AoDeslizar;
        }

        private void OnDisable()
        {
            gestos.AoDeslizar -= AoDeslizar;
        }

        private void Start()
        {
            Nadar(sentido);
        }

        private void FixedUpdate()
        {
            corpo.linearVelocityX = estado == EstadoMergulhador.Nadando ? sentido * config.VelocidadeNado : 0f;
        }

        private void OnCollisionEnter2D(Collision2D colisao) => PararNaParede(colisao);

        // O Stay cobre quem volta a nadar sem ter desencostado da parede.
        private void OnCollisionStay2D(Collision2D colisao) => PararNaParede(colisao);

        private void PararNaParede(Collision2D colisao)
        {
            bool ehParede = (camadaParede & (1 << colisao.gameObject.layer)) != 0;
            // A normal aponta para fora da parede: contra o sentido do nado, é batida de frente.
            if (ehParede && estado == EstadoMergulhador.Nadando && colisao.GetContact(0).normal.x * sentido < -0.5f)
            {
                MudarEstado(EstadoMergulhador.Parado);
            }
        }

        private void AoDeslizar(Direcao direcao)
        {
            switch (direcao)
            {
                case Direcao.Esquerda:
                    DeslizarParaOLado(-1);
                    break;
                case Direcao.Direita:
                    DeslizarParaOLado(1);
                    break;
            }
        }

        private void DeslizarParaOLado(int lado)
        {
            if (estado == EstadoMergulhador.Parado)
            {
                if (!TemParede(lado))
                {
                    Nadar(lado);
                }
            }
            else if (lado != sentido)
            {
                MudarEstado(EstadoMergulhador.Parado);
            }
        }

        private bool TemParede(int lado)
        {
            return corpo.Cast(new Vector2(lado, 0f), filtroParede, batidas, FolgaContato) > 0;
        }

        private static ContactFilter2D CriarFiltro(LayerMask camada)
        {
            var filtro = new ContactFilter2D { useTriggers = false };
            filtro.SetLayerMask(camada);
            return filtro;
        }

        private void Nadar(int lado)
        {
            sentido = lado;
            visual.localScale = new Vector3(lado, 1f, 1f);
            MudarEstado(EstadoMergulhador.Nadando);
        }

        private void MudarEstado(EstadoMergulhador novo)
        {
            estado = novo;
        }
    }
}
