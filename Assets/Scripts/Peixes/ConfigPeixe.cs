using UnityEngine;

namespace DeepDiver.Peixes
{
    [CreateAssetMenu(fileName = "ConfigPeixe", menuName = "DeepDiver/Config de peixe")]
    public class ConfigPeixe : ScriptableObject
    {
        [Tooltip("Velocidade do nado pelo andar, em unidades por segundo.")]
        [SerializeField, Min(0f)] private float velocidade = 1.5f;

        [Tooltip("Velocidade ao perseguir o mergulhador. Só o peixe agressivo usa.")]
        [SerializeField, Min(0f)] private float velocidadePerseguicao = 2f;

        [Tooltip("Altura do centro do peixe acima do chão do andar, em unidades.")]
        [SerializeField, Min(0f)] private float alturaDoNado = 0.75f;

        [Tooltip("Distância entre o colisor e a parede em que ele vira, em unidades. Precisa cobrir a cauda, que passa do colisor.")]
        [SerializeField, Min(0.05f)] private float folgaDaParede = 0.45f;

        public float Velocidade => velocidade;
        public float VelocidadePerseguicao => velocidadePerseguicao;
        public float AlturaDoNado => alturaDoNado;
        public float FolgaDaParede => folgaDaParede;
    }
}
