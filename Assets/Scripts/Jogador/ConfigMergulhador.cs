using UnityEngine;

namespace DeepDiver.Jogador
{
    [CreateAssetMenu(fileName = "ConfigMergulhador", menuName = "DeepDiver/Config do mergulhador")]
    public class ConfigMergulhador : ScriptableObject
    {
        [Tooltip("Velocidade do nado para os lados, em unidades por segundo.")]
        [SerializeField, Min(0f)] private float velocidadeNado = 2.5f;

        [Tooltip("Impulso para cima da braçada. Com massa 1, é a velocidade inicial da subida.")]
        [SerializeField, Min(0f)] private float impulsoBracada = 14.5f;

        [Tooltip("Impulso para cima do pulo no andar 1, que volta para o mesmo andar. O limite da água segura o excesso.")]
        [SerializeField, Min(0f)] private float impulsoPuloNoTopo = 8f;

        [Tooltip("Impulso para baixo do mergulho, somado ao peso.")]
        [SerializeField, Min(0f)] private float impulsoMergulho = 4.5f;

        [Tooltip("Velocidade para cima ao deslizar para cima no meio de uma descida. Substitui a velocidade da hora, para a resposta ser igual em qualquer ponto.")]
        [SerializeField, Min(0f)] private float velocidadeInversaoSubida = 8f;

        [Tooltip("Velocidade para baixo ao deslizar para baixo no meio de uma subida. Substitui a velocidade da hora.")]
        [SerializeField, Min(0f)] private float velocidadeInversaoDescida = 4.5f;

        public float VelocidadeNado => velocidadeNado;
        public float ImpulsoBracada => impulsoBracada;
        public float ImpulsoPuloNoTopo => impulsoPuloNoTopo;
        public float ImpulsoMergulho => impulsoMergulho;
        public float VelocidadeInversaoSubida => velocidadeInversaoSubida;
        public float VelocidadeInversaoDescida => velocidadeInversaoDescida;
    }
}
