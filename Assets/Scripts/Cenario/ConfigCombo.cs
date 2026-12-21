using UnityEngine;

namespace DeepDiver.Cenario
{
    [CreateAssetMenu(fileName = "ConfigCombo", menuName = "DeepDiver/Config do combo")]
    public class ConfigCombo : ScriptableObject
    {
        [Tooltip("Segundos que a barra leva para esvaziar depois de cada peixe derrotado. Vazia, o combo volta a zero.")]
        [SerializeField, Min(0.1f)] private float tempoDaBarra = 3f;

        [Header("Na tela e nos drops")]
        [Tooltip("Combo a partir do qual a placa aparece, no nível 1. Abaixo dele o tempo conta, mas nada é mostrado.")]
        [SerializeField, Min(1)] private int minimoNaTela = 2;

        [Tooltip("Combo a partir do qual a placa fica laranja.")]
        [SerializeField, Min(1)] private int inicioDoNivel2 = 5;

        [Tooltip("Combo a partir do qual a placa fica dourada.")]
        [SerializeField, Min(1)] private int inicioDoNivel3 = 10;

        [Tooltip("Segundos da placa creme e maior, a cada peixe derrotado.")]
        [SerializeField, Min(0f)] private float tempoDoAcerto = 0.08f;

        [Tooltip("O aro branco aparece quando faltam estes segundos para a barra esvaziar.")]
        [SerializeField, Min(0f)] private float tempoDoAviso = 0.75f;

        [Tooltip("Segundos que o número final fica na tela, apagado, depois que o combo acaba.")]
        [SerializeField, Min(0f)] private float tempoDoFim = 0.4f;

        public float TempoDaBarra => tempoDaBarra;
        public int MinimoNaTela => minimoNaTela;
        public int InicioDoNivel2 => inicioDoNivel2;
        public int InicioDoNivel3 => inicioDoNivel3;
        public float TempoDoAcerto => tempoDoAcerto;
        public float TempoDoAviso => tempoDoAviso;
        public float TempoDoFim => tempoDoFim;

        /// <summary>Nível do combo dado: 0 é sem combo, e de 1 a 3 são os da placa e os dos drops.</summary>
        public int Nivel(int combo)
        {
            if (combo >= inicioDoNivel3)
            {
                return 3;
            }
            if (combo >= inicioDoNivel2)
            {
                return 2;
            }
            return combo >= minimoNaTela ? 1 : 0;
        }
    }
}
