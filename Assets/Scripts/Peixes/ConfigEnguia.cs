using UnityEngine;

namespace DeepDiver.Peixes
{
    [CreateAssetMenu(fileName = "ConfigEnguia", menuName = "DeepDiver/Config da enguia")]
    public class ConfigEnguia : ScriptableObject
    {
        [Tooltip("Segundos nadando entre um choque e o aviso seguinte. Ela nasce com o tempo inteiro.")]
        [SerializeField, Min(0.5f)] private float tempoNadando = 5f;

        [Tooltip("Segundos de faíscas antes do choque, parada. É o tempo de fugir do andar ou de matá-la.")]
        [SerializeField, Min(0f)] private float tempoDeAviso = 1.5f;

        [Tooltip("Segundos do choque no andar. Tira 1 coração uma vez só, de quem estiver no andar.")]
        [SerializeField, Min(0.1f)] private float tempoDeChoque = 1.5f;

        [Tooltip("Altura dos raios do choque, em unidades, do chão do andar para cima. O desenho tem 3,5, o espaço " +
                 "livre dos andares 2 a 4: assim os raios vão do chão ao piso de cima.")]
        [SerializeField, Min(0.5f)] private float alturaDoChoque = 3.5f;

        public float TempoNadando => tempoNadando;
        public float TempoDeAviso => tempoDeAviso;
        public float TempoDeChoque => tempoDeChoque;
        public float AlturaDoChoque => alturaDoChoque;
    }
}
