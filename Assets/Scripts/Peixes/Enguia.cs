using DeepDiver.Cenario;
using DeepDiver.Combate;
using UnityEngine;

namespace DeepDiver.Peixes
{
    /// <summary>
    /// Enguia elétrica (DIVE-103). Nada como o peixe passivo e, num ciclo sem fim, para, solta faíscas de aviso e
    /// dá um choque que toma o andar dela de parede a parede. O choque tira 1 coração uma vez só de quem estiver no
    /// andar, contado pelo centro do corpo: não passa para os vizinhos. Morta, o aviso e o choque acabam junto,
    /// porque os raios são filhos dela. Um golpe a mata em qualquer momento.
    /// Os raios são um filho fora do Visual, para não virarem com ela, desenhado em modo Tiled na largura do andar.
    /// </summary>
    public class Enguia : Peixe
    {
        private enum Momento
        {
            Nadando,
            Aviso,
            Choque
        }

        private static readonly int ParametroEstado = Animator.StringToHash("Estado");

        [SerializeField] private ConfigEnguia configDaEnguia;
        [SerializeField] private Animator animador;

        [Tooltip("Filho com os raios do choque, em modo Tiled. Fica desligado fora do choque.")]
        [SerializeField] private SpriteRenderer raios;

        private Vida vidaDoMergulhador;
        private Momento momento;
        private AcimaDoVeu acimaDoVeu;
        private float fimDoMomento;
        private bool acertou;

        private void Start()
        {
            vidaDoMergulhador = Mergulhador.GetComponent<Vida>();
            // Os raios do choque são luz: ficam acima do véu da visão. O corpo escurece com o mapa.
            TryGetComponent(out acimaDoVeu);
            raios.gameObject.SetActive(false);
            Mudar(Momento.Nadando, configDaEnguia.TempoNadando);
        }

        protected override float Nadar() => momento == Momento.Nadando ? base.Nadar() : 0f;

        protected override void FixedUpdate()
        {
            base.FixedUpdate();
            if (Time.time >= fimDoMomento)
            {
                switch (momento)
                {
                    case Momento.Nadando:
                        Mudar(Momento.Aviso, configDaEnguia.TempoDeAviso);
                        break;
                    case Momento.Aviso:
                        Mudar(Momento.Choque, configDaEnguia.TempoDeChoque);
                        acertou = false;
                        CobrirOAndar();
                        break;
                    default:
                        Mudar(Momento.Nadando, configDaEnguia.TempoNadando);
                        raios.gameObject.SetActive(false);
                        break;
                }
            }
            if (momento == Momento.Choque && !acertou && MergulhadorNoAndar())
            {
                // Tenta a cada passo: se ele estava invulnerável no começo do choque, leva quando a proteção acabar.
                acertou = vidaDoMergulhador.ReceberDano(OrigemDoDano.Peixe);
            }
        }

        protected override void AoRetirar()
        {
            raios.gameObject.SetActive(false);
        }

        // Pelo centro do corpo: quem atravessa um piso fica no andar em que está a maior parte dele.
        private bool MergulhadorNoAndar()
        {
            return Fase.AndarDoEspaco(Mergulhador.Limites.center.y) == Andar;
        }

        /// <summary>Estica os raios de parede a parede, do chão do andar para cima.</summary>
        private void CobrirOAndar()
        {
            float esquerda, direita;
            if (SorteioDeLugar.MedirParedes(Fase, Andar, CamadaParede, out Vector2 faces))
            {
                esquerda = faces.x;
                direita = faces.y;
            }
            else
            {
                esquerda = direita = Corpo.position.x;
            }
            raios.transform.position = new Vector3((esquerda + direita) * 0.5f, AlturaDosRaios(), 0f);
            raios.size = new Vector2(direita - esquerda, configDaEnguia.AlturaDoChoque);
            raios.gameObject.SetActive(true);
        }

        private void LateUpdate()
        {
            // Os raios são filhos dela, que ondula: ficam presos ao andar enquanto o choque dura.
            if (raios.gameObject.activeSelf)
            {
                Vector3 lugar = raios.transform.position;
                raios.transform.position = new Vector3(lugar.x, AlturaDosRaios(), 0f);
            }
        }

        // Centro dos raios: do chão para cima, na altura da config. No andar 1, que é mais alto, cobre a parte de
        // baixo, onde o mergulhador nada.
        private float AlturaDosRaios() => Fase.AlturaDoAndar(Andar) + configDaEnguia.AlturaDoChoque * 0.5f;

        private void Mudar(Momento novo, float duracao)
        {
            momento = novo;
            fimDoMomento = Time.time + duracao;
            animador.SetInteger(ParametroEstado, (int)novo);
            if (acimaDoVeu != null)
            {
                acimaDoVeu.Ligar(novo == Momento.Choque);
            }
        }
    }
}
