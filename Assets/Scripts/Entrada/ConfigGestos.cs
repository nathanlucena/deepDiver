using UnityEngine;

namespace DeepDiver.Entrada
{
    [CreateAssetMenu(fileName = "ConfigGestos", menuName = "DeepDiver/Config dos gestos")]
    public class ConfigGestos : ScriptableObject
    {
        [Tooltip("Distância mínima do dedo, em polegadas, para contar como deslize. Abaixo disso é toque.")]
        [SerializeField, Min(0.01f)] private float distanciaMinimaPolegadas = 0.2f;

        [Tooltip("Pontos por polegada usados quando o aparelho não informa o valor (Screen.dpi = 0).")]
        [SerializeField, Min(1f)] private float dpiPadrao = 320f;

        /// <summary>
        /// Distância mínima em pixels na tela dada. Medir em polegadas faz o gesto ter o
        /// mesmo tamanho no dedo em telas de resoluções diferentes.
        /// </summary>
        public float DistanciaMinimaEmPixels(float dpi)
        {
            return distanciaMinimaPolegadas * (dpi > 0f ? dpi : dpiPadrao);
        }
    }
}
