using UnityEngine;

namespace DeepDiver.Coletaveis
{
    [CreateAssetMenu(fileName = "ConfigPerola", menuName = "DeepDiver/Config da pérola")]
    public class ConfigPerola : ScriptableObject
    {
        [Tooltip("Quanto cada pérola vale na contagem da fase.")]
        [SerializeField, Min(1)] private int valor = 1;

        [Tooltip("Velocidade com que ela afunda, em unidades por segundo.")]
        [SerializeField, Min(0.01f)] private float velocidadeDeQueda = 0.5f;

        [Tooltip("Altura acima do chão do andar em que ela para, em unidades.")]
        [SerializeField, Min(0f)] private float alturaDeRepouso = 0.2f;

        public int Valor => valor;
        public float VelocidadeDeQueda => velocidadeDeQueda;
        public float AlturaDeRepouso => alturaDeRepouso;
    }
}
