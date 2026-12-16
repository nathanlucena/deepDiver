using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>Troca os quadros de um enfeite do fundo, em laço. Segue o tempo do jogo: na pausa, para junto.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class QuadrosEmLaco : MonoBehaviour
    {
        [Tooltip("Quadros na ordem em que aparecem. Um quadro pode se repetir.")]
        [SerializeField] private Sprite[] quadros;

        [SerializeField, Min(0f)] private float quadrosPorSegundo = 3f;

        [Tooltip("Quantos quadros ele está adiantado. Serve para peças iguais não se mexerem juntas.")]
        [SerializeField, Min(0)] private int adiantamento;

        private SpriteRenderer desenho;
        private int atual = -1;

        private void Awake()
        {
            desenho = GetComponent<SpriteRenderer>();
        }

        private void Update()
        {
            int quadro = ((int)(Time.time * quadrosPorSegundo) + adiantamento) % quadros.Length;
            if (quadro == atual)
            {
                return;
            }
            atual = quadro;
            desenho.sprite = quadros[quadro];
        }
    }
}
