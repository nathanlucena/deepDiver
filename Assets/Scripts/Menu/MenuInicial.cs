using System;
using DeepDiver.Audio;
using DeepDiver.Hud;
using DeepDiver.Interface;
using DeepDiver.Telas;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Menu
{
    /// <summary>
    /// Menu da praia. Ao tocar em Jogar, ele para de receber toque na hora, sobe e fica transparente.
    /// O que vem depois não é com ele: quem cuida da passagem para a fase escuta o AoJogar. A loja e o painel de som
    /// abrem por cima e escondem o bloco enquanto estão abertos.
    /// </summary>
    [RequireComponent(typeof(CanvasGroup))]
    public class MenuInicial : MonoBehaviour
    {
        [SerializeField] private Botao jogar;
        [SerializeField] private Botao botaoDaLoja;
        [SerializeField] private Botao botaoDoSom;
        [SerializeField] private TelaDaLoja loja;
        [SerializeField] private TelaDoSom som;

        [Header("Ícone do botão de som")]
        [SerializeField] private SaidaDeSom saida;
        [SerializeField] private Image iconeDoSom;
        [SerializeField] private Sprite iconeComSom;

        [Tooltip("Com os dois volumes em 0.")]
        [SerializeField] private Sprite iconeMudo;

        [Header("Ao jogar")]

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

        private void Awake()
        {
            grupo = GetComponent<CanvasGroup>();
            lugar = (RectTransform)transform;
            partida = lugar.anchoredPosition;
        }

        private void OnEnable()
        {
            jogar.AoApertar += Jogar;
            botaoDaLoja.AoApertar += AbrirLoja;
            botaoDoSom.AoApertar += AbrirSom;
        }

        private void OnDisable()
        {
            jogar.AoApertar -= Jogar;
            botaoDaLoja.AoApertar -= AbrirLoja;
            botaoDoSom.AoApertar -= AbrirSom;
        }

        // Um segundo dedo pode soltar outro botão com o menu já fechado: só o primeiro vale.
        private bool Livre => !sumindo && loja.Fechada && som.Fechada;

        private void AbrirLoja()
        {
            if (Livre)
            {
                loja.Abrir();
            }
        }

        private void AbrirSom()
        {
            if (Livre)
            {
                som.Abrir();
            }
        }

        private void Jogar()
        {
            if (!Livre)
            {
                return;
            }
            sumindo = true;
            grupo.blocksRaycasts = false;
            AoJogar?.Invoke();
        }

        private void Update()
        {
            bool mudo = saida.VolumeDosEfeitos.Porcentagem == 0 && saida.VolumeDoAmbiente.Porcentagem == 0;
            iconeDoSom.sprite = mudo ? iconeMudo : iconeComSom;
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
            }
        }
    }
}
