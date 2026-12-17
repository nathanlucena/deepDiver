using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>Raio de luz que balança devagar para os lados e muda um pouco de brilho.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class BalancoDaLuz : MonoBehaviour
    {
        private const float PixelsPorUnidade = 16f;

        [Tooltip("Quanto ele anda para cada lado, em pixels da arte.")]
        [SerializeField, Min(0f)] private float amplitudeEmPixels = 4f;

        [Tooltip("Segundos de uma ida e volta.")]
        [SerializeField, Min(0.1f)] private float periodo = 8f;

        // A Unity mistura a transparência em cor linear, e a arte foi feita em cor comum: sem diminuir,
        // o raio fica mais claro que o desenho.
        [Tooltip("Força do raio no ponto mais forte. Com 0,6 a cor fica próxima da arte aprovada.")]
        [SerializeField, Range(0f, 1f)] private float forca = 0.6f;

        [Tooltip("Parte do brilho que some no ponto mais fraco.")]
        [SerializeField, Range(0f, 1f)] private float variacaoDoBrilho = 0.3f;

        private SpriteRenderer desenho;
        private Vector3 origem;

        private void Awake()
        {
            desenho = GetComponent<SpriteRenderer>();
            origem = transform.localPosition;
        }

        private void Update()
        {
            // A posição entra na conta para cada raio estar num ponto diferente do balanço.
            float angulo = Time.time / periodo * 2f * Mathf.PI + origem.x;
            // Anda de pixel em pixel, para não tremer contra a grade da arte.
            float deslocamento = Mathf.Round(Mathf.Sin(angulo) * amplitudeEmPixels) / PixelsPorUnidade;
            transform.localPosition = origem + new Vector3(deslocamento, 0f, 0f);
            float brilho = forca * (1f - variacaoDoBrilho * 0.5f * (1f + Mathf.Cos(angulo)));
            desenho.color = new Color(1f, 1f, 1f, brilho);
        }
    }
}
