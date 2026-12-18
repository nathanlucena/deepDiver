using UnityEngine;

namespace DeepDiver.Audio
{
    [CreateAssetMenu(fileName = "ConfigAudio", menuName = "DeepDiver/Config do áudio")]
    public class ConfigAudio : ScriptableObject
    {
        [Tooltip("Volume de todos os efeitos: movimento, combate, pérola, vitória e derrota. Vale até o jogador escolher outro no menu.")]
        [SerializeField, Range(0f, 1f)] private float volumeDosEfeitos = 0.8f;

        [Tooltip("Volume do golpe de ar da faca em relação aos outros efeitos. Ele toca junto do som de acerto.")]
        [SerializeField, Range(0f, 1f)] private float volumeDoGolpe = 0.35f;

        [Tooltip("Volume do som de água ao fundo. Não depende do volume dos efeitos. Vale até o jogador escolher outro no menu.")]
        [SerializeField, Range(0f, 1f)] private float volumeDoAmbiente = 0.35f;

        [Tooltip("Segundos que o som de água leva do silêncio ao volume dele, seja qual for. Suaviza o começo e a derrota.")]
        [SerializeField, Min(0.1f)] private float tempoDeTransicao = 1.05f;

        [Header("Pausa")]
        [Tooltip("Parte do volume do som de água que continua com o jogo pausado.")]
        [SerializeField, Range(0f, 1f)] private float ambienteNaPausa = 0.4f;

        [Tooltip("Segundos que o som de água leva para baixar na pausa e para voltar no Continuar.")]
        [SerializeField, Min(0.01f)] private float tempoParaAbafar = 0.3f;

        public float VolumeDosEfeitos => volumeDosEfeitos;
        public float VolumeDoGolpe => volumeDoGolpe;
        public float VolumeDoAmbiente => volumeDoAmbiente;
        public float TempoDeTransicao => tempoDeTransicao;
        public float AmbienteNaPausa => ambienteNaPausa;
        public float TempoParaAbafar => tempoParaAbafar;
    }
}
