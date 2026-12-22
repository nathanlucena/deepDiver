using UnityEngine;

namespace DeepDiver.Peixes
{
    [CreateAssetMenu(fileName = "ConfigTubarao", menuName = "DeepDiver/Config do tubarão")]
    public class ConfigTubarao : ScriptableObject
    {
        [Tooltip("Segundos do rosto na borda antes de o tubarão passar.")]
        [SerializeField, Min(0f)] private float tempoDeAviso = 1f;

        [Tooltip("Segundos para atravessar de uma parede à outra. A velocidade sai daqui e da largura do andar.")]
        [SerializeField, Min(0.2f)] private float tempoDaPassagem = 1f;

        [Tooltip("Quanto ele começa e termina fora das paredes, além do próprio comprimento, em unidades.")]
        [SerializeField, Min(0f)] private float folgaForaDaTela = 1f;

        [Tooltip("Altura do espaço do andar que ele divide em metade de cima e de baixo, em unidades. 3,5 é o " +
                 "espaço livre dos andares 2 a 4; no andar 1, que é mais alto, vale a parte de baixo.")]
        [SerializeField, Min(1f)] private float alturaDoAndar = 3.5f;

        public float TempoDeAviso => tempoDeAviso;
        public float TempoDaPassagem => tempoDaPassagem;
        public float FolgaForaDaTela => folgaForaDaTela;
        public float AlturaDoAndar => alturaDoAndar;
    }
}
