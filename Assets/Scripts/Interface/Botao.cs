using System;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace DeepDiver.Interface
{
    /// <summary>
    /// Botão de pixel art: troca a imagem enquanto o dedo está nele e vale quando o dedo solta.
    /// Se o dedo sair antes, se ele estiver rolando a lista em que o botão está, ou se o sistema interromper o toque,
    /// não vale.
    /// </summary>
    [RequireComponent(typeof(Image))]
    public class Botao : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler
    {
        [SerializeField] private Sprite normal;
        [SerializeField] private Sprite pressionado;

        [Tooltip("O texto ou o ícone, que desce com o botão. Vazio no botão em que o desenho pressionado já traz tudo.")]
        [SerializeField] private RectTransform conteudo;

        [Tooltip("Quanto o conteúdo desce com o botão pressionado, em unidades do Canvas.")]
        [SerializeField, Min(0f)] private float descida = 2f;

        private Image imagem;
        private Vector2 lugarDoConteudo;
        private int? dedo;
        private bool preso;

        public event Action AoApertar;

        /// <summary>
        /// Mostra o botão pressionado mesmo sem dedo, como o que abriu a tela que está por cima dele.
        /// </summary>
        public bool Preso
        {
            get => preso;
            set
            {
                preso = value;
                Seguir(dedo);
            }
        }

        private void Awake()
        {
            imagem = GetComponent<Image>();
            if (conteudo != null)
            {
                lugarDoConteudo = conteudo.anchoredPosition;
            }
        }

        private void OnDisable() => Seguir(null);

        public void OnPointerDown(PointerEventData toque)
        {
            if (dedo == null && toque.button == PointerEventData.InputButton.Left)
            {
                Seguir(toque.pointerId);
            }
        }

        public void OnPointerExit(PointerEventData toque)
        {
            if (dedo == toque.pointerId)
            {
                Seguir(null);
            }
        }

        public void OnPointerUp(PointerEventData toque)
        {
            if (dedo != toque.pointerId || toque.button != PointerEventData.InputButton.Left)
            {
                return;
            }
            Seguir(null);
            // Numa lista que rola, o botão anda com o dedo: sem isto, rolar apertaria.
            bool rolando = toque.dragging && toque.pointerDrag != null && toque.pointerDrag != gameObject;
            if (!rolando && !ToqueInterrompido.Conferir(toque))
            {
                AoApertar?.Invoke();
            }
        }

        private void Seguir(int? novo)
        {
            dedo = novo;
            bool embaixo = novo.HasValue || preso;
            imagem.sprite = embaixo ? pressionado : normal;
            if (conteudo != null)
            {
                conteudo.anchoredPosition = lugarDoConteudo + (embaixo ? Vector2.down * descida : Vector2.zero);
            }
        }
    }
}
