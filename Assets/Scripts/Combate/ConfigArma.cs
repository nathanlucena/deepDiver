using UnityEngine;

namespace DeepDiver.Combate
{
    [CreateAssetMenu(fileName = "ConfigArma", menuName = "DeepDiver/Config da arma")]
    public class ConfigArma : ScriptableObject
    {
        [Tooltip("Largura e altura da área do golpe, em unidades.")]
        [SerializeField] private Vector2 tamanhoDoGolpe = new Vector2(1.3f, 0.9f);

        [Tooltip("Centro da área do golpe em relação ao mergulhador, com ele virado para a direita.")]
        [SerializeField] private Vector2 centroDoGolpe = new Vector2(0.65f, 0.125f);

        [Tooltip("Vida que cada golpe tira de cada alvo atingido.")]
        [SerializeField, Min(1)] private int dano = 1;

        [Tooltip("Segundos sem atingir ninguém depois de um golpe que tira vida, no tempo do jogo (para na pausa). " +
                 "Cartas e armas da loja multiplicam este valor na Arma.")]
        [SerializeField, Min(0f)] private float tempoDeRecarga = 0.5f;

        [Tooltip("A arma na mão do mergulhador, virada para a direita. O pivô fica na mão.")]
        [SerializeField] private Sprite desenho;

        [Tooltip("Coluna do desenho, em pixels da imagem, em que a carga começa: o cabo, atrás da mão, fica sempre aceso.")]
        [SerializeField, Min(0)] private int inicioDaCarga;

        [Tooltip("Cor da parte ainda não carregada do desenho da arma, multiplicada pela cor do sprite.")]
        [SerializeField] private Color corDescarregada = new Color(0.3f, 0.3f, 0.4f, 1f);

        public Vector2 TamanhoDoGolpe => tamanhoDoGolpe;
        public int Dano => dano;
        public float TempoDeRecarga => tempoDeRecarga;
        public Sprite Desenho => desenho;
        public int InicioDaCarga => inicioDaCarga;
        public Color CorDescarregada => corDescarregada;

        public Vector2 CentroDoGolpe(int sentido)
        {
            return new Vector2(centroDoGolpe.x * sentido, centroDoGolpe.y);
        }
    }
}
