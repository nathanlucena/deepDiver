using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Solta as bolhas grandes de oxigênio, uma por vez, num lugar livre de um dos andares da tela. O relógio
    /// anda só no Jogando, como o gasto da barra. A bolha que já está na água segue o tempo do jogo, como os
    /// peixes: no RumoAoBau ela continua subindo, e na descida quem cuida dela é a DescidaDosAndares.
    /// </summary>
    [RequireComponent(typeof(GerenciadorDaFase))]
    public class SoltadorDeBolhas : MonoBehaviour
    {
        // Lugares sorteados em cada passo. Sem nenhum livre, tenta de novo no passo seguinte.
        private const int Tentativas = 8;

        // Folga entre a bolha e a parede, o chão ou quem estiver perto, em unidades.
        private const float Folga = 0.1f;

        [SerializeField] private ConfigRespiracao config;
        [SerializeField] private Fase fase;
        [SerializeField] private ProfundidadeDaPartida profundidade;
        [SerializeField] private Respiracao respiracao;
        [SerializeField] private BolhaDeOxigenio prefab;
        [SerializeField] private LayerMask camadaParede;

        [Tooltip("Camadas em que a bolha não pode nascer em cima.")]
        [SerializeField] private LayerMask ocupado;

        private readonly RitmoDasBolhas ritmo = new RitmoDasBolhas();
        private readonly Collider2D[] encostados = new Collider2D[1];
        private GerenciadorDaFase gerenciador;
        private ContactFilter2D filtro;
        private BolhaDeOxigenio naTela;

        /// <summary>Segundos de jogo até a próxima bolha poder nascer.</summary>
        public float Falta => Mathf.Max(0f, ritmo.Falta);

        /// <summary>A bolha na água, ou nulo.</summary>
        public BolhaDeOxigenio NaTela => naTela;

        private void Awake()
        {
            gerenciador = GetComponent<GerenciadorDaFase>();
            filtro = new ContactFilter2D { useTriggers = true };
            filtro.SetLayerMask(ocupado);
        }

        private void Start() => Marcar();

        private void FixedUpdate()
        {
            if (gerenciador.Estado != EstadoDaFase.Jogando || gerenciador.Pausada)
            {
                return;
            }
            // A cada passo, e não só ao marcar: a barra pode cair no alerta no meio de uma espera longa.
            if (respiracao.EmAlerta)
            {
                ritmo.Socorrer(config.SocorroMaximo);
            }
            ritmo.Passar(Time.fixedDeltaTime);
            if (ritmo.Pronta && naTela == null && SortearLugar(out Vector2 lugar, out float teto))
            {
                naTela = Instantiate(prefab, lugar, Quaternion.identity, transform);
                naTela.Nascer(respiracao, teto);
                Marcar();
            }
        }

        // O intervalo conta de um nascimento ao outro, com a média do ciclo em que a partida está.
        private void Marcar()
        {
            ritmo.Marcar(config.IntervaloDasBolhas(profundidade.Ciclo), config.VariacaoDoIntervalo, Random.value);
        }

        private bool SortearLugar(out Vector2 lugar, out float teto)
        {
            float raio = prefab.Raio + Folga;
            for (int i = 0; i < Tentativas; i++)
            {
                int andar = Random.Range(1, fase.QuantidadeDeAndares + 1);
                if (!SorteioDeLugar.MedirParedes(fase, andar, camadaParede, out Vector2 paredes))
                {
                    continue;
                }
                float chao = fase.AlturaDoAndar(andar);
                // O andar do topo não tem piso em cima: vale a altura dos outros, para ela não entrar no HUD.
                teto = chao + Mathf.Min(fase.EspacoLivre(andar), fase.DistanciaEntreAndares);
                lugar = new Vector2(Random.Range(paredes.x + raio, paredes.y - raio), chao + raio);
                if (Physics2D.OverlapCircle(lugar, raio, filtro, encostados) == 0)
                {
                    return true;
                }
            }
            lugar = default;
            teto = 0f;
            return false;
        }
    }
}
