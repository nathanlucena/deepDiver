using DeepDiver.Combate;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Hud
{
    /// <summary>
    /// Mostra a vida do mergulhador na placa do topo (design/hud/coracoes.py): até 3 corações inteiros; 4 e 5
    /// sobrepostos, a cada 12 e 9 pixels, o da direita por cima; de 6 em diante, um coração e o número ("8/10").
    /// A placa cresce com o que mostra e não passa de 56 pixels, para não chegar ao combo.
    /// </summary>
    [RequireComponent(typeof(Image))]
    public class VidaNaTela : MonoBehaviour
    {
        // Em pixels da arte, do design/hud/coracoes.py.
        private const int Borda = 1;
        private const int Coracao = 16;
        private const int Altura = 18;

        [SerializeField] private Vida vida;

        [Tooltip("Da esquerda para a direita; a ordem dos filhos deixa o da direita por cima.")]
        [SerializeField] private Image[] coracoes = new Image[5];
        [SerializeField] private Sprite cheio;
        [SerializeField] private Sprite vazio;

        [Tooltip("Pixels de um coração ao próximo, pela vida máxima de 1 a 5.")]
        [SerializeField] private int[] passos = { 16, 16, 16, 12, 9 };

        [Header("Acima de 5: um coração e o número")]
        [SerializeField] private NumeroNaTela atual;
        [SerializeField] private Image barra;
        [SerializeField] private NumeroNaTela maxima;
        [SerializeField] private Vector2Int lugarDoNumero = new Vector2Int(20, 4);
        [SerializeField, Min(0)] private int espaco = 1;

        [Tooltip("Pixels depois do número, até o fim da placa.")]
        [SerializeField, Min(0)] private int sobra = 2;

        private void OnEnable()
        {
            vida.AoReceberDano += Atualizar;
            vida.AoCurar += Atualizar;
            vida.AoMudarMaxima += Atualizar;
        }

        private void OnDisable()
        {
            vida.AoReceberDano -= Atualizar;
            vida.AoCurar -= Atualizar;
            vida.AoMudarMaxima -= Atualizar;
        }

        // No Start a Vida já passou pelo Awake, e ainda não houve quadro desenhado.
        private void Start() => Atualizar();

        private void Atualizar() => Mostrar(vida.Atual, vida.Maxima);

        /// <summary>O montador do HUD também chama, para a cena mostrar os corações fora do jogo.</summary>
        public void Mostrar(int quantos, int maximo)
        {
            bool emNumero = maximo > coracoes.Length;
            int largura;
            if (emNumero)
            {
                Pintar(0, quantos > 0);
                for (int i = 1; i < coracoes.Length; i++)
                {
                    coracoes[i].enabled = false;
                }
                int x = lugarDoNumero.x;
                int y = lugarDoNumero.y;
                int larguraDoAtual = atual.Escrever(quantos);
                atual.Posicionar(x, y);
                x += larguraDoAtual + espaco;
                PixelDaArte.Posicionar(barra, x, y);
                x += Mathf.RoundToInt(barra.sprite.rect.width) + espaco;
                int larguraDaMaxima = maxima.Escrever(maximo);
                maxima.Posicionar(x, y);
                largura = x + larguraDaMaxima + sobra;
            }
            else
            {
                int passo = passos[Mathf.Clamp(maximo, 1, passos.Length) - 1];
                for (int i = 0; i < coracoes.Length; i++)
                {
                    coracoes[i].enabled = i < maximo;
                    if (i < maximo)
                    {
                        Pintar(i, i < quantos);
                    }
                }
                largura = 2 * Borda + Coracao + passo * (Mathf.Max(1, maximo) - 1);
                for (int i = 0; i < maximo; i++)
                {
                    PixelDaArte.Posicionar(coracoes[i], Borda + passo * i, Borda);
                }
            }
            barra.enabled = emNumero;
            if (!emNumero)
            {
                atual.Esconder();
                maxima.Esconder();
            }
            ((RectTransform)transform).sizeDelta = new Vector2(largura, Altura) * PixelDaArte.Unidades;
        }

        private void Pintar(int indice, bool cheioOuNao)
        {
            Image coracao = coracoes[indice];
            coracao.enabled = true;
            coracao.sprite = cheioOuNao ? cheio : vazio;
            PixelDaArte.Posicionar(coracao, Borda, Borda);
        }
    }
}
