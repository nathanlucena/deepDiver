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

        [Tooltip("Largura da área da fase em pixels da arte, com a parte das paredes que sempre aparece.")]
        [SerializeField, Min(1)] private int larguraEmPixels = 176;

        [Tooltip("Altura da área da fase em pixels da arte, com a faixa do HUD e os 4 andares.")]
        [SerializeField, Min(1)] private int alturaEmPixels = 320;

        [Tooltip("Faixa no topo da área da fase reservada ao HUD, em pixels da arte. A água continua desenhada nela, " +
                 "mas o mergulhador e os peixes não entram.")]
        [SerializeField, Min(0)] private int alturaDoHudEmPixels = 40;

        [Tooltip("Parte de cada parede que fica dentro da área da fase, em pixels da arte. Em 9:16 a câmera mostra 2 a mais.")]
        [SerializeField, Min(1)] private int paredeEmPixels = 6;

        [Tooltip("Desenho que existe embaixo da área da fase, em pixels da arte. Em telas mais altas a câmera mostra " +
                 "só até o fim dele, e o resto da sobra vai para cima.")]
        [SerializeField, Min(0)] private int sobraEmbaixoEmPixels = 80;

        [Tooltip("Centro da área da fase no mundo, em unidades.")]
        [SerializeField] private Vector2 centro = Vector2.zero;

        public int PixelsPorUnidade => pixelsPorUnidade;
        public float LarguraEmUnidades => (float)larguraEmPixels / pixelsPorUnidade;
        public float AlturaEmUnidades => (float)alturaEmPixels / pixelsPorUnidade;
        public float SobraEmbaixo => (float)sobraEmbaixoEmPixels / pixelsPorUnidade;
        public Vector2 Centro => centro;

        /// <summary>Altura no mundo do limite de cima da água, logo abaixo da faixa do HUD.</summary>
        public float TopoDaAgua => centro.y + AlturaEmUnidades * 0.5f - (float)alturaDoHudEmPixels / pixelsPorUnidade;

        /// <summary>Distância entre as faces de dentro das duas paredes.</summary>
        public float LarguraEntreParedes => LarguraEmUnidades - 2f * paredeEmPixels / pixelsPorUnidade;
    }
}
