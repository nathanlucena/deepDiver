using System;
using DeepDiver.Hud;
using DeepDiver.Interface;
using UnityEngine;

namespace DeepDiver.Menu
{
    /// <summary>
    /// Menu da praia. Ao tocar em Jogar, ele para de receber toque na hora, sobe e fica transparente.
    /// O que vem depois não é com ele: quem cuida da passagem para a fase escuta o AoJogar e o AoSumir.
    /// </summary>
    [RequireComponent(typeof(CanvasGroup))]
    public class MenuInicial : MonoBehaviour
    {
        [SerializeField] private Botao jogar;
        [SerializeField] private ControleDeVolume[] volumes;

        [Tooltip("Segundos até o menu sumir.")]
        [SerializeField, Min(0.01f)] private float tempoParaSumir = 0.25f;

        [Tooltip("Quanto ele sobe ao sumir, em pixels da arte.")]
        [SerializeField, Min(0)] private int subida = 12;

        private CanvasGroup grupo;
        private RectTransform lugar;
        private Vector2 partida;
        private bool sumindo;
        private float tempo;

        /// <summary>Dispara uma vez, no instante em que o jogador solta o Jogar.</summary>
        public event Action AoJogar;

        /// <summary>Dispara uma vez, quando o menu acaba de sumir.</summary>
        public event Action AoSumir;

        public float TempoParaSumir => tempoParaSumir;

        private void Awake()
        {
            grupo = GetComponent<CanvasGroup>();
            lugar = (RectTransform)transform;
            partida = lugar.anchoredPosition;
        }

        private void OnEnable() => jogar.AoApertar += Jogar;

        private void OnDisable() => jogar.AoApertar -= Jogar;

        private void Jogar()
        {
            if (sumindo)
            {
                return;
            }
            sumindo = true;
            grupo.blocksRaycasts = false;
            // O dedo que já estava num volume também para de valer, e a escolha dele fica guardada.
            foreach (ControleDeVolume volume in volumes)
            {
                volume.enabled = false;
            }
            AoJogar?.Invoke();
        }

        private void Update()
        {
            if (!sumindo)
            {
                return;
            }
            tempo += Time.unscaledDeltaTime;
            float parte = Mathf.Clamp01(tempo / tempoParaSumir);
            grupo.alpha = 1f - parte;
            lugar.anchoredPosition = partida + Vector2.up * (Mathf.Round(subida * parte * parte) * PixelDaArte.Unidades);
            if (parte >= 1f)
            {
                gameObject.SetActive(false);
                AoSumir?.Invoke();
            }
        }
    }
}
