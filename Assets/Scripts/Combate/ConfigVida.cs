using UnityEngine;

namespace DeepDiver.Combate
{
    [CreateAssetMenu(fileName = "ConfigVida", menuName = "DeepDiver/Config de vida")]
    public class ConfigVida : ScriptableObject
    {
        [Tooltip("Quantos golpes aguenta: cada dano tira 1.")]
        [SerializeField, Min(1)] private int vidaMaxima = 3;

        [Tooltip("Segundos sem levar dano depois de um golpe. Ele pisca durante esse tempo.")]
        [SerializeField, Min(0f)] private float tempoInvulneravel = 1f;

        [Tooltip("Segundos entre aparecer e sumir enquanto pisca.")]
        [SerializeField, Min(0.02f)] private float intervaloPiscar = 0.1f;

        public int VidaMaxima => vidaMaxima;
        public float TempoInvulneravel => tempoInvulneravel;
        public float IntervaloPiscar => intervaloPiscar;
    }
}
