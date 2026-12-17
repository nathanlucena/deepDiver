using UnityEngine;

namespace DeepDiver.Jogador
{
    [CreateAssetMenu(fileName = "ConfigMergulhador", menuName = "DeepDiver/Config do mergulhador")]
    public class ConfigMergulhador : ScriptableObject
    {
        [Tooltip("Velocidade do nado para os lados, em unidades por segundo.")]
        [SerializeField, Min(0f)] private float velocidadeNado = 2.5f;

        [Tooltip("Velocidade para cima e para baixo, em unidades por segundo. É a mesma na braçada, no pulo, no mergulho e na queda.")]
        [SerializeField, Min(1f)] private float velocidadeVertical = 5f;

        [Tooltip("Quanto os pés passam do piso de cima na braçada antes de ele descer e pousar, em unidades.")]
        [SerializeField, Min(0.05f)] private float folgaDaSubida = 0.35f;

        [Tooltip("Quanto ele sobe no pulo do andar 1, em unidades. O limite da água segura o excesso.")]
        [SerializeField, Min(0.1f)] private float alturaDoPulo = 2.2f;

        public float VelocidadeNado => velocidadeNado;
        public float VelocidadeVertical => velocidadeVertical;
        public float FolgaDaSubida => folgaDaSubida;
        public float AlturaDoPulo => alturaDoPulo;
    }
}
