using UnityEngine;

namespace DeepDiver.Audio
{
    [CreateAssetMenu(fileName = "ConfigAudio", menuName = "DeepDiver/Config do áudio")]
    public class ConfigAudio : ScriptableObject
    {
        [Tooltip("Volume de todos os efeitos: movimento, combate, pérola, vitória e derrota.")]
        [SerializeField, Range(0f, 1f)] private float volumeDosEfeitos = 0.8f;

        [Tooltip("Volume do golpe de ar da faca em relação aos outros efeitos. Ele toca junto do som de acerto.")]
        [SerializeField, Range(0f, 1f)] private float volumeDoGolpe = 0.35f;

        [Tooltip("Volume do som de água ao fundo. Não depende do volume dos efeitos.")]
        [SerializeField, Range(0f, 1f)] private float volumeDoAmbiente = 0.35f;

        [Tooltip("Segundos que o som de água levaria para ir do silêncio ao volume máximo. Suaviza o começo e a derrota.")]
        [SerializeField, Min(0.1f)] private float tempoDeTransicao = 3f;

        public float VolumeDosEfeitos => volumeDosEfeitos;
        public float VolumeDoGolpe => volumeDoGolpe;
        public float VolumeDoAmbiente => volumeDoAmbiente;
        public float TempoDeTransicao => tempoDeTransicao;
    }
}
