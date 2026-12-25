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

        // Suaviza a virada no alto da subida: ele freia e volta a acelerar com esta aceleração.
        private const float AceleracaoNaVirada = 40f;
        private const float VelocidadeNaVirada = 1f;

        // Morto, ele afunda a esta parte da velocidade vertical.
        private const float RitmoMorto = 0.5f;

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

        // 1 = subindo, -1 = descendo, 0 = apoiado num chão.
        private int sentidoVertical;

        // Altura dos pés em que a subida vira descida. Infinito quando a descida não veio de um alto.
        private float alturaDaVirada = float.PositiveInfinity;

        // Chão que ele está atravessando. Nulo, todos os chãos o seguram.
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
        /// Se ele inverter depois de passar por um chão, já vale o andar em que está.
        /// </summary>
        public int AndarAtual { get; private set; } = 1;

        /// <summary>1 = virado para a direita, -1 = virado para a esquerda.</summary>
        public int Sentido => sentido;

        /// <summary>Caixa do colisor, no mundo.</summary>
        public Bounds Limites => colisor.bounds;

        /// <summary>Começa na da config; os pés de pato da loja trocam. O sorteio dos peixes usa esta.</summary>
        public float VelocidadeNado { get; set; }

        public float VelocidadeVertical => config.VelocidadeVertical;

        private float Pes => colisor.bounds.min.y;

        /// <summary>
        /// Verdadeiro com ele vivo, de pé num chão e fora de qualquer piso: o cenário pode subir sem pegar ele
        /// no meio de uma braçada ou de um mergulho.
        /// </summary>
        public bool PodeDescer => estado != EstadoMergulhador.Morto && Apoiado && travessia == null;

        // Preso por uma alga: puxado para o chão e parado até o tempo acabar, contado com os pés no chão.
        private bool preso;
        private float tempoPreso;
        private float xDoPuxao;

        /// <summary>Verdadeiro enquanto uma alga o segura, do puxão até soltar.</summary>
        public bool Preso => preso;

        /// <summary>
        /// Verdadeiro se uma alga pode prender ele agora: vivo, solto e fora de qualquer piso. Atravessando um chão,
        /// ainda todo do lado de onde saiu, também pode: o puxão cancela a travessia.
        /// </summary>
        public bool PodeSerPreso => estado != EstadoMergulhador.Morto && !preso && !levado
                                    && (travessia == null || travessia.LadoDe(colisor) == -sentidoDaTravessia);

        // Interpolação do corpo, guardada enquanto a descida o leva.
        private RigidbodyInterpolation2D interpolacaoGuardada;
        private bool levado;

        private void Awake()
        {
            corpo = GetComponent<Rigidbody2D>();
            colisor = GetComponent<Collider2D>();
            vida = GetComponent<Vida>();
            VelocidadeNado = config.VelocidadeNado;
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

        /// <summary>
        /// O cenário subiu um andar, com o jogo parado. Fora do andar 1 ele vai junto com o chão dele: fica onde
        /// está no mundo e o andar dele passa a ser a posição de cima. No andar 1, que sai da tela, devolve falso:
        /// quem chamou o leva com o Levar até o novo andar do topo, e o solta com o Soltar.
        /// </summary>
        public bool SubirComOAndar()
        {
            if (andarNoAr > 1)
            {
                andarNoAr--;
                AndarAtual = andarNoAr;
                return true;
            }
            // Com o tempo parado, a interpolação seguraria o desenho no lugar antigo.
            levado = true;
            interpolacaoGuardada = corpo.interpolation;
            corpo.interpolation = RigidbodyInterpolation2D.None;
            return false;
        }

        /// <summary>Desloca o corpo na vertical, sem física. Só entre o SubirComOAndar e o Soltar.</summary>
        public void Levar(float deslocamento)
        {
            if (!levado)
            {
                return;
            }
            var delta = new Vector3(0f, deslocamento, 0f);
            transform.position += delta;
            corpo.position = transform.position;
        }

        /// <summary>A descida terminou: a física volta a cuidar do corpo.</summary>
        public void Soltar()
        {
            if (!levado)
            {
                return;
            }
            levado = false;
            corpo.interpolation = interpolacaoGuardada;
        }

        /// <summary>
        /// Uma alga o pegou: ele é puxado para o chão do andar em que está, indo para o x dado, e fica parado, sem
        /// atacar e sem atender gestos, pelos segundos dados depois de apoiar os pés. Não tira vida.
        /// Devolve falso se ele não pode ser preso agora (veja PodeSerPreso).
        /// </summary>
        public bool Prender(float segundos, float x)
        {
            if (!PodeSerPreso)
            {
                return false;
            }
            if (travessia != null)
            {
                // Ele ainda está todo do lado de onde saiu: o chão fecha e ele fica no andar de antes.
                travessia.FecharPara(colisor);
                travessia = null;
            }
            preso = true;
            tempoPreso = segundos;
            xDoPuxao = x;
            pedido = Pedido.Nenhum;
            arma.enabled = false;
            if (!Apoiado)
            {
                Descer();
            }
            return true;
        }

        private void SeguirPreso(bool apoiado)
        {
            if (apoiado)
            {
                tempoPreso -= Time.fixedDeltaTime;
            }
            if (tempoPreso <= 0f)
            {
                Libertar();
            }
        }

        private void Libertar()
        {
            preso = false;
            arma.enabled = estado != EstadoMergulhador.Morto;
        }

        // Preso, ele anda até o x do puxão, no máximo na velocidade do nado, e para lá.
        private float VelocidadePresa()
        {
            float falta = xDoPuxao - corpo.position.x;
            return Mathf.Clamp(falta / Time.fixedDeltaTime, -VelocidadeNado, VelocidadeNado);
        }

        /// <summary>Fica sem levar dano, piscando, pelos segundos dados do tempo do jogo.</summary>
        public void Proteger(float segundos) => vida.Proteger(segundos);

        private void Start()
        {
            AndarAtual = fase.AndarNaAltura(corpo.position.y);
            andarNoAr = AndarAtual;
            Nadar(sentido);
        }

        private void FixedUpdate()
        {
            corpo.linearVelocityX = preso ? VelocidadePresa()
                : estado == EstadoMergulhador.Nadando ? sentido * VelocidadeNado : 0f;
            SeguirTravessia();
            bool apoiado = EstaApoiado(out RaycastHit2D chao);
            if (apoiado)
            {
                AndarAtual = fase.AndarNaAltura(chao.point.y);
                andarNoAr = AndarAtual;
                sentidoVertical = 0;
            }
            else if (sentidoVertical == 0)
            {
                Descer();
            }
            else if (sentidoVertical > 0 && corpo.linearVelocityY < VelocidadeApoiado)
            {
                // Parado no meio da subida: bateu no limite da água ou chegou ao alto.
                alturaDaVirada = Pes;
                sentidoVertical = -1;
            }
            Apoiado = apoiado;
            if (preso)
            {
                SeguirPreso(apoiado);
            }
            AtenderPedido(apoiado);
            corpo.linearVelocityY = CalcularVelocidadeVertical();
        }

        // O corpo não tem gravidade: a subida e a descida usam a mesma velocidade, sempre constante,
        // menos perto do alto, onde ele freia e acelera na mesma medida.
        private float CalcularVelocidadeVertical()
        {
            if (sentidoVertical == 0)
            {
                return 0f;
            }
            if (estado == EstadoMergulhador.Morto)
            {
                return sentidoVertical * config.VelocidadeVertical * RitmoMorto;
            }
            float falta = Mathf.Max(0f, alturaDaVirada - Pes);
            float naVirada = Mathf.Sqrt(VelocidadeNaVirada * VelocidadeNaVirada + 2f * AceleracaoNaVirada * falta);
            float velocidade = Mathf.Min(config.VelocidadeVertical, naVirada);
            if (sentidoVertical > 0)
            {
                // O último passo termina bem no alto, sem passar dele.
                velocidade = Mathf.Min(velocidade, falta / Time.fixedDeltaTime);
            }
            return sentidoVertical * velocidade;
        }

        // Fecha o chão assim que ele sai. Roda também com ele morto.
        private void SeguirTravessia()
        {
            if (travessia == null || travessia.LadoDe(colisor) != sentidoDaTravessia)
            {
                return;
            }
            if (!travessiaInvertida)
            {
                andarNoAr -= sentidoDaTravessia;
            }
            travessia.FecharPara(colisor);
            travessia = null;
        }

        private void AbrirTravessia(PlataformaAndar piso, int lado)
        {
            travessia = piso;
            sentidoDaTravessia = lado;
            travessiaInvertida = false;
            travessia.AbrirPara(colisor);
        }

        // Volta para o lado de onde veio.
        private void InverterTravessia()
        {
            sentidoDaTravessia = -sentidoDaTravessia;
            travessiaInvertida = !travessiaInvertida;
        }

        // O pedido vale só para o passo seguinte ao gesto.
        private void AtenderPedido(bool apoiado)
        {
            Pedido atual = pedido;
            pedido = Pedido.Nenhum;
            // No meio do chão, voltando para o andar de origem, ele termina de sair primeiro.
            bool voltando = travessia != null && travessiaInvertida;
            if (voltando)
            {
                return;
            }
            if (atual == Pedido.Bracada && sentidoVertical <= 0)
            {
                DarBracada();
            }
            else if (atual == Pedido.Mergulho && sentidoVertical >= 0)
            {
                Mergulhar(apoiado);
            }
        }

        // Do chão ou no meio de uma descida.
        private void DarBracada()
        {
            PlataformaAndar acima = andarNoAr > 1 ? fase.PisoDoAndar(andarNoAr - 1) : null;
            if (travessia != null)
            {
                // Ainda não saiu do chão do mergulho: volta para cima dele.
                InverterTravessia();
                alturaDaVirada = travessia.Topo + config.FolgaDaSubida;
            }
            else if (acima != null)
            {
                AbrirTravessia(acima, 1);
                alturaDaVirada = acima.Topo + config.FolgaDaSubida;
            }
            else
            {
                // No andar do topo não há para onde subir: vira um pulo que volta para o mesmo chão.
                alturaDaVirada = Pes + config.AlturaDoPulo;
            }
            AndarAtual = andarNoAr;
            sentidoVertical = 1;
            Apoiado = false;
            AoDarBracada?.Invoke();
        }

        // Só do chão ele atravessa para o andar de baixo. Na subida, ele desce e pousa.
        private void Mergulhar(bool apoiado)
        {
            if (apoiado)
            {
                PlataformaAndar piso = fase.PisoDoAndar(andarNoAr);
                if (piso == null)
                {
                    // O fundo não se atravessa.
                    return;
                }
                AbrirTravessia(piso, -1);
            }
            else if (travessia != null)
            {
                InverterTravessia();
            }
            AndarAtual = andarNoAr;
            Descer();
            Apoiado = false;
            AoMergulhar?.Invoke();
        }

        private void Descer()
        {
            sentidoVertical = -1;
            alturaDaVirada = float.PositiveInfinity;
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
        // Se estiver subindo pelo meio de um chão, sai por baixo dele.
        private void Morrer()
        {
            MudarEstado(EstadoMergulhador.Morto);
            preso = false;
            pedido = Pedido.Nenhum;
            arma.enabled = false;
            if (sentidoVertical > 0)
            {
                if (travessia != null && sentidoDaTravessia > 0)
                {
                    InverterTravessia();
                }
                Descer();
            }
        }

        private void AoDeslizar(Direcao direcao)
        {
            if (estado == EstadoMergulhador.Morto || preso)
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
