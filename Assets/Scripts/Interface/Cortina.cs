using System.Collections;
using DeepDiver.Hud;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Interface
{
    /// <summary>
    /// Cortina de água que cobre a tela de baixo para cima e continua subindo para descobrir. A borda é uma
    /// onda em degraus, na grade de pixels da arte. É desenhada por código, uma vez só: depois ela apenas
    /// muda de lugar. Precisa ser filha direta do Canvas, que cobre a tela inteira, com o recorte da câmera.
    /// </summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public class Cortina : Graphic
    {
        // Um quadro demorado, como o primeiro de uma cena ou a volta do segundo plano, não pula a subida.
        private const float MaiorQuadro = 1f / 30f;

        [Tooltip("Segundos para cobrir a tela.")]
        [SerializeField, Min(0.01f)] private float tempoParaCobrir = 0.3f;

        [Tooltip("Segundos para descobrir a tela.")]
        [SerializeField, Min(0.01f)] private float tempoParaDescobrir = 0.3f;

        [Header("Borda, em pixels da arte")]
        [SerializeField, Min(0)] private int alturaDaOnda = 6;
        [SerializeField, Min(2)] private int larguraDaOnda = 36;

        [Tooltip("Espessura da espuma e da faixa clara logo atrás dela.")]
        [SerializeField, Min(0)] private int espessuraDaEspuma = 2;

        [SerializeField] private Color corDaEspuma = Color.white;
        [SerializeField] private Color corDaFaixa = Color.white;

        public float TempoParaCobrir => tempoParaCobrir;

        /// <summary>Termina com a tela toda coberta e esse quadro já desenhado.</summary>
        public IEnumerator Cobrir()
        {
            float altura = ((RectTransform)transform.parent).rect.height / PixelDaArte.Unidades;
            // Com a onda de baixo fora da tela, a parte mais baixa da onda de cima ainda passa do topo.
            int espessura = Mathf.CeilToInt(altura) + alturaDaOnda;
            rectTransform.sizeDelta = new Vector2(0f, espessura * PixelDaArte.Unidades);
            Mover(-espessura - alturaDaOnda);
            enabled = true;
            yield return Subir(-espessura - alturaDaOnda, -alturaDaOnda, tempoParaCobrir);
            yield return null;
        }

        /// <summary>Continua a subida, até a cortina sair por cima.</summary>
        public IEnumerator Descobrir()
        {
            yield return Subir(-alturaDaOnda, Espessura - alturaDaOnda, tempoParaDescobrir);
            enabled = false;
        }

        private int Espessura => Mathf.RoundToInt(rectTransform.rect.height / PixelDaArte.Unidades);

        private IEnumerator Subir(int de, int ate, float duracao)
        {
            // Segue o relógio de verdade: o tempo do jogo fica parado enquanto a fase espera.
            for (float tempo = 0f; tempo < duracao; tempo += Mathf.Min(Time.unscaledDeltaTime, MaiorQuadro))
            {
                Mover(Mathf.RoundToInt(Mathf.Lerp(de, ate, tempo / duracao)));
                yield return null;
            }
            Mover(ate);
        }

        private void Mover(int y)
        {
            rectTransform.anchoredPosition = new Vector2(0f, y * PixelDaArte.Unidades);
        }

        protected override void OnPopulateMesh(VertexHelper malha)
        {
            malha.Clear();
            int largura = Mathf.CeilToInt(rectTransform.rect.width / PixelDaArte.Unidades);
            for (int x = 0; x < largura;)
            {
                int inicio = x;
                int onda = AlturaDaOndaEm(x);
                while (x < largura && AlturaDaOndaEm(x) == onda)
                {
                    x++;
                }
                int topo = onda + Espessura;
                int e = espessuraDaEspuma;
                Faixa(malha, inicio, x, onda, onda + e, corDaEspuma);
                Faixa(malha, inicio, x, onda + e, onda + 2 * e, corDaFaixa);
                Faixa(malha, inicio, x, onda + 2 * e, topo - 2 * e, color);
                Faixa(malha, inicio, x, topo - 2 * e, topo - e, corDaFaixa);
                Faixa(malha, inicio, x, topo - e, topo, corDaEspuma);
            }
        }

        private int AlturaDaOndaEm(int x)
        {
            float seno = Mathf.Sin((x + 0.5f) / larguraDaOnda * 2f * Mathf.PI);
            return Mathf.RoundToInt((seno + 1f) * 0.5f * alturaDaOnda);
        }

        private void Faixa(VertexHelper malha, int esquerda, int direita, int baixo, int cima, Color cor)
        {
            Vector2 canto = rectTransform.rect.min;
            int primeiro = malha.currentVertCount;
            malha.AddVert(canto + new Vector2(esquerda, baixo) * PixelDaArte.Unidades, cor, Vector2.zero);
            malha.AddVert(canto + new Vector2(esquerda, cima) * PixelDaArte.Unidades, cor, Vector2.zero);
            malha.AddVert(canto + new Vector2(direita, cima) * PixelDaArte.Unidades, cor, Vector2.zero);
            malha.AddVert(canto + new Vector2(direita, baixo) * PixelDaArte.Unidades, cor, Vector2.zero);
            malha.AddTriangle(primeiro, primeiro + 1, primeiro + 2);
            malha.AddTriangle(primeiro, primeiro + 2, primeiro + 3);
        }
    }
}
