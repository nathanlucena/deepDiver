using UnityEngine;

namespace DeepDiver.Cartas
{
    /// <summary>
    /// Valores das seis cartas do baú, um por nível (I a V), e as regras do sorteio. Quem aplica cada carta lê daqui.
    /// </summary>
    [CreateAssetMenu(fileName = "ConfigCartas", menuName = "DeepDiver/Config das cartas")]
    public class ConfigCartas : ScriptableObject
    {
        public const int NivelMaximo = 5;

        [Header("Sorteio")]
        [Tooltip("Cartas oferecidas em cada baú. Com menos cartas possíveis, oferece as que houver.")]
        [SerializeField, Min(1)] private int cartasPorBau = 3;

        [Tooltip("Profundidades por nível do teto: o baú da profundidade 4 oferece até o I, o da 8 até o II, e " +
                 "assim por diante, até o V.")]
        [SerializeField, Min(1)] private int profundidadesPorNivel = 4;

        [Header("Coração de Coral")]
        [Tooltip("Corações a mais na vida máxima, do nível I ao V.")]
        [SerializeField] private int[] vidaAMais = { 1, 2, 3, 4, 5 };

        [Tooltip("Corações curados ao escolher a carta, em qualquer nível.")]
        [SerializeField, Min(0)] private int curaAoEscolher = 1;

        [Tooltip("Vida máxima, somando a roupa e a carta. Acima disso, a carta só cura.")]
        [SerializeField, Min(1)] private int tetoDeVida = 10;

        [Header("Maré Rápida")]
        [Tooltip("Parte da recarga do arpão que sai, do nível I ao V. 0,2 = recarga 20% menor.")]
        [SerializeField] private float[] recargaAMenos = { 0.1f, 0.2f, 0.3f, 0.4f, 0.5f };

        [Header("Concha Ímã")]
        [Tooltip("Raio do ímã em corpos do mergulhador (a altura dele), do nível I ao V. 0 = metade da largura do andar.")]
        [SerializeField] private float[] raioDoIma = { 0.5f, 1f, 1.5f, 2.5f, 0f };

        [Tooltip("Unidades por segundo da pérola puxada pelo ímã.")]
        [SerializeField, Min(0.1f)] private float velocidadeDoIma = 10f;

        [Header("Bolha Escudo")]
        [Tooltip("Segundos para o escudo voltar depois de bloquear um golpe, do nível I ao V.")]
        [SerializeField] private float[] recargaDoEscudo = { 30f, 25f, 20f, 15f, 10f };

        [Header("Guelras")]
        [Tooltip("Quanto o oxigênio dura a mais, do nível I ao V. O gasto é dividido por (1 + bônus).")]
        [SerializeField] private float[] oxigenioAMais = { 0.15f, 0.3f, 0.45f, 0.6f, 0.75f };

        [Header("Ostra da Sorte")]
        [Tooltip("Somado à chance da pérola dupla do combo, do nível I ao V.")]
        [SerializeField] private float[] duplaAMais = { 0.1f, 0.2f, 0.3f, 0.4f, 0.5f };

        public int CartasPorBau => cartasPorBau;
        public int CuraAoEscolher => curaAoEscolher;
        public int TetoDeVida => tetoDeVida;
        public float VelocidadeDoIma => velocidadeDoIma;

        /// <summary>O maior nível que o baú da profundidade cumprida oferece, de 1 a 5.</summary>
        public int TetoDoBau(int profundidadeCumprida) =>
            Mathf.Clamp(profundidadeCumprida / profundidadesPorNivel, 1, NivelMaximo);

        // Nível 0 (sem a carta) vale o neutro; os outros leem a lista.
        public int VidaAMais(int nivel) => nivel <= 0 ? 0 : vidaAMais[Indice(nivel)];
        public float RecargaAMenos(int nivel) => nivel <= 0 ? 0f : recargaAMenos[Indice(nivel)];
        public float RaioDoIma(int nivel) => nivel <= 0 ? 0f : raioDoIma[Indice(nivel)];
        public float RecargaDoEscudo(int nivel) => nivel <= 0 ? 0f : recargaDoEscudo[Indice(nivel)];
        public float OxigenioAMais(int nivel) => nivel <= 0 ? 0f : oxigenioAMais[Indice(nivel)];
        public float DuplaAMais(int nivel) => nivel <= 0 ? 0f : duplaAMais[Indice(nivel)];

        private static int Indice(int nivel) => Mathf.Clamp(nivel, 1, NivelMaximo) - 1;
    }
}
