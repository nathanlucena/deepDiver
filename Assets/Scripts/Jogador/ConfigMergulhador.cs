using UnityEngine;

namespace DeepDiver.Jogador
{
    [CreateAssetMenu(fileName = "ConfigMergulhador", menuName = "DeepDiver/Config do mergulhador")]
    public class ConfigMergulhador : ScriptableObject
    {
        [Tooltip("Velocidade do nado para os lados, em unidades por segundo.")]
        [SerializeField, Min(0f)] private float velocidadeNado = 2.5f;

        public float VelocidadeNado => velocidadeNado;
    }
}
