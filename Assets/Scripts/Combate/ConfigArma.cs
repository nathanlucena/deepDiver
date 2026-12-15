using UnityEngine;

namespace DeepDiver.Combate
{
    [CreateAssetMenu(fileName = "ConfigArma", menuName = "DeepDiver/Config da arma")]
    public class ConfigArma : ScriptableObject
    {
        [Tooltip("Largura e altura da área do golpe, em unidades.")]
        [SerializeField] private Vector2 tamanhoDoGolpe = new Vector2(1.3f, 0.8f);

        [Tooltip("Centro da área do golpe em relação ao mergulhador, com ele virado para a direita.")]
        [SerializeField] private Vector2 centroDoGolpe = new Vector2(0.65f, 0f);

        [Tooltip("Segundos com o golpe ativo.")]
        [SerializeField, Min(0.02f)] private float duracao = 0.2f;

        [Tooltip("Tempo mínimo, em segundos, entre o começo de um ataque e o começo do próximo.")]
        [SerializeField, Min(0f)] private float intervalo = 0.5f;

        public Vector2 TamanhoDoGolpe => tamanhoDoGolpe;
        public float Duracao => duracao;
        public float Intervalo => intervalo;

        public Vector2 CentroDoGolpe(int sentido)
        {
            return new Vector2(centroDoGolpe.x * sentido, centroDoGolpe.y);
        }
    }
}
