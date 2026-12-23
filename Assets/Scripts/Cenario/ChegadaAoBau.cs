using System.Collections;
using DeepDiver.Jogador;
using UnityEngine;
using UnityEngine.Tilemaps;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Baú da descida infinita. Quando o GerenciadorDaFase pede o baú (a cota de uma profundidade de baú), o
    /// navio naufragado surge no andar do fundo da tela, sem descer, e, quando ele termina, o baú aparece e o
    /// coral do piso sai, juntos. O mergulhador que chegar perto do baú o abre: as pérolas em risco são
    /// guardadas, o navio some e só então a partida volta ao jogo e desce. Pode acontecer várias vezes por
    /// partida. Quem decide o estado da fase é o GerenciadorDaFase: aqui só se avisa a chegada e a saída.
    /// </summary>
    [RequireComponent(typeof(GerenciadorDaFase))]
    public class ChegadaAoBau : MonoBehaviour
    {
        private enum EstadoDoNavio
        {
            Ausente,
            Surgindo,
            Pronto,
            Saindo
        }

        [Tooltip("O prefab NavioComBau. A origem dele é o meio da fase, na altura do chão do andar.")]
        [SerializeField] private GameObject navioComBau;

        [SerializeField] private Fase fase;
        [SerializeField] private Mergulhador mergulhador;

        [Tooltip("O tempo da saída do navio vem daqui.")]
        [SerializeField] private ConfigFase config;

        [Tooltip("Posição na tela (1 a 4) do andar em que o navio surge. O 4 é o do fundo.")]
        [SerializeField, Min(1)] private int andar = 4;

        [Header("Aparição")]
        [Tooltip("Segundos do navio surgindo, do primeiro vulto ao desenho inteiro.")]
        [SerializeField, Min(0.1f)] private float tempoDoNavio = 2.7f;

        [Tooltip("Segundos do baú aparecendo, depois do navio. O coral do piso sai no mesmo tempo.")]
        [SerializeField, Min(0.01f)] private float tempoDoBau = 0.4f;

        [Header("Chegada")]
        [Tooltip("Distância, em unidades, entre o corpo do mergulhador e o desenho do baú (com o brilho) " +
                 "que já conta como chegar. 1 unidade = 16 pixels da arte.")]
        [SerializeField, Min(0f)] private float distanciaDoBau = 0.5f;

        [Header("Coral que sai")]
        [Tooltip("O Tilemap de enfeites dos andares.")]
        [SerializeField] private Tilemap enfeites;

        [Tooltip("O tile do coral. Sai o que estiver no andar do navio.")]
        [SerializeField] private TileBase coral;

        private GerenciadorDaFase gerenciador;
        private GameObject navio;
        private SpriteRenderer bau;
        private EstadoDoNavio estado = EstadoDoNavio.Ausente;

        /// <summary>O navio e o baú terminaram de aparecer e o baú ainda não foi aberto.</summary>
        public bool BauPronto => estado == EstadoDoNavio.Pronto;

        private void Awake()
        {
            gerenciador = GetComponent<GerenciadorDaFase>();
        }

        private void OnEnable() => gerenciador.AoPedirBau += Surgir;

        private void OnDisable() => gerenciador.AoPedirBau -= Surgir;

        // Com o baú pronto, quem já estava perto chega no mesmo passo.
        private void FixedUpdate()
        {
            if (BauPronto && gerenciador.Estado == EstadoDaFase.RumoAoBau
                && Distancia(mergulhador.Limites, bau.bounds) <= distanciaDoBau)
            {
                gerenciador.ChegarAoBau();
                StartCoroutine(Sair());
            }
        }

        private void Surgir()
        {
            if (estado == EstadoDoNavio.Ausente)
            {
                StartCoroutine(Aparecer());
            }
        }

        // Segue o tempo do jogo: com o jogo pausado, a aparição espera junto.
        private IEnumerator Aparecer()
        {
            estado = EstadoDoNavio.Surgindo;
            var posicao = new Vector3(0f, fase.AlturaDoAndar(andar), 0f);
            navio = Instantiate(navioComBau, posicao, Quaternion.identity);
            var quadros = navio.GetComponentInChildren<QuadrosUmaVez>();
            bau = navio.GetComponentInChildren<QuadrosEmLaco>().GetComponent<SpriteRenderer>();
            Opacidade(bau, 0f);
            quadros.Tocar(tempoDoNavio);
            while (quadros.Tocando)
            {
                yield return null;
            }

            bool temCoral = AcharCoral(out Vector3Int celula);
            Color corDoCoral = temCoral ? enfeites.GetColor(celula) : Color.white;
            for (float tempo = 0f; tempo < tempoDoBau; tempo += Time.deltaTime)
            {
                float parte = tempo / tempoDoBau;
                Opacidade(bau, parte);
                if (temCoral)
                {
                    enfeites.SetColor(celula, new Color(corDoCoral.r, corDoCoral.g, corDoCoral.b, corDoCoral.a * (1f - parte)));
                }
                yield return null;
            }
            Opacidade(bau, 1f);
            if (temCoral)
            {
                enfeites.SetTile(celula, null);
            }
            estado = EstadoDoNavio.Pronto;
            Debug.Log("[Fase] O navio e o baú apareceram.");
        }

        // O baú já foi aberto: o navio some aos poucos, e a partida volta ao jogo. Segue o tempo do jogo.
        private IEnumerator Sair()
        {
            estado = EstadoDoNavio.Saindo;
            // Com a escolha das cartas aberta, o navio espera a carta escolhida para sumir.
            while (gerenciador.Escolhendo)
            {
                yield return null;
            }
            SpriteRenderer[] desenhos = navio.GetComponentsInChildren<SpriteRenderer>();
            var cores = new Color[desenhos.Length];
            for (int i = 0; i < desenhos.Length; i++)
            {
                cores[i] = desenhos[i].color;
            }
            // O brilho do baú troca de quadro sozinho, mas não mexe na cor: ele some junto.
            for (float tempo = 0f; tempo < config.TempoDaSaidaDoNavio; tempo += Time.deltaTime)
            {
                float opacidade = 1f - tempo / config.TempoDaSaidaDoNavio;
                for (int i = 0; i < desenhos.Length; i++)
                {
                    Color cor = cores[i];
                    cor.a *= opacidade;
                    desenhos[i].color = cor;
                }
                yield return null;
            }
            Destroy(navio);
            navio = null;
            bau = null;
            estado = EstadoDoNavio.Ausente;
            gerenciador.SairDoBau();
            Debug.Log("[Fase] O navio saiu.");
        }

        private bool AcharCoral(out Vector3Int celula)
        {
            if (enfeites != null && coral != null)
            {
                foreach (Vector3Int posicao in enfeites.cellBounds.allPositionsWithin)
                {
                    if (enfeites.GetTile(posicao) == coral
                        && fase.AndarNaAltura(enfeites.GetCellCenterWorld(posicao).y) == andar)
                    {
                        celula = posicao;
                        return true;
                    }
                }
            }
            celula = default;
            return false;
        }

        private static void Opacidade(SpriteRenderer desenho, float opacidade)
        {
            Color cor = desenho.color;
            cor.a = opacidade;
            desenho.color = cor;
        }

        // Menor distância entre as duas caixas. Zero se elas se tocam.
        private static float Distancia(Bounds a, Bounds b)
        {
            float x = Mathf.Max(0f, Mathf.Max(a.min.x - b.max.x, b.min.x - a.max.x));
            float y = Mathf.Max(0f, Mathf.Max(a.min.y - b.max.y, b.min.y - a.max.y));
            return Mathf.Sqrt(x * x + y * y);
        }
    }
}
