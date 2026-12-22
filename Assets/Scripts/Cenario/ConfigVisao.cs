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
        [Tooltip("Opacidade do véu escuro somada a cada degrau. 0,06 = 6%.")]
        [SerializeField, Range(0f, 1f)] private float escuridaoPorDegrau = 0.06f;

        [Tooltip("A escuridão não passa disto (perto da profundidade 40).")]
        [SerializeField, Range(0f, 1f)] private float tetoDaEscuridao = 0.6f;

        [SerializeField] private Color corDaEscuridao = new Color(0.02f, 0.03f, 0.08f);

        [Header("Água turva (no lugar do desfoque)")]
        [Tooltip("Opacidade do véu claro somada a cada degrau: tira contraste, como água suja, sem borrar o pixel.")]
        [SerializeField, Range(0f, 1f)] private float turvoPorDegrau = 0.025f;

        [Tooltip("Baixo, para nunca esconder os peixes.")]
        [SerializeField, Range(0f, 1f)] private float tetoDoTurvo = 0.15f;

        [SerializeField] private Color corDoTurvo = new Color(0.45f, 0.62f, 0.68f);

        [Header("Troca de degrau")]
        [Tooltip("Segundos da passagem de um degrau ao outro, junto com a troca de profundidade.")]
        [SerializeField, Min(0.01f)] private float tempoDaTroca = 0.6f;

        public Color CorDaEscuridao => corDaEscuridao;
        public Color CorDoTurvo => corDoTurvo;
        public float TempoDaTroca => tempoDaTroca;

        /// <summary>Opacidade do véu escuro no degrau, com o redutor da lanterna (0 = sem, 0,25 a 0,75 na loja).</summary>
        public float Escuridao(int degrau, float redutor = 0f) =>
            Mathf.Min(Mathf.Max(0, degrau) * escuridaoPorDegrau, tetoDaEscuridao) * (1f - Mathf.Clamp01(redutor));

        /// <summary>Opacidade do véu turvo no degrau, com o redutor da máscara.</summary>
        public float Turvo(int degrau, float redutor = 0f) =>
            Mathf.Min(Mathf.Max(0, degrau) * turvoPorDegrau, tetoDoTurvo) * (1f - Mathf.Clamp01(redutor));
    }
}
