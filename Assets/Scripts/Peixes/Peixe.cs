using System.Collections;
using System.Collections.Generic;
using DeepDiver.Cenario;
using DeepDiver.Coletaveis;
using DeepDiver.Combate;
using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Peixes
{
    /// <summary>
    /// Base de todos os inimigos que nascem pelo PosicionadorDePeixes. Sozinho, é o peixe que nada de parede a
    /// parede no andar em que nasceu, ondulando em volta da altura sorteada ao nascer. O corpo é Kinematic e o
    /// colisor é Trigger: ele não sente gravidade e não empurra o mergulhador. O colisor da raiz é o que leva
    /// golpe; filhos com DanoAoEncostar e sem Vida só dão dano. Quem nada de outro jeito sobrescreve o Nadar, e
    /// quem não nada solto, como a alga do piso, também o SortearAltura e o LimitarAltura.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(BoxCollider2D), typeof(Vida))]
    public class Peixe : MonoBehaviour
    {
        [SerializeField] private ConfigPeixe config;

        [Tooltip("Filho com os sprites. É espelhado para virar o peixe.")]
        [SerializeField] private Transform visual;

        [SerializeField] private LayerMask camadaParede;

        [Tooltip("Pérola que ele solta ao morrer.")]
        [SerializeField] private Perola perola;

        [Tooltip("Imagem que aparece no lugar dele ao morrer.")]
        [SerializeField] private EfeitoDeDerrota efeitoDeDerrota;

        private const float VoltaCompleta = 2f * Mathf.PI;

        private readonly RaycastHit2D[] batidas = new RaycastHit2D[1];
        private BoxCollider2D colisor;
        private Vida vida;
        private ContactFilter2D filtroParede;
        private int sentido = 1;
        private float alturaSorteada;

        // Ponto da ondulação, em radianos. Começa sorteado, para os peixes não subirem juntos.
        private float onda;

        public int Andar { get; private set; }

        /// <summary>Altura do centro acima do chão do andar, sem a ondulação.</summary>
        public float AlturaDeNado { get; private set; }

        // Os quatro a seguir funcionam também no prefab, antes do Awake.

        /// <summary>Largura e altura do colisor, em unidades.</summary>
        public Vector2 Tamanho => (colisor != null ? colisor : GetComponent<BoxCollider2D>()).size;

        /// <summary>
        /// Largura e altura que cobrem todos os colisores dele, contando as partes que só dão dano, como o bico do
        /// peixe-espada. É simétrico em volta do centro, para valer virado para qualquer lado. O sorteio de lugar
        /// seguro usa este, e não o Tamanho.
        /// </summary>
        public Vector2 Alcance
        {
            get
            {
                // As partes não mudam de tamanho: mede uma vez só, também no prefab.
                if (alcanceMedido.HasValue)
                {
                    return alcanceMedido.Value;
                }
                Vector2 meio = Vector2.zero;
                foreach (BoxCollider2D parte in GetComponentsInChildren<BoxCollider2D>(true))
                {
                    // Posição da parte em relação à raiz, sem a escala do Visual, que só espelha.
                    Vector2 centro = (Vector2)transform.InverseTransformPoint(parte.transform.TransformPoint(parte.offset));
                    Vector2 escala = parte.transform.lossyScale;
                    Vector2 metade = Vector2.Scale(parte.size, new Vector2(Mathf.Abs(escala.x), Mathf.Abs(escala.y))) * 0.5f;
                    meio = Vector2.Max(meio, new Vector2(Mathf.Abs(centro.x) + metade.x, Mathf.Abs(centro.y) + metade.y));
                }
                alcanceMedido = meio * 2f;
                return alcanceMedido.Value;
            }
        }

        private Vector2? alcanceMedido;

        /// <summary>Distância entre o colisor e a parede em que ele vira.</summary>
        public float FolgaDaParede => config.FolgaDaParede;

        /// <summary>Quanto ele sobe e desce em volta da altura de nado.</summary>
        public float Ondulacao => config.Ondulacao;

        /// <summary>A maior velocidade que ele pode ter para os lados.</summary>
        public virtual float VelocidadeMaxima => config.Velocidade;

        /// <summary>1 = virado para a direita, -1 = virado para a esquerda.</summary>
        public int Sentido => sentido;

        /// <summary>
        /// Verdadeiro para quem entra pela borda da tela, como o tubarão: nasce sem as bolhas de aviso, sem a
        /// conta de lugar seguro e sem o máximo por andar, porque o lugar sorteado só dá o andar e a altura.
        /// </summary>
        public virtual bool VemDeFora => false;

        protected Rigidbody2D Corpo { get; private set; }
        protected Fase Fase { get; private set; }
        protected Mergulhador Mergulhador { get; private set; }
        protected ConfigPeixe Config => config;
        protected LayerMask CamadaParede => camadaParede;

        protected virtual void Awake()
        {
            Corpo = GetComponent<Rigidbody2D>();
            colisor = GetComponent<BoxCollider2D>();
            vida = GetComponent<Vida>();
            filtroParede = new ContactFilter2D { useTriggers = false };
            filtroParede.SetLayerMask(camadaParede);
        }

        private void OnEnable()
        {
            vida.AoMorrer += Morrer;
            config.AoMudar += AtualizarAlturas;
        }

        private void OnDisable()
        {
            vida.AoMorrer -= Morrer;
            config.AoMudar -= AtualizarAlturas;
        }

        /// <summary>
        /// Sorteia uma altura para um peixe deste tipo, longe das alturas já ocupadas no andar.
        /// Funciona também no prefab. Passe o resultado para o Nascer.
        /// </summary>
        public virtual float SortearAltura(Fase fase, int andar, IReadOnlyList<float> ocupadas, float distancia)
        {
            return ListarAlturas(fase, andar).Sortear(ocupadas, distancia);
        }

        /// <summary>Põe o peixe num andar. Chame logo depois de instanciar.</summary>
        /// <param name="altura">Altura do centro acima do chão, do SortearAltura.</param>
        public void Nascer(Fase fase, Mergulhador mergulhador, int andar, float x, float altura, int sentidoInicial)
        {
            Fase = fase;
            Mergulhador = mergulhador;
            Andar = andar;
            alturaSorteada = altura;
            AtualizarAlturas();
            onda = Random.value * VoltaCompleta;
            // O corpo também: a física só copia a posição do Transform no próximo passo.
            transform.position = new Vector3(x, AlturaNaOnda(), 0f);
            Corpo.position = transform.position;
            Virar(sentidoInicial);
            fase.AvisarNascimento(this);
        }

        /// <summary>
        /// O cenário subiu um andar e o peixe foi junto: o andar dele agora é a posição de cima. Ele fica onde
        /// está no mundo, e a câmera é que desce.
        /// </summary>
        public virtual void SubirUmAndar() => Andar--;

        /// <summary>
        /// Tira o peixe do jogo sem ele morrer: não solta pérola, não conta para a cota e não leva nem dá golpe.
        /// Quem chamou o apaga depois, na hora que quiser.
        /// </summary>
        public void Retirar()
        {
            // O surgimento acerta a opacidade a cada quadro e brigaria com quem o faz sumir.
            StopAllCoroutines();
            enabled = false;
            // As partes que só dão dano também saem: elas não leem o enabled do peixe.
            foreach (Collider2D parte in GetComponentsInChildren<Collider2D>())
            {
                parte.enabled = false;
            }
            foreach (DanoAoEncostar dano in GetComponentsInChildren<DanoAoEncostar>())
            {
                dano.enabled = false;
            }
            AoRetirar();
        }

        /// <summary>
        /// Tira o peixe do jogo e o apaga, sem ele morrer: não solta pérola e não conta para a cota, o combo nem os
        /// drops. A Fase avisa quem conta os vivos. É como o tubarão some ao terminar de passar.
        /// </summary>
        public void Sair()
        {
            Retirar();
            gameObject.SetActive(false);
            Destroy(gameObject);
            Fase.AvisarSaida(this);
        }

        /// <summary>
        /// Como o Sair, mas com a animação de derrota de quando morre: é como some quem o tubarão pega. Não solta
        /// pérola e não conta para a cota, o combo nem os drops.
        /// </summary>
        public void SerLevado()
        {
            MostrarDerrota();
            Sair();
        }

        /// <summary>Para quem herda desligar o que é só dele ao ser retirado, como o choque da enguia.</summary>
        protected virtual void AoRetirar()
        {
        }

        /// <summary>
        /// Faz o desenho aparecer aos poucos. É só visual: ele já nada, causa dano e leva golpe.
        /// </summary>
        public void Surgir(float duracao)
        {
            StartCoroutine(Aparecer(duracao));
        }

        private IEnumerator Aparecer(float duracao)
        {
            SpriteRenderer[] desenhos = visual.GetComponentsInChildren<SpriteRenderer>();
            for (float tempo = 0f; tempo < duracao; tempo += Time.deltaTime)
            {
                MudarOpacidade(desenhos, tempo / duracao);
                yield return null;
            }
            MudarOpacidade(desenhos, 1f);
        }

        private static void MudarOpacidade(SpriteRenderer[] desenhos, float opacidade)
        {
            foreach (SpriteRenderer desenho in desenhos)
            {
                Color cor = desenho.color;
                cor.a = opacidade;
                desenho.color = cor;
            }
        }

        protected virtual void FixedUpdate()
        {
            onda = Mathf.Repeat(onda + VoltaCompleta * Time.fixedDeltaTime / config.TempoDaOndulacao, VoltaCompleta);
            float subida = (AlturaNaOnda() - Corpo.position.y) / Time.fixedDeltaTime;
            Corpo.linearVelocity = new Vector2(Nadar(), subida);
        }

        private float AlturaNaOnda()
        {
            return Fase.AlturaDoAndar(Andar) + AlturaDeNado + Mathf.Sin(onda) * config.Ondulacao;
        }

        /// <summary>
        /// A altura sorteada que vale de fato no andar, depois de os limites mudarem. Aqui, a permitida mais perto
        /// entre as alturas de nado. Quem não nada solto, como a alga presa ao piso, devolve a própria altura.
        /// </summary>
        protected virtual float LimitarAltura(Fase fase, int andar, float altura)
        {
            return ListarAlturas(fase, andar).Limitar(altura);
        }

        private AlturasDeNado ListarAlturas(Fase fase, int andar)
        {
            // O andar do topo não tem piso em cima, por isso o limite dele vem da config.
            float espaco = andar == 1 ? config.EspacoNoAndarDoTopo : fase.EspacoLivre(andar);
            return new AlturasDeNado(config, espaco);
        }

        private void AtualizarAlturas()
        {
            // A config também avisa antes de o peixe ser posto num andar.
            if (Fase != null)
            {
                AlturaDeNado = LimitarAltura(Fase, Andar, alturaSorteada);
            }
        }

        /// <summary>Velocidade horizontal deste passo. Aqui, patrulha de parede a parede.</summary>
        protected virtual float Nadar()
        {
            if (TemParede(sentido))
            {
                Virar(-sentido);
            }
            return sentido * config.Velocidade;
        }

        private void Morrer()
        {
            // O Destroy só vale no fim do quadro: desativar já tira o peixe da física.
            gameObject.SetActive(false);
            Destroy(gameObject);
            MostrarDerrota();
            Instantiate(perola, Corpo.position, Quaternion.identity).Soltar(Fase.AlturaDoAndar(Andar), Fase.Perolas);
            Fase.AvisarMorte(this);
        }

        private void MostrarDerrota()
        {
            float chao = Fase.AlturaDoAndar(Andar);
            float espacoAcima = chao + Fase.EspacoLivre(Andar) - config.MeiaAlturaDoDesenho - Corpo.position.y;
            Instantiate(efeitoDeDerrota, Corpo.position, Quaternion.identity).Iniciar(sentido, espacoAcima);
        }

        protected bool TemParede(int lado)
        {
            // O Rigidbody2D.Cast não projeta colisores Trigger, por isso a caixa é projetada à mão.
            return Physics2D.BoxCast(Corpo.position, colisor.size, 0f, new Vector2(lado, 0f),
                filtroParede, batidas, FolgaDaParede) > 0;
        }

        protected void Virar(int lado)
        {
            sentido = lado;
            visual.localScale = new Vector3(lado, 1f, 1f);
        }
    }
}
