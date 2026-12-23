using DeepDiver.Coletaveis;
using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Cartas
{
    /// <summary>
    /// A Concha Ímã (DIVE-79): a cada passo, as pérolas a até o raio do corpo do mergulhador vêm até ele. O raio é
    /// medido em corpos (a altura do colisor dele) e conta da borda do corpo até o meio da pérola. No nível V, o
    /// raio é a metade da largura da tela, que é a do andar. Sem a carta, não faz nada.
    /// </summary>
    public class ConchaIma : MonoBehaviour
    {
        private const int Maximo = 32;

        [SerializeField] private Mergulhador mergulhador;

        [Tooltip("A camada das pérolas e dos corações.")]
        [SerializeField] private LayerMask coletaveis;

        private readonly Collider2D[] achados = new Collider2D[Maximo];
        private float corpos;
        private float velocidade;

        /// <summary>Liga o ímã. corpos 0 = metade da largura do andar.</summary>
        public void Ligar(float raioEmCorpos, float velocidadeDaPerola)
        {
            corpos = raioEmCorpos;
            velocidade = velocidadeDaPerola;
            enabled = true;
        }

        private void Awake() => enabled = false;

        /// <summary>O raio em unidades, da borda do corpo do mergulhador.</summary>
        public float Raio
        {
            get
            {
                if (corpos > 0f)
                {
                    return corpos * mergulhador.Limites.size.y;
                }
                Camera camera = Camera.main;
                return camera != null ? camera.orthographicSize * camera.aspect : 0f;
            }
        }

        private void FixedUpdate()
        {
            if (mergulhador.Estado == EstadoMergulhador.Morto)
            {
                return;
            }
            Bounds corpo = mergulhador.Limites;
            float raio = Raio;
            var filtro = new ContactFilter2D { useLayerMask = true, layerMask = coletaveis, useTriggers = true };
            int quantos = Physics2D.OverlapCircle(corpo.center, raio + corpo.extents.magnitude, filtro, achados);
            for (int i = 0; i < quantos; i++)
            {
                if (achados[i].TryGetComponent(out Perola perola)
                    && Distancia(corpo, achados[i].bounds.center) <= raio)
                {
                    perola.Atrair(corpo.center, velocidade);
                }
            }
        }

        // Do ponto até a caixa. Zero dentro dela.
        private static float Distancia(Bounds caixa, Vector2 ponto)
        {
            float x = Mathf.Max(0f, Mathf.Abs(ponto.x - caixa.center.x) - caixa.extents.x);
            float y = Mathf.Max(0f, Mathf.Abs(ponto.y - caixa.center.y) - caixa.extents.y);
            return Mathf.Sqrt(x * x + y * y);
        }
    }
}
