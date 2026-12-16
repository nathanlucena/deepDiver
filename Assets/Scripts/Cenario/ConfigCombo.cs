using UnityEngine;

namespace DeepDiver.Cenario
{
    [CreateAssetMenu(fileName = "ConfigCombo", menuName = "DeepDiver/Config do combo")]
    public class ConfigCombo : ScriptableObject
    {
        [Tooltip("Segundos que a barra leva para esvaziar depois de cada peixe derrotado. Vazia, o combo volta a zero.")]
        [SerializeField, Min(0.1f)] private float tempoDaBarra = 2f;

        public float TempoDaBarra => tempoDaBarra;
    }
}
