using DeepDiver.Cenario;
using DeepDiver.Combate;
using UnityEngine;

namespace DeepDiver.Peixes
{
    /// <summary>
    /// Baiacu que infla (DIVE-101). Nada como o peixe passivo enquanto está pequeno, que é o único momento em que
    /// um golpe o mata. Num ciclo sem fim, fica pequeno, avisa pulsando e infla parado, virando uma bola de
    /// espinhos que tira 1 coração de quem encosta, também pelo andar de cima ou de baixo. No aviso e grande, a
    /// Vida fica Imune. Só infla nas posições da tela da config: se uma descida o leva para fora delas, ele murcha
    /// na hora, para não cobrir o HUD nem fechar a passagem.
    /// O colisor da raiz é o do corpo pequeno, o que leva golpe e o que o sorteio de lugar conhece. A área do
    /// grande é um círculo conferido aqui, sem colisor.
    /// </summary>
    public class Baiacu : Peixe
    {
        private enum Momento
        {
            Pequeno,
            Aviso,
            Grande
        }

        private static readonly int ParametroEstado = Animator.StringToHash("Estado");
        private static readonly int EstadoPequeno = Animator.StringToHash("Pequeno");

        [SerializeField] private ConfigBaiacu configDoBaiacu;
        [SerializeField] private Animator animador;

        [Tooltip("Camadas que o grande fere ao encostar. As mesmas do DanoAoEncostar do corpo.")]
        [SerializeField] private LayerMask alvos;

        private readonly Collider2D[] encostados = new Collider2D[4];
        private ContactFilter2D filtroAlvos;
        private Vida vida;
        private Momento momento;
        private AcimaDoVeu acimaDoVeu;
        private float inicioDoMomento;
        private float fimDoMomento;

        protected override void Awake()
        {
            base.Awake();
            vida = GetComponent<Vida>();
            // No aviso e grande, fica acima do véu da visão, para o perigo ser visto em qualquer degrau.
            TryGetComponent(out acimaDoVeu);
            filtroAlvos = new ContactFilter2D { useTriggers = false };
            filtroAlvos.SetLayerMask(alvos);
        }

        private void Start()
        {
            // Nasce pequeno e com o tempo inteiro, para dar a chance de acertar.
            Mudar(Momento.Pequeno, configDoBaiacu.TempoPequeno);
            inicioDoMomento -= configDoBaiacu.TempoDeMurchar;
        }

        protected override float Nadar() => momento == Momento.Pequeno ? base.Nadar() : 0f;

        protected override void FixedUpdate()
        {
            base.FixedUpdate();
            bool podeInflar = configDoBaiacu.InflaNoAndar(Andar);
            if (Time.time >= fimDoMomento)
            {
                switch (momento)
                {
                    case Momento.Pequeno when podeInflar:
                        Mudar(Momento.Aviso, configDoBaiacu.TempoDeAviso);
                        break;
                    case Momento.Pequeno:
                        // Fora dos andares do meio, o ciclo espera pequeno.
                        Mudar(Momento.Pequeno, configDoBaiacu.TempoPequeno);
                        inicioDoMomento -= configDoBaiacu.TempoDeMurchar;
                        break;
                    case Momento.Aviso:
                        Mudar(Momento.Grande, configDoBaiacu.TempoGrande);
                        break;
                    default:
                        Mudar(Momento.Pequeno, configDoBaiacu.TempoPequeno);
                        break;
                }
            }
            vida.Imune = momento != Momento.Pequeno || Time.time < inicioDoMomento + configDoBaiacu.TempoDeMurchar;
            if (momento == Momento.Grande)
            {
                Ferir();
            }
        }

        public override void SubirUmAndar()
        {
            base.SubirUmAndar();
            if (momento != Momento.Pequeno && !configDoBaiacu.InflaNoAndar(Andar))
            {
                // A descida acontece com o jogo parado: o desenho troca já, sem esperar o Animator andar.
                Mudar(Momento.Pequeno, configDoBaiacu.TempoPequeno);
                inicioDoMomento -= configDoBaiacu.TempoDeMurchar;
                animador.Play(EstadoPequeno, 0, 0f);
                animador.Update(0f);
            }
        }

        /// <summary>Raio da área de dano agora: cresce no inflar até o RaioGrande.</summary>
        private float RaioAgora()
        {
            float inflar = configDoBaiacu.TempoDeInflar;
            float parte = inflar > 0f ? Mathf.Clamp01((Time.time - inicioDoMomento) / inflar) : 1f;
            return Mathf.Lerp(Tamanho.y * 0.5f, configDoBaiacu.RaioGrande, parte);
        }

        private void Ferir()
        {
            int total = Physics2D.OverlapCircle(Corpo.position, RaioAgora(), filtroAlvos, encostados);
            for (int i = 0; i < total; i++)
            {
                if (encostados[i].TryGetComponent(out Vida alvo))
                {
                    alvo.ReceberDano(OrigemDoDano.Peixe);
                }
            }
        }

        private void Mudar(Momento novo, float duracao)
        {
            momento = novo;
            inicioDoMomento = Time.time;
            fimDoMomento = Time.time + duracao;
            animador.SetInteger(ParametroEstado, (int)novo);
            if (acimaDoVeu != null)
            {
                acimaDoVeu.Ligar(novo != Momento.Pequeno);
            }
        }

        private void OnDrawGizmosSelected()
        {
            if (configDoBaiacu == null || !Application.isPlaying || momento != Momento.Grande)
            {
                return;
            }
            Gizmos.color = Color.red;
            Gizmos.DrawWireSphere(transform.position, RaioAgora());
        }
    }
}
