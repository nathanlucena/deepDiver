using UnityEngine;

namespace DeepDiver.Peixes
{
    [CreateAssetMenu(fileName = "ConfigPeixe", menuName = "DeepDiver/Config de peixe")]
    public class ConfigPeixe : ScriptableObject
    {
        [Tooltip("Velocidade do nado pelo andar, em unidades por segundo.")]
        [SerializeField, Min(0f)] private float velocidade = 1.5f;

        [Tooltip("Altura do centro do peixe acima do chão do andar, em unidades.")]
        [SerializeField, Min(0f)] private float alturaDoNado = 0.5f;

        public float Velocidade => velocidade;
        public float AlturaDoNado => alturaDoNado;
    }
}
