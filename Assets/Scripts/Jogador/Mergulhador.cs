using System;
using DeepDiver.Cenario;
using DeepDiver.Combate;
using DeepDiver.Entrada;
using UnityEngine;

namespace DeepDiver.Jogador
{
    public enum EstadoMergulhador
    {
        Parado,
        Nadando,
        Morto
    }

    /// <summary>
    /// Mergulhador que nada sozinho para os lados e responde aos gestos.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(Collider2D), typeof(Vida))]
    public class Mergulhador : MonoBehaviour
    {
        [SerializeField] private ConfigMergulhador config;
        [SerializeField] private ConfigAgua agua;
        [SerializeField] private InputGestos gestos;
        [SerializeField] private Fase fase;
        [SerializeField] private Arma arma;

        [Tooltip("Filho com os sprites. É espelhado para virar o mergulhador.")]
        [SerializeField] private Transform visual;

        [SerializeField] private LayerMask camadaParede;
        [SerializeField] private LayerMask camadaChao;

        // Folga da checagem de parede encostada e de chão sob os pés, em unidades.
        private const float FolgaContato = 0.05f;

        // Acima disso ele está subindo ou afundando, mesmo que passe rente a um chão.
        private const float VelocidadeApoiado = 0.1f;

        private enum Pedido
        {
            Nenhum,
            Bracada,
            Mergulho
        }

        private readonly RaycastHit2D[] batidas = new RaycastHit2D[4];
        private ContactFilter2D filtroParede;
        private ContactFilter2D filtroChao;
        private Rigidbody2D corpo;
        private Collider2D colisor;
        private Vida vida;
        private EstadoMergulhador estado = EstadoMergulhador.Parado;
        private int sentido = 1;
        private Pedido pedido = Pedido.Nenhum;

        /// <summary>Dispara na braçada, que sobe um andar, e no pulo do andar do topo.</summary>
        public event Action AoDarBracada;

        /// <summary>Dispara quando ele atravessa o chão para descer um andar.</summary>
        public event Action AoMergulhar;

        public EstadoMergulhador Estado => estado;

        /// <summary>Verdadeiro com os pés num chão. Fica falso já no passo da braçada ou do mergulho.</summary>
        public bool Apoiado { get; private set; }

        /// <summary>
        /// Último andar em que ele se apoiou. Durante a braçada e o mergulho continua sendo o de
        /// origem, até pousar no outro: assim os peixes não mudam de ideia no meio do caminho.
        /// </summary>
        public int AndarAtual { get; private set; } = 1;

        /// <summary>1 = virado para a direita, -1 = virado para a esquerda.</summary>
        public int Sentido => sentido;

        private void Awake()
        {
            corpo = GetComponent<Rigidbody2D>();
            colisor = GetComponent<Collider2D>();
            vida = GetComponent<Vida>();
            filtroParede = CriarFiltro(camadaParede);
            filtroChao = CriarFiltro(camadaChao);
        }

        private void OnEnable()
        {
            gestos.AoDeslizar += AoDeslizar;
            vida.AoMorrer += Morrer;
        }

        private void OnDisable()
        {
            gestos.AoDeslizar -= AoDeslizar;
            vida.AoMorrer -= Morrer;
        }

        private void Start()
        {
            AndarAtual = fase.AndarNaAltura(corpo.position.y);
            Nadar(sentido);
        }

        private void FixedUpdate()
        {
            // Aplicado a cada passo para o ajuste no Inspector valer com o jogo rodando.
            agua.AplicarEm(corpo);
            corpo.linearVelocityX = estado == EstadoMergulhador.Nadando ? sentido * VelocidadeCompensada() : 0f;
            bool apoiado = EstaApoiado(out RaycastHit2D chao);
            if (apoiado)
            {
                AndarAtual = fase.AndarNaAltura(chao.point.y);
            }
            Apoiado = apoiado;
            AtenderPedido(apoiado, chao);
        }

        // O pedido vale só para o passo seguinte ao gesto: no ar ele é descartado.
        private void AtenderPedido(bool apoiado, RaycastHit2D chao)
        {
            Pedido atual = pedido;
            pedido = Pedido.Nenhum;
            if (!apoiado)
            {
                return;
            }

            switch (atual)
            {
                case Pedido.Bracada:
                    DarBracada();
                    break;
                case Pedido.Mergulho:
                    DarMergulho(chao);
                    break;
            }
        }

        private void DarBracada()
        {
            // No andar do topo não há para onde subir: vira um pulo que volta para o mesmo chão.
            bool noTopo = AndarAtual == 1;
            corpo.AddForceY(noTopo ? config.ImpulsoPuloNoTopo : config.ImpulsoBracada, ForceMode2D.Impulse);
            Apoiado = false;
            AoDarBracada?.Invoke();
        }

        private void DarMergulho(RaycastHit2D chao)
        {
            // O chão do fundo não tem PlataformaAndar, então no último andar nada acontece.
            if (chao.collider.TryGetComponent(out PlataformaAndar plataforma))
            {
                plataforma.DesligarPara(colisor, config.TempoChaoDesligado);
                corpo.AddForceY(-config.ImpulsoMergulho, ForceMode2D.Impulse);
                Apoiado = false;
                AoMergulhar?.Invoke();
            }
        }

        private bool EstaApoiado(out RaycastHit2D chao)
        {
            chao = default;
            if (Mathf.Abs(corpo.linearVelocityY) > VelocidadeApoiado)
            {
                return false;
            }
            int total = corpo.Cast(Vector2.down, filtroChao, batidas, FolgaContato);
            for (int i = 0; i < total; i++)
            {
                // Distância 0 é estar dentro do colisor, atravessando a plataforma.
                if (batidas[i].distance > 0f && batidas[i].normal.y > 0.5f)
                {
                    chao = batidas[i];
                    return true;
                }
            }
            return false;
        }

        private void OnCollisionEnter2D(Collision2D colisao) => PararNaParede(colisao);

        /// <summary>
        /// A física divide a velocidade por (1 + dt * resistência) em cada passo. Compensar antes
        /// faz o nado ter a velocidade exata da config, qualquer que seja a resistência da água.
        /// </summary>
        private float VelocidadeCompensada()
        {
            return config.VelocidadeNado * (1f + Time.fixedDeltaTime * corpo.linearDamping);
        }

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

        // Morto, ele só afunda até o chão: guarda a arma, esquece o que foi pedido e ignora os gestos.
        private void Morrer()
        {
            MudarEstado(EstadoMergulhador.Morto);
            pedido = Pedido.Nenhum;
            arma.enabled = false;
        }

        private void AoDeslizar(Direcao direcao)
        {
            if (estado == EstadoMergulhador.Morto)
            {
                return;
            }
            switch (direcao)
            {
                case Direcao.Esquerda:
                    DeslizarParaOLado(-1);
                    break;
                case Direcao.Direita:
                    DeslizarParaOLado(1);
                    break;
                case Direcao.Cima:
                    pedido = Pedido.Bracada;
                    break;
                case Direcao.Baixo:
                    pedido = Pedido.Mergulho;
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
            arma.Virar(lado);
            MudarEstado(EstadoMergulhador.Nadando);
        }

        private void MudarEstado(EstadoMergulhador novo)
        {
            estado = novo;
        }
    }
}
