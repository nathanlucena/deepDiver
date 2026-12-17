using System;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace DeepDiver.Interface
{
    /// <summary>
    /// Botão de pixel art: troca a imagem enquanto o dedo está nele e vale quando o dedo solta.
    /// Se o dedo sair antes, ou se o sistema interromper o toque, não vale.
    /// </summary>
    [RequireComponent(typeof(Image))]
    public class Botao : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler
    {
        [SerializeField] private Sprite normal;
        [SerializeField] private Sprite pressionado;

        [Tooltip("O texto ou o ícone, que desce com o botão.")]
        [SerializeField] private RectTransform conteudo;

        [Tooltip("Quanto o conteúdo desce com o botão pressionado, em unidades do Canvas.")]
        [SerializeField, Min(0f)] private float descida = 2f;

        private Image imagem;
        private Vector2 lugarDoConteudo;
        private int? dedo;

        public event Action AoApertar;

        private void Awake()
        {
            imagem = GetComponent<Image>();
            lugarDoConteudo = conteudo.anchoredPosition;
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
            if (!ToqueInterrompido.Conferir(toque))
            {
                AoApertar?.Invoke();
            }
        }

        private void Seguir(int? novo)
        {
            dedo = novo;
            imagem.sprite = novo.HasValue ? pressionado : normal;
            conteudo.anchoredPosition = lugarDoConteudo + (novo.HasValue ? Vector2.down * descida : Vector2.zero);
        }
    }
}
