using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Hud
{
    /// <summary>Medidas do HUD em pixels da arte, contadas do canto de cima, à esquerda.</summary>
    public static class PixelDaArte
    {
        /// <summary>Unidades do Canvas em 1 pixel da arte.</summary>
        public const float Unidades = 2f;

        /// <summary>Põe a peça no lugar, no tamanho do desenho dela.</summary>
        public static void Posicionar(Image peca, int x, int y)
        {
            RectTransform lugar = peca.rectTransform;
            lugar.sizeDelta = peca.sprite.rect.size * Unidades;
            lugar.anchoredPosition = new Vector2(x, -y) * Unidades;
        }
    }
}
