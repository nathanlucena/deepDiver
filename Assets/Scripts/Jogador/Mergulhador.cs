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

        // Voltando para cima pelo meio de um chão, ele não fica mais lento que isso até sair.
        private const float VelocidadeMinimaNoChao = 2f;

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

        // Chão que ele está atravessando: só a braçada e o mergulho que saem de um chão abrem outro.
        // Nulo, todos os chãos o seguram, e nada do que ele fizer no ar troca de andar.
        private PlataformaAndar travessia;
        private int sentidoDaTravessia;
        private bool travessiaInvertida;

        // Andar onde ele está de fato, mesmo antes de pousar. Muda ao terminar de passar por um chão.
        private int andarNoAr = 1;

        /// <summary>Dispara na braçada, no pulo do andar do topo e ao inverter uma descida.</summary>
        public event Action AoDarBracada;

        /// <summary>Dispara no mergulho e ao inverter uma subida.</summary>
        public event Action AoMergulhar;

        public EstadoMergulhador Estado => estado;

        /// <summary>Verdadeiro com os pés num chão. Fica falso já no passo da braçada ou do mergulho.</summary>
        public bool Apoiado { get; private set; }

        /// <summary>
        /// Último andar em que ele se apoiou. Durante a braçada e o mergulho continua sendo o de
        /// origem, até pousar no outro: assim os peixes não mudam de ideia no meio do caminho.
        /// Se ele inverter depois de passar pelo chão, já vale o andar novo, onde ele vai ficar.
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
            andarNoAr = AndarAtual;
            Nadar(sentido);
        }

        private void FixedUpdate()
        {
            // Aplicado a cada passo para o ajuste no Inspector valer com o jogo rodando.
            agua.AplicarEm(corpo);
            corpo.linearVelocityX = estado == EstadoMergulhador.Nadando ? sentido * VelocidadeCompensada() : 0f;
            SeguirTravessia();
            bool apoiado = EstaApoiado(out RaycastHit2D chao);
            if (apoiado)
            {
                AndarAtual = fase.AndarNaAltura(chao.point.y);
                andarNoAr = AndarAtual;
            }
            Apoiado = apoiado;
            AtenderPedido(apoiado, chao);
        }

        // Fecha o chão assim que ele sai por um dos lados. Roda também com ele morto.
        private void SeguirTravessia()
        {
            if (travessia == null)
            {
                return;
            }
            int lado = travessia.LadoDe(colisor);
            bool subindo = corpo.linearVelocityY > 0f;
            // Do lado de onde veio, a travessia só acabou se ele já não vai mais na direção do chão.
            bool desistiu = lado == -sentidoDaTravessia && subindo != sentidoDaTravessia > 0;
            if (lado == sentidoDaTravessia || desistiu)
            {
                FecharTravessia(lado);
            }
            else if (travessiaInvertida && sentidoDaTravessia > 0)
            {
                // Parar aqui o deixaria cair para o outro andar.
                corpo.linearVelocityY = Mathf.Max(corpo.linearVelocityY, VelocidadeMinimaNoChao);
            }
        }

        private void AbrirTravessia(PlataformaAndar plataforma, int sentidoVertical)
        {
            travessia = plataforma;
            sentidoDaTravessia = sentidoVertical;
            travessiaInvertida = false;
            travessia.AbrirPara(colisor);
        }

        private void FecharTravessia(int lado)
        {
            bool mudouDeAndar = lado == sentidoDaTravessia && !travessiaInvertida;
            if (mudouDeAndar)
            {
                andarNoAr -= sentidoDaTravessia;
            }
            travessia.FecharPara(colisor);
            travessia = null;
        }

        // O pedido vale só para o passo seguinte ao gesto.
        private void AtenderPedido(bool apoiado, RaycastHit2D chao)
        {
            Pedido atual = pedido;
            pedido = Pedido.Nenhum;
            if (!apoiado)
            {
                Inverter(atual);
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
            PlataformaAndar acima = AndarAtual == 1 ? null : ChaoDeCima();
            if (acima != null)
            {
                AbrirTravessia(acima, 1);
            }
            corpo.AddForceY(acima == null ? config.ImpulsoPuloNoTopo : config.ImpulsoBracada, ForceMode2D.Impulse);
            Apoiado = false;
            AoDarBracada?.Invoke();
        }

        private void DarMergulho(RaycastHit2D chao)
        {
            // O chão do fundo não tem PlataformaAndar, então no último andar nada acontece.
            if (chao.collider.TryGetComponent(out PlataformaAndar plataforma))
            {
                AbrirTravessia(plataforma, -1);
                corpo.AddForceY(-config.ImpulsoMergulho, ForceMode2D.Impulse);
                Apoiado = false;
                AoMergulhar?.Invoke();
            }
        }

        // Troca o sentido no ar. Ir para onde ele já vai não faz nada.
        private void Inverter(Pedido atual)
        {
            float velocidade = corpo.linearVelocityY;
            bool paraCima = atual == Pedido.Bracada && velocidade <= 0f;
            bool paraBaixo = atual == Pedido.Mergulho && velocidade >= 0f;
            if (!paraCima && !paraBaixo)
            {
                return;
            }
            if (travessia != null)
            {
                if (travessiaInvertida)
                {
                    // Ainda no meio do chão, voltando para o andar de origem.
                    return;
                }
                int lado = travessia.LadoDe(colisor);
                if (lado == 0)
                {
                    travessiaInvertida = true;
                    sentidoDaTravessia = -sentidoDaTravessia;
                }
                else
                {
                    FecharTravessia(lado);
                }
            }
            AndarAtual = andarNoAr;

            if (paraCima)
            {
                corpo.linearVelocityY = config.VelocidadeInversaoSubida;
                AoDarBracada?.Invoke();
            }
            else
            {
                corpo.linearVelocityY = -config.VelocidadeInversaoDescida;
                AoMergulhar?.Invoke();
            }
        }

        private PlataformaAndar ChaoDeCima()
        {
            int total = corpo.Cast(Vector2.up, filtroChao, batidas);
            PlataformaAndar maisPerto = null;
            float menor = float.PositiveInfinity;
            for (int i = 0; i < total; i++)
            {
                if (batidas[i].normal.y < 0f && batidas[i].distance < menor
                    && batidas[i].collider.TryGetComponent(out PlataformaAndar plataforma))
                {
                    menor = batidas[i].distance;
                    maisPerto = plataforma;
                }
            }
            return maisPerto;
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

        // Nadando, ele vira sem conferir a parede: se houver uma encostada, PararNaParede o para no
        // passo seguinte, já virado para ela.
        private void DeslizarParaOLado(int lado)
        {
            if (estado == EstadoMergulhador.Parado && TemParede(lado))
            {
                return;
            }
            Nadar(lado);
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
