using System.Collections.Generic;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Solta as bolhas grandes de oxigênio num lugar livre de um dos andares da tela, até o máximo da config
    /// ao mesmo tempo. O relógio anda só no Jogando, como o gasto da barra. A bolha que já está na água segue o tempo do jogo, como os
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
        private readonly List<BolhaDeOxigenio> naTela = new List<BolhaDeOxigenio>();

        /// <summary>Segundos de jogo até a próxima bolha poder nascer.</summary>
        public float Falta => Mathf.Max(0f, ritmo.Falta);

        /// <summary>Quantas bolhas estão na água, sem as que estão estourando.</summary>
        public int NaTela
        {
            get
            {
                TirarAsQueAcabaram();
                return naTela.Count;
            }
        }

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
            if (ritmo.Pronta && NaTela < config.MaximoNaTela && SortearLugar(out Vector2 lugar, out float teto))
            {
                BolhaDeOxigenio bolha = Instantiate(prefab, lugar, Quaternion.identity, transform);
                bolha.Nascer(respiracao, teto);
                naTela.Add(bolha);
                Marcar();
            }
        }

        // A que a descida levou já foi apagada, e a que está estourando já deu lugar à próxima.
        private void TirarAsQueAcabaram()
        {
            for (int i = naTela.Count - 1; i >= 0; i--)
            {
                if (naTela[i] == null || naTela[i].Acabou)
                {
                    naTela.RemoveAt(i);
                }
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
