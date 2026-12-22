using UnityEngine;

namespace DeepDiver.Peixes
{
    [CreateAssetMenu(fileName = "ConfigBaiacu", menuName = "DeepDiver/Config do baiacu")]
    public class ConfigBaiacu : ScriptableObject
    {
        [Tooltip("Segundos pequeno, contando o murchar. É o único momento em que ele morre com um golpe.")]
        [SerializeField, Min(0.5f)] private float tempoPequeno = 4f;

        [Tooltip("Segundos do aviso, pulsando, antes de inflar. O golpe já não faz nada.")]
        [SerializeField, Min(0f)] private float tempoDeAviso = 1f;

        [Tooltip("Segundos grande, contando o inflar.")]
        [SerializeField, Min(0.1f)] private float tempoGrande = 2.5f;

        [Tooltip("Segundos do inflar, no começo do grande: a área de dano cresce junto. O desenho leva 0,25.")]
        [SerializeField, Min(0f)] private float tempoDeInflar = 0.25f;

        [Tooltip("Segundos do murchar, no começo do pequeno, em que ele ainda não leva golpe. O desenho leva 0,3.")]
        [SerializeField, Min(0f)] private float tempoDeMurchar = 0.3f;

        [Tooltip("Raio da área de dano do grande, em unidades, do centro dele. O corpo tem 1,875 e as pontas dos " +
                 "espinhos 2,375: com 2,2, só a ponta mais fina não fere.")]
        [SerializeField, Min(0.1f)] private float raioGrande = 2.2f;

        [Tooltip("Posições na tela em que ele infla, de 1 (o topo) a 4 (o fundo). Fora delas fica pequeno: no " +
                 "topo, o grande cobriria o HUD.")]
        [SerializeField] private int[] andaresQueInflam = { 2, 3 };

        public float TempoPequeno => tempoPequeno;
        public float TempoDeAviso => tempoDeAviso;
        public float TempoGrande => tempoGrande;
        public float TempoDeInflar => tempoDeInflar;
        public float TempoDeMurchar => tempoDeMurchar;
        public float RaioGrande => raioGrande;

        public bool InflaNoAndar(int andar) => System.Array.IndexOf(andaresQueInflam, andar) >= 0;
    }
}
