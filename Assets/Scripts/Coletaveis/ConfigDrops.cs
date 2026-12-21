using System;
using UnityEngine;

namespace DeepDiver.Coletaveis
{
    [CreateAssetMenu(fileName = "ConfigDrops", menuName = "DeepDiver/Config dos drops")]
    public class ConfigDrops : ScriptableObject
    {
        [Serializable]
        public struct Chances
        {
            [Tooltip("Chance de o peixe soltar um coração. 0,07 é 7%.")]
            [Range(0f, 1f)] public float coracao;

            [Tooltip("Chance de o peixe soltar duas pérolas em vez de uma.")]
            [Range(0f, 1f)] public float perolaDupla;

            public Chances(float coracao, float perolaDupla)
            {
                this.coracao = coracao;
                this.perolaDupla = perolaDupla;
            }
        }

        [Tooltip("Chances por nível do combo: sem combo e níveis 1, 2 e 3. O combo em que cada nível começa vem " +
                 "da ConfigCombo. O peixe derrotado já conta no combo.")]
        [SerializeField] private Chances[] porNivel =
        {
            new Chances(0.02f, 0f), new Chances(0.04f, 0.1f), new Chances(0.07f, 0.2f), new Chances(0.1f, 0.3f)
        };

        [Tooltip("A chance de pérola dupla nunca passa disto, com o bônus somado.")]
        [SerializeField, Range(0f, 1f)] private float tetoDaDupla = 0.75f;

        [Tooltip("Distância para o lado entre dois drops do mesmo peixe, em unidades.")]
        [SerializeField, Min(0f)] private float distanciaEntreDrops = 0.55f;

        [Header("Coração")]
        [Tooltip("Corações recuperados ao pegar um.")]
        [SerializeField, Min(1)] private int curaDoCoracao = 1;

        [Tooltip("Velocidade com que ele afunda, em unidades por segundo.")]
        [SerializeField, Min(0.01f)] private float velocidadeDoCoracao = 0.5f;

        [Tooltip("Altura acima do chão do andar em que ele para, em unidades.")]
        [SerializeField, Min(0f)] private float alturaDoCoracao = 0.4f;

        [Tooltip("Quanto o desenho sobe e desce em volta do lugar, em pixels da arte.")]
        [SerializeField, Min(0f)] private float balancoEmPixels = 1f;

        [Tooltip("Segundos de um balanço completo.")]
        [SerializeField, Min(0.1f)] private float tempoDoBalanco = 1.2f;

        public float TetoDaDupla => tetoDaDupla;
        public float DistanciaEntreDrops => distanciaEntreDrops;
        public int CuraDoCoracao => curaDoCoracao;
        public float VelocidadeDoCoracao => velocidadeDoCoracao;
        public float AlturaDoCoracao => alturaDoCoracao;
        public float BalancoEmPixels => balancoEmPixels;
        public float TempoDoBalanco => tempoDoBalanco;

        /// <summary>Chances do nível de combo dado, de 0 (sem combo) a 3.</summary>
        public Chances DoNivel(int nivel) => porNivel[Mathf.Clamp(nivel, 0, porNivel.Length - 1)];
    }
}
