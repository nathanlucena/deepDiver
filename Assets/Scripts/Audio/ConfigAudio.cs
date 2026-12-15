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

        public float VolumeDosEfeitos => volumeDosEfeitos;
        public float VolumeDoGolpe => volumeDoGolpe;
    }
}
