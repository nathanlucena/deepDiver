using UnityEngine;

namespace DeepDiver.Peixes
{
    [CreateAssetMenu(fileName = "ConfigAlgaQuePuxa", menuName = "DeepDiver/Config da alga que puxa")]
    public class ConfigAlgaQuePuxa : ScriptableObject
    {
        [Tooltip("Largura da área acima da alga em que ela pega o mergulhador, em unidades, centrada nela.")]
        [SerializeField, Min(0.1f)] private float larguraDoAlcance = 1.25f;

        [Tooltip("Altura dessa área, do piso para cima, em unidades. O desenho do bote chega a uns 2.")]
        [SerializeField, Min(0.1f)] private float alturaDoAlcance = 2f;

        [Tooltip("Segundos que o mergulhador fica preso, contados depois de ele chegar ao piso.")]
        [SerializeField, Min(0f)] private float tempoPreso = 1f;

        [Tooltip("Segundos depois de soltar em que ela não pega ninguém, para o jogador conseguir sair.")]
        [SerializeField, Min(0f)] private float tempoDeRecarga = 1.5f;

        public float LarguraDoAlcance => larguraDoAlcance;
        public float AlturaDoAlcance => alturaDoAlcance;
        public float TempoPreso => tempoPreso;
        public float TempoDeRecarga => tempoDeRecarga;
    }
}
