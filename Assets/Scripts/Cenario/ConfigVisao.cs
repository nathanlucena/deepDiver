using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Quanto a água escurece e turva a cada ciclo de 4 profundidades (DIVE-80). O degrau é o ciclo: 0 nas
    /// profundidades 1 a 4, 1 nas 5 a 8, e assim por diante. Cada degrau soma um pouco, até o teto.
    /// </summary>
    [CreateAssetMenu(fileName = "ConfigVisao", menuName = "DeepDiver/Config da visão")]
    public class ConfigVisao : ScriptableObject
    {
        [Header("Escuridão")]
        [Tooltip("Parte do brilho da tela que some a cada degrau. 0,12 = 12%.")]
        [SerializeField, Range(0f, 1f)] private float escuridaoPorDegrau = 0.12f;

        [Tooltip("A escuridão não passa disto (chega nela na profundidade 29).")]
        [SerializeField, Range(0f, 1f)] private float tetoDaEscuridao = 0.8f;

        [SerializeField] private Color corDaEscuridao = new Color(0.02f, 0.03f, 0.08f);

        [Header("Água turva (no lugar do desfoque)")]
        [Tooltip("Opacidade do véu turvo somada a cada degrau: tira contraste, como água suja, sem borrar o pixel.")]
        [SerializeField, Range(0f, 1f)] private float turvoPorDegrau = 0.025f;

        [Tooltip("Baixo, para nunca esconder os peixes.")]
        [SerializeField, Range(0f, 1f)] private float tetoDoTurvo = 0.15f;

        [Tooltip("Escura: em linear, uma cor clara acende o fundo e anula a escuridão.")]
        [SerializeField] private Color corDoTurvo = new Color(0.1f, 0.2f, 0.28f);

        [Header("Troca de degrau")]
        [Tooltip("Segundos da passagem de um degrau ao outro, junto com a troca de profundidade.")]
        [SerializeField, Min(0.01f)] private float tempoDaTroca = 0.6f;

        public Color CorDaEscuridao => corDaEscuridao;
        public Color CorDoTurvo => corDoTurvo;
        public float TempoDaTroca => tempoDaTroca;

        /// <summary>
        /// Parte do brilho da tela que some no degrau, com o redutor da lanterna (0 = sem, 0,25 a 0,75 na loja).
        /// Para a opacidade do véu, passe pelo OpacidadeEmLinear.
        /// </summary>
        public float Escuridao(int degrau, float redutor = 0f) =>
            Mathf.Min(Mathf.Max(0, degrau) * escuridaoPorDegrau, tetoDaEscuridao) * (1f - Mathf.Clamp01(redutor));

        /// <summary>
        /// Opacidade que tira a parte dada do brilho visto. O projeto mistura em espaço linear, em que um véu preto
        /// de 60% parece só 34% mais escuro.
        /// </summary>
        public static float OpacidadeEmLinear(float escuridao) =>
            1f - Mathf.Pow(1f - Mathf.Clamp01(escuridao), 2.2f);

        /// <summary>Opacidade do véu turvo no degrau, com o redutor da máscara.</summary>
        public float Turvo(int degrau, float redutor = 0f) =>
            Mathf.Min(Mathf.Max(0, degrau) * turvoPorDegrau, tetoDoTurvo) * (1f - Mathf.Clamp01(redutor));
    }
}
