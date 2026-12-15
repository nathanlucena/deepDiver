using UnityEngine;

namespace DeepDiver.Tela
{
    /// <summary>
    /// Dados de referência da fase: a unidade da pixel art (pixels por unidade)
    /// e o tamanho da área jogável que a câmera precisa mostrar inteira.
    /// </summary>
    [CreateAssetMenu(fileName = "ConfiguracaoFase", menuName = "DeepDiver/Configuração da fase")]
    public class ConfiguracaoFase : ScriptableObject
    {
        [Tooltip("Pixels da arte que cabem em 1 unidade do mundo. Use o mesmo valor no Pixels Per Unit dos sprites.")]
        [SerializeField, Min(1)] private int pixelsPorUnidade = 16;

        [Tooltip("Largura da área da fase em pixels da arte, de parede a parede.")]
        [SerializeField, Min(1)] private int larguraEmPixels = 176;

        [Tooltip("Altura da área da fase em pixels da arte, da superfície ao fundo (os 4 andares).")]
        [SerializeField, Min(1)] private int alturaEmPixels = 320;

        [Tooltip("Centro da área da fase no mundo, em unidades.")]
        [SerializeField] private Vector2 centro = Vector2.zero;

        public int PixelsPorUnidade => pixelsPorUnidade;
        public float LarguraEmUnidades => (float)larguraEmPixels / pixelsPorUnidade;
        public float AlturaEmUnidades => (float)alturaEmPixels / pixelsPorUnidade;
        public Vector2 Centro => centro;
    }
}
