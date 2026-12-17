using System;
using System.Collections.Generic;
using DeepDiver.Peixes;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>Peixes de uma fase: quantos são, de que tipos, onde e em que ritmo nascem.</summary>
    [CreateAssetMenu(fileName = "ConfigFase", menuName = "DeepDiver/Config dos peixes da fase")]
    public class ConfigFase : ScriptableObject
    {
        [Serializable]
        public struct GrupoDePeixes
        {
            [Tooltip("Prefab do tipo de peixe.")]
            public Peixe tipo;

            [Tooltip("Quantos peixes deste tipo a fase tem no total, do começo ao fim.")]
            [Min(0)] public int quantidade;

            [Tooltip("Andares em que ele pode nascer. O 1 é o do topo.")]
            public int[] andares;
        }

        [Tooltip("Uma linha por tipo. A soma das quantidades é o total de peixes da fase.")]
        [SerializeField] private GrupoDePeixes[] peixes = Array.Empty<GrupoDePeixes>();

        [Header("Ritmo")]
        [Tooltip("Quantos peixes já estão na água quando a fase começa, sem aviso.")]
        [SerializeField, Min(0)] private int peixesNoInicio = 5;

        [Tooltip("Máximo de peixes ao mesmo tempo na fase, contando o que está em aviso.")]
        [SerializeField, Min(1)] private int maximoDeVivos = 6;

        [Tooltip("Máximo de peixes ao mesmo tempo num andar, contando o que está em aviso. " +
                 "Com mais de 2, as alturas ficam mais próximas.")]
        [SerializeField, Min(1)] private int maximoPorAndar = 2;

        [Tooltip("Segundos, no mínimo, entre um nascimento e o seguinte. Inclui o tempo do aviso.")]
        [SerializeField, Min(0f)] private float intervaloEntreNascimentos = 2f;

        [Tooltip("Segundos de bolhas antes de o peixe aparecer.")]
        [SerializeField, Min(0f)] private float tempoDeAviso = 1f;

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

        public IReadOnlyList<GrupoDePeixes> Peixes => peixes;
        public int PeixesNoInicio => peixesNoInicio;
        public int MaximoDeVivos => maximoDeVivos;
        public int MaximoPorAndar => maximoPorAndar;
        public float IntervaloEntreNascimentos => intervaloEntreNascimentos;
        public float TempoDeAviso => tempoDeAviso;
        public float TempoParaSurgir => tempoParaSurgir;
        public float TempoParaReagir => tempoParaReagir;
        public float FolgaEntrePeixes => folgaEntrePeixes;
        public float DiferencaDeAltura => diferencaDeAltura;
    }
}
