using System;
using System.Collections.Generic;
using DeepDiver.Cartas;
using DeepDiver.Cenario;
using DeepDiver.Hud;
using DeepDiver.Interface;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Telas
{
    /// <summary>
    /// A escolha das cartas do baú (DIVE-77). Quando o mergulhador abre o baú, com as pérolas guardadas e o oxigênio
    /// cheio, o tempo para e a tela mostra as cartas sorteadas, uma embaixo da outra. Tocar numa carta sobe o nível
    /// dela e fecha a tela; o tempo só volta com a tela fora do caminho, e aí o navio sai. Não há como pular: a pausa
    /// e o voltar do Android não abrem por cima. Sem carta possível, o baú só guarda as pérolas.
    /// O tempo só para com a tela pronta para abrir, e a tela fecha antes de a carta fazer efeito: um erro no
    /// desenho ou no efeito não deixa o jogo parado para sempre.
    /// </summary>
    public class TelaDasCartas : MonoBehaviour
    {
        /// <summary>As peças de uma carta. O conteúdo desce junto com o botão pressionado.</summary>
        [Serializable]
        private class CartaNaTela
        {
            public Botao botao;
            public Image icone;
            public Image nome;
            public Image palavra;
            public Image atual;
            public Image seta;
            public Image novo;
            public Image efeito;
        }

        [SerializeField] private GerenciadorDaFase gerenciador;
        [SerializeField] private CartasDaPartida cartas;
        [SerializeField] private PainelDaTela tela;
        [SerializeField] private RectTransform painel;
        [SerializeField] private CartaNaTela[] lugares = new CartaNaTela[3];

        [Header("Desenhos, na ordem do TipoDeCarta")]
        [SerializeField] private Sprite[] icones = new Sprite[6];
        [SerializeField] private Sprite[] nomes = new Sprite[6];

        [Tooltip("Cinco por carta, do nível I ao V: o efeito do nível que a carta dá.")]
        [SerializeField] private Sprite[] efeitos = new Sprite[30];

        [Tooltip("Os numerais I a V.")]
        [SerializeField] private Sprite[] numerais = new Sprite[5];

        [Header("Medidas, em pixels da arte")]
        [Tooltip("Do alto do painel até a primeira carta.")]
        [SerializeField] private int yDaPrimeira = 44;
        [SerializeField] private int alturaDaCarta = 42;
        [SerializeField] private int entreCartas = 6;
        [SerializeField] private int embaixo = 8;

        [Tooltip("O começo da linha do nível, na carta.")]
        [SerializeField] private Vector2Int lugarDoNivel = new Vector2Int(32, 16);

        [Tooltip("Pixels entre a palavra, os numerais e a seta.")]
        [SerializeField, Min(0)] private int entrePartes = 3;

        private readonly List<CartaOferecida> oferta = new List<CartaOferecida>();
        private Action[] escolhas;

        private void Awake()
        {
            escolhas = new Action[lugares.Length];
            for (int i = 0; i < lugares.Length; i++)
            {
                int indice = i;
                escolhas[i] = () => Escolher(indice);
            }
        }

        private void OnEnable()
        {
            gerenciador.AoAbrirBau += Mostrar;
            tela.AoFechar += Soltar;
            for (int i = 0; i < lugares.Length; i++)
            {
                lugares[i].botao.AoApertar += escolhas[i];
            }
        }

        private void OnDisable()
        {
            gerenciador.AoAbrirBau -= Mostrar;
            tela.AoFechar -= Soltar;
            for (int i = 0; i < lugares.Length; i++)
            {
                lugares[i].botao.AoApertar -= escolhas[i];
            }
        }

        private void Mostrar()
        {
            IReadOnlyList<CartaOferecida> sorteadas = cartas.Sortear(gerenciador.ProfundidadeDoBau);
            if (sorteadas.Count == 0 || !tela.Fechada)
            {
                return;
            }
            oferta.Clear();
            oferta.AddRange(sorteadas);
            int quantas = Mathf.Min(oferta.Count, lugares.Length);
            for (int i = 0; i < lugares.Length; i++)
            {
                lugares[i].botao.gameObject.SetActive(i < quantas);
                if (i < quantas)
                {
                    Pintar(lugares[i], oferta[i]);
                }
            }
            int altura = yDaPrimeira + quantas * alturaDaCarta + (quantas - 1) * entreCartas + embaixo;
            painel.SetSizeWithCurrentAnchors(RectTransform.Axis.Vertical, altura * PixelDaArte.Unidades);
            // Só agora, com tudo desenhado: se algo acima falhar, o tempo nem chega a parar.
            if (!gerenciador.ComecarEscolha())
            {
                return;
            }
            tela.Abrir();
        }

        private void Pintar(CartaNaTela lugar, CartaOferecida carta)
        {
            int tipo = (int)carta.Tipo;
            lugar.icone.sprite = icones[tipo];
            Trocar(lugar.nome, nomes[tipo]);
            Trocar(lugar.efeito, efeitos[tipo * ConfigCartas.NivelMaximo + carta.NivelNovo - 1]);

            // "nível I", ou "nível I > II" na carta que o jogador já tem.
            bool repetida = carta.NivelAtual > 0;
            lugar.atual.gameObject.SetActive(repetida);
            lugar.seta.gameObject.SetActive(repetida);
            int x = lugarDoNivel.x + Largura(lugar.palavra) + entrePartes;
            if (repetida)
            {
                lugar.atual.sprite = numerais[carta.NivelAtual - 1];
                PixelDaArte.Posicionar(lugar.atual, x, lugarDoNivel.y);
                x += Largura(lugar.atual) + entrePartes;
                PixelDaArte.Posicionar(lugar.seta, x, lugarDoNivel.y);
                x += Largura(lugar.seta) + entrePartes;
            }
            lugar.novo.sprite = numerais[carta.NivelNovo - 1];
            PixelDaArte.Posicionar(lugar.novo, x, lugarDoNivel.y);
        }

        // Troca o desenho e acerta o tamanho, no mesmo canto.
        private static void Trocar(Image peca, Sprite sprite)
        {
            peca.sprite = sprite;
            peca.rectTransform.sizeDelta = sprite.rect.size * PixelDaArte.Unidades;
        }

        private static int Largura(Image peca) => Mathf.RoundToInt(peca.sprite.rect.width);

        private void Escolher(int indice)
        {
            if (!tela.Aberta || indice >= oferta.Count)
            {
                return;
            }
            // Fecha primeiro: o tempo volta no AoFechar mesmo se o efeito da carta falhar.
            TipoDeCarta tipo = oferta[indice].Tipo;
            tela.Fechar();
            cartas.Escolher(tipo);
        }

        // O jogo só volta com a tela já fora do caminho.
        private void Soltar() => gerenciador.TerminarEscolha();
    }
}
