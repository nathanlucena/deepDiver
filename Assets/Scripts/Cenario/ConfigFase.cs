using System;
using System.Collections.Generic;
using DeepDiver.Peixes;
using UnityEngine;
using UnityEngine.Serialization;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Peixes da partida: de que tipos, onde e em que ritmo nascem, e quantos derrotar em cada profundidade
    /// para descer. Os peixes nascem sem fim; quem acaba com a partida é a morte do mergulhador.
    /// </summary>
    [CreateAssetMenu(fileName = "ConfigFase", menuName = "DeepDiver/Config dos peixes da fase")]
    public class ConfigFase : ScriptableObject
    {
        [Serializable]
        public struct GrupoDePeixes
        {
            [Tooltip("Prefab do tipo de peixe.")]
            public Peixe tipo;

            [Tooltip("Chance deste tipo em cada nascimento, contra a soma dos pesos das linhas. Com 0, ele não nasce.")]
            [FormerlySerializedAs("quantidade")]
            [Min(0)] public int peso;

            [Tooltip("Posições na tela em que ele pode nascer, de 1 (o andar do topo) a 4 (o do fundo). " +
                     "Depois de uma descida, a posição vale para o andar que estiver nela.")]
            public int[] andares;

            [Tooltip("Andar da partida a partir do qual ele aparece: o andar 1 é o do topo no começo, e cada descida " +
                     "soma 1. Só nasce depois que o mergulhador chega a esse andar, e nunca num andar acima dele. " +
                     "Com 0 ou 1, nasce desde o começo.")]
            [Min(0)] public int andarMinimo;

            [Tooltip("Máximo deste tipo ao mesmo tempo, contando o que está em aviso. Com 0, sem limite próprio.")]
            [Min(0)] public int limiteDeVivos;
        }

        [Tooltip("Uma linha por tipo. O peso de cada linha é a chance dela em cada nascimento.")]
        [SerializeField] private GrupoDePeixes[] peixes = Array.Empty<GrupoDePeixes>();

        [Header("Ritmo")]
        [Tooltip("Quantos peixes já estão na água quando a fase começa, sem aviso.")]
        [SerializeField, Min(0)] private int peixesNoInicio = 5;

        [Tooltip("Máximo de peixes ao mesmo tempo na fase, na profundidade 1, contando o que está em aviso.")]
        [SerializeField, Min(1)] private int maximoDeVivos = 10;

        [Tooltip("Quanto o máximo de peixes ao mesmo tempo cresce a cada ciclo de profundidades. O ciclo é o da cota.")]
        [SerializeField, Min(0)] private int aumentoDeVivosPorCiclo = 1;

        [Tooltip("O máximo de peixes ao mesmo tempo nunca passa disto. Na prática, o Maximo Por Andar vezes os " +
                 "andares também limita.")]
        [SerializeField, Min(1)] private int tetoDeVivos = 12;

        [Tooltip("Máximo de peixes ao mesmo tempo num andar, contando o que está em aviso. " +
                 "Com mais de 2, as alturas ficam mais próximas.")]
        [SerializeField, Min(1)] private int maximoPorAndar = 3;

        [Tooltip("Segundos, no mínimo, entre um nascimento e o seguinte. Inclui o tempo do aviso.")]
        [SerializeField, Min(0f)] private float intervaloEntreNascimentos = 1.2f;

        [Tooltip("Segundos de bolhas antes de o peixe aparecer.")]
        [SerializeField, Min(0f)] private float tempoDeAviso = 0.7f;

        [Tooltip("Segundos que o desenho do peixe leva para ficar opaco. O colisor vale desde o começo.")]
        [SerializeField, Min(0f)] private float tempoParaSurgir = 0.25f;

        [Header("Lugar")]
        [Tooltip("Nenhum peixe nasce onde o mergulhador possa encostar nele antes destes segundos, seja qual for " +
                 "o movimento dos dois. Valores acima de 0,55 deixam o agressivo sem lugar no andar do mergulhador, " +
                 "quando ele está no meio.")]
        [SerializeField, Min(0f)] private float tempoParaReagir = 0.5f;

        [Tooltip("Espaço livre mínimo entre dois peixes ao nascer, em unidades.")]
        [SerializeField, Min(0f)] private float folgaEntrePeixes = 0.2f;

        [Tooltip("Diferença mínima de altura entre dois peixes que nascem no mesmo andar, em unidades. " +
                 "Se não couberem todos, ela diminui.")]
        [SerializeField, Min(0f)] private float diferencaDeAltura = 0.6f;

        [Header("Cota")]
        [Tooltip("Peixes a derrotar na profundidade 1 para descer.")]
        [SerializeField, Min(1)] private int cotaInicial = 10;

        [Tooltip("Quanto a cota cresce a cada ciclo de profundidades.")]
        [SerializeField, Min(0)] private int aumentoPorCiclo = 2;

        [Tooltip("Profundidades em cada ciclo. Com 4, as profundidades 1 a 4 têm a cota inicial, as 5 a 8 têm " +
                 "um aumento, e assim por diante.")]
        [SerializeField, Min(1)] private int profundidadesPorCiclo = 4;

        [Tooltip("A cota nunca passa disto.")]
        [SerializeField, Min(1)] private int tetoDaCota = 20;

        [Header("Descida")]
        [Tooltip("Segundos do cenário subindo um andar depois da cota, no relógio de verdade. O jogo fica parado " +
                 "enquanto isso.")]
        [SerializeField, Min(0.05f)] private float duracaoDaDescida = 0.6f;

        [Tooltip("Segundos sem levar dano depois de uma descida em que o mergulhador foi levado junto, do andar " +
                 "que saiu para o novo andar do topo. Contam no tempo do jogo, a partir de quando ele volta a " +
                 "andar. Ele pisca enquanto isso.")]
        [SerializeField, Min(0f)] private float protecaoDepoisDaDescida = 1f;

        [Header("Baú")]
        [Tooltip("O baú aparece ao cumprir a cota das profundidades múltiplas deste número. Até ele ser aberto, " +
                 "não nasce peixe novo.")]
        [SerializeField, Min(1)] private int profundidadesEntreBaus = 4;

        [Tooltip("Segundos do navio sumindo depois de o baú ser aberto. A descida vem em seguida.")]
        [SerializeField, Min(0f)] private float tempoDaSaidaDoNavio = 0.5f;

        public IReadOnlyList<GrupoDePeixes> Peixes => peixes;
        public int PeixesNoInicio => peixesNoInicio;
        public int MaximoPorAndar => maximoPorAndar;
        public float IntervaloEntreNascimentos => intervaloEntreNascimentos;
        public float TempoDeAviso => tempoDeAviso;
        public float TempoParaSurgir => tempoParaSurgir;
        public float TempoParaReagir => tempoParaReagir;
        public float FolgaEntrePeixes => folgaEntrePeixes;
        public float DiferencaDeAltura => diferencaDeAltura;
        public float DuracaoDaDescida => duracaoDaDescida;
        public float ProtecaoDepoisDaDescida => protecaoDepoisDaDescida;
        public int ProfundidadesEntreBaus => profundidadesEntreBaus;
        public float TempoDaSaidaDoNavio => tempoDaSaidaDoNavio;

        /// <summary>
        /// Ciclo da profundidade dada (a partir de 1): 0 no primeiro grupo de profundidades, 1 no seguinte, e
        /// assim por diante.
        /// </summary>
        public int CicloDaProfundidade(int profundidade) => (Mathf.Max(1, profundidade) - 1) / profundidadesPorCiclo;

        /// <summary>Máximo de peixes ao mesmo tempo na profundidade dada (a partir de 1).</summary>
        public int MaximoDeVivosNaProfundidade(int profundidade)
        {
            return Mathf.Min(maximoDeVivos + CicloDaProfundidade(profundidade) * aumentoDeVivosPorCiclo, tetoDeVivos);
        }

        /// <summary>Peixes a derrotar na profundidade dada (a partir de 1) para descer.</summary>
        public int CotaDaProfundidade(int profundidade)
        {
            return Mathf.Min(cotaInicial + CicloDaProfundidade(profundidade) * aumentoPorCiclo, tetoDaCota);
        }
    }
}
