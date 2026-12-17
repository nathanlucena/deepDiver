using DeepDiver.Combate;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Hud
{
    /// <summary>
    /// Mostra a vida do mergulhador na barra do topo, um coração por ponto da vida máxima. Cada grupo de
    /// corações é uma imagem só, repetida: basta mudar a largura dela.
    /// </summary>
    [RequireComponent(typeof(Image))]
    public class VidaNaTela : MonoBehaviour
    {
        // Em pixels da arte, do design/hud/base.py: a borda da placa e o lado do coração.
        private const int Borda = 1;
        private const int Coracao = 16;

        [SerializeField] private Vida vida;
        [SerializeField] private Image cheios;
        [SerializeField] private Image vazios;

        private void OnEnable() => vida.AoReceberDano += Atualizar;

        private void OnDisable() => vida.AoReceberDano -= Atualizar;

        // No Start a Vida já passou pelo Awake, e ainda não houve quadro desenhado.
        private void Start() => Atualizar();

        private void Atualizar() => Mostrar(vida.Atual, vida.Maxima);

        /// <summary>O montador do HUD também chama, para a cena mostrar os corações fora do jogo.</summary>
        public void Mostrar(int atual, int maxima)
        {
            ((RectTransform)transform).sizeDelta =
                new Vector2(maxima * Coracao, Coracao) * ComboNaTela.UnidadesPorPixel
                + Vector2.one * (2 * Borda * ComboNaTela.UnidadesPorPixel);
            Repetir(cheios, 0, atual);
            Repetir(vazios, atual, maxima - atual);
        }

        private static void Repetir(Image coracoes, int primeiro, int quantidade)
        {
            coracoes.enabled = quantidade > 0;
            RectTransform lugar = coracoes.rectTransform;
            lugar.anchoredPosition = new Vector2(Borda + primeiro * Coracao, -Borda) * ComboNaTela.UnidadesPorPixel;
            lugar.sizeDelta = new Vector2(quantidade, 1) * (Coracao * ComboNaTela.UnidadesPorPixel);
        }
    }
}
