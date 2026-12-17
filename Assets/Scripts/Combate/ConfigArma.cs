using UnityEngine;

namespace DeepDiver.Combate
{
    [CreateAssetMenu(fileName = "ConfigArma", menuName = "DeepDiver/Config da arma")]
    public class ConfigArma : ScriptableObject
    {
        [Tooltip("Largura e altura da área do golpe, em unidades.")]
        [SerializeField] private Vector2 tamanhoDoGolpe = new Vector2(1.3f, 0.9f);

        [Tooltip("Centro da área do golpe em relação ao mergulhador, com ele virado para a direita.")]
        [SerializeField] private Vector2 centroDoGolpe = new Vector2(0.65f, -0.1f);

        public Vector2 TamanhoDoGolpe => tamanhoDoGolpe;

        public Vector2 CentroDoGolpe(int sentido)
        {
            return new Vector2(centroDoGolpe.x * sentido, centroDoGolpe.y);
        }
    }
}
