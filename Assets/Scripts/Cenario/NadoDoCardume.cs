using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Cardume do fundo: atravessa a tela devagar, some atrás de uma parede e volta pela outra.
    /// Também leva as nuvens da praia. É só desenho. Segue o tempo do jogo: na pausa, para junto.
    /// </summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class NadoDoCardume : MonoBehaviour
    {
        private const float PixelsPorUnidade = 16f;

        [Tooltip("Pixels da arte por segundo. Negativo nada para a esquerda, com o desenho espelhado.")]
        [SerializeField] private float velocidadeEmPixels = 6f;

        [Tooltip("Do centro da fase até onde ele dá a volta, em pixels da arte. " +
                 "Precisa passar da parede: ali ele troca de lado escondido.")]
        [SerializeField, Min(1f)] private float alcanceEmPixels = 110f;

        [Tooltip("Quanto ele sobe e desce enquanto nada, em pixels da arte.")]
        [SerializeField, Min(0f)] private float ondaEmPixels = 1f;

        [Tooltip("Segundos de uma subida e descida.")]
        [SerializeField, Min(0.1f)] private float periodoDaOnda = 9f;

        private Vector3 origem;

        private void Awake()
        {
            origem = transform.localPosition;
        }

        // O desenho olha para a direita.
        private void OnValidate()
        {
            GetComponent<SpriteRenderer>().flipX = velocidadeEmPixels < 0f;
        }

        private void Update()
        {
            float percorrido = origem.x * PixelsPorUnidade + velocidadeEmPixels * Time.time;
            float x = Mathf.Repeat(percorrido + alcanceEmPixels, 2f * alcanceEmPixels) - alcanceEmPixels;
            // A altura entra na conta para cada cardume estar num ponto diferente da onda.
            float y = ondaEmPixels * Mathf.Sin(Time.time / periodoDaOnda * 2f * Mathf.PI + origem.y);
            // Anda de pixel em pixel, para não tremer contra a grade da arte.
            transform.localPosition = new Vector3(
                Mathf.Round(x) / PixelsPorUnidade, origem.y + Mathf.Round(y) / PixelsPorUnidade, origem.z);
        }
    }
}
