using System;
using System.Collections.Generic;
using DeepDiver.Peixes;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>Peixes com que a fase começa.</summary>
    [CreateAssetMenu(fileName = "ConfigFase", menuName = "DeepDiver/Config dos peixes da fase")]
    public class ConfigFase : ScriptableObject
    {
        [Serializable]
        public struct GrupoDePeixes
        {
            [Tooltip("Andar em que nascem. O 1 é o do topo.")]
            [Min(1)] public int andar;

            [Tooltip("Prefab do tipo de peixe.")]
            public Peixe tipo;

            [Min(0)] public int quantidade;
        }

        [SerializeField] private GrupoDePeixes[] peixes = Array.Empty<GrupoDePeixes>();

        [Tooltip("Espaço livre mínimo entre dois peixes ao nascer, em unidades.")]
        [SerializeField, Min(0f)] private float folgaEntrePeixes = 0.2f;

        [Tooltip("Distância mínima entre o mergulhador e um peixe que nasce no andar dele, em unidades.")]
        [SerializeField, Min(0f)] private float distanciaDoMergulhador = 2.5f;

        [Tooltip("Diferença mínima de altura entre dois peixes que nascem no mesmo andar, em unidades. " +
                 "Se não couberem todos, ela diminui.")]
        [SerializeField, Min(0f)] private float diferencaDeAltura = 0.6f;

        public IReadOnlyList<GrupoDePeixes> Peixes => peixes;
        public float FolgaEntrePeixes => folgaEntrePeixes;
        public float DistanciaDoMergulhador => distanciaDoMergulhador;
        public float DiferencaDeAltura => diferencaDeAltura;
    }
}
