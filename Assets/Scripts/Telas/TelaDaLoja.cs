using System;
using DeepDiver.Coletaveis;
using DeepDiver.Hud;
using DeepDiver.Interface;
using DeepDiver.Loja;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace DeepDiver.Telas
{
    /// <summary>
    /// A loja, por cima da praia (DIVE-84). Na aba Itens, uma linha por item com o próximo nível; na aba Armas, um
    /// cartão por arma, para comprar e escolher. A regra é toda da ComprasDaLoja: aqui só se mostra e se aperta.
    /// O bloco do menu some enquanto ela está aberta. O voltar do Android é o botão de voltar.
    /// Os textos são imagens prontas: mudou nome ou valor na ConfigLoja, refaça as peças e rode o Montar loja.
    /// </summary>
    public class TelaDaLoja : MonoBehaviour
    {
        [Serializable]
        private class Aba
        {
            [Tooltip("A aba parada, que recebe o dedo.")]
            public Botao botao;
            public GameObject ativa;
            public GameObject conteudo;
        }

        [Serializable]
        private class ItemNaTela
        {
            public ItemDaLoja tipo;
            public Image icone;
            public Image nome;
            public Image[] pinos;
            public Image agora;
            public Image seta;
            public Image depois;
            public Botao botao;
            public PrecoNaTela comprar;
            public PrecoNaTela semPerolas;
            public GameObject maximo;

            [Tooltip("Do nível 1 ao 3.")]
            public Sprite[] icones;
            public Sprite[] nomes;

            [Tooltip("O valor de agora, do nível 0 ao 2. O 0 fica vazio no item que já começa no nível 1.")]
            public Sprite[] valoresDeAgora;

            [Tooltip("O valor depois da compra, do nível 1 ao 3. Vazio no nível que ninguém compra.")]
            public Sprite[] valoresDeDepois;
        }

        [Serializable]
        private class ArmaNaTela
        {
            public Image fundo;
            public Image[] rapidez;
            public Image[] alcance;
            public Botao usar;
            public Botao botao;
            public PrecoNaTela comprar;
            public PrecoNaTela semPerolas;
            public GameObject emUso;
        }

        [SerializeField] private ConfigLoja loja;
        [SerializeField] private PainelDaTela tela;
        [SerializeField] private RectTransform painel;

        [Tooltip("O bloco do menu, escondido enquanto a loja está aberta.")]
        [SerializeField] private CanvasGroup menu;
        [SerializeField] private Botao voltar;
        [SerializeField] private LinhaDePerolas total;

        [Tooltip("Itens e Armas, nesta ordem.")]
        [SerializeField] private Aba[] abas = new Aba[2];
        [SerializeField] private ItemNaTela[] itens;

        [Tooltip("Na ordem das armas da ConfigLoja.")]
        [SerializeField] private ArmaNaTela[] armas;

        [Header("Desenhos")]
        [SerializeField] private Sprite pinoTem;
        [SerializeField] private Sprite pinoCompra;
        [SerializeField] private Sprite pinoFalta;
        [SerializeField] private Sprite barraCheia;
        [SerializeField] private Sprite barraVazia;
        [SerializeField] private Sprite cartao;
        [SerializeField] private Sprite cartaoEmUso;

        [Header("Lista de armas")]
        [SerializeField] private ScrollRect lista;
        [SerializeField] private RectTransform trilho;
        [SerializeField] private RectTransform punho;

        [Header("Medidas, em pixels da arte")]
        [SerializeField] private Vector2Int lugarDoValor = new Vector2Int(31, 26);
        [SerializeField, Min(0)] private int entrePartesDoValor = 3;

        private Action[] comprasDeItem;
        private Action[] comprasDeArma;
        private Action[] usos;
        private Action[] trocasDeAba;

        /// <summary>Fechada de todo, com o menu de volta.</summary>
        public bool Fechada => tela.Fechada;

        private void Awake()
        {
            comprasDeItem = Acoes(itens.Length, i => ComprasDaLoja.ComprarNivel(loja, itens[i].tipo));
            comprasDeArma = Acoes(armas.Length, i => ComprasDaLoja.ComprarArma(loja, loja.Armas[i]));
            usos = Acoes(armas.Length, i => ComprasDaLoja.Usar(loja, loja.Armas[i]));
            trocasDeAba = Acoes(abas.Length, MostrarAba);
        }

        // Só com a tela aberta e parada: um toque na entrada ou na saída não compra nada.
        private Action[] Acoes(int quantas, Action<int> acao)
        {
            var acoes = new Action[quantas];
            for (int i = 0; i < quantas; i++)
            {
                int indice = i;
                acoes[i] = () =>
                {
                    if (tela.Aberta)
                    {
                        acao(indice);
                    }
                };
            }
            return acoes;
        }

        private void OnEnable()
        {
            ComprasDaLoja.AoMudar += Atualizar;
            tela.AoFechar += Soltar;
            voltar.AoApertar += Fechar;
            for (int i = 0; i < itens.Length; i++)
            {
                itens[i].botao.AoApertar += comprasDeItem[i];
            }
            for (int i = 0; i < armas.Length; i++)
            {
                armas[i].botao.AoApertar += comprasDeArma[i];
                armas[i].usar.AoApertar += usos[i];
            }
            for (int i = 0; i < abas.Length; i++)
            {
                abas[i].botao.AoApertar += trocasDeAba[i];
            }
        }

        private void OnDisable()
        {
            ComprasDaLoja.AoMudar -= Atualizar;
            tela.AoFechar -= Soltar;
            voltar.AoApertar -= Fechar;
            for (int i = 0; i < itens.Length; i++)
            {
                itens[i].botao.AoApertar -= comprasDeItem[i];
            }
            for (int i = 0; i < armas.Length; i++)
            {
                armas[i].botao.AoApertar -= comprasDeArma[i];
                armas[i].usar.AoApertar -= usos[i];
            }
            for (int i = 0; i < abas.Length; i++)
            {
                abas[i].botao.AoApertar -= trocasDeAba[i];
            }
        }

        /// <summary>Abre na aba Itens, com o total e os níveis do momento. Só vale com ela fechada.</summary>
        [ContextMenu("Abrir (só no Play)")]
        public void Abrir()
        {
            if (!Application.isPlaying || !tela.Fechada)
            {
                return;
            }
            Atualizar();
            MostrarAba(0);
            menu.alpha = 0f;
            menu.blocksRaycasts = false;
            tela.Abrir();
        }

        private void Update()
        {
            // No Android, o voltar chega como o Esc do teclado.
            if (tela.Aberta && Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame)
            {
                Fechar();
            }
        }

        private void LateUpdate()
        {
            if (tela.Fechada)
            {
                return;
            }
            Caber();
            if (lista.enabled)
            {
                MoverPunho();
            }
        }

        // Numa tela baixa (tablet), o painel é mais alto que a área segura: encolhe para o voltar não sair dela.
        private void Caber()
        {
            float altura = ((RectTransform)painel.parent).rect.height;
            painel.localScale = Vector3.one * Mathf.Min(1f, altura / painel.rect.height);
        }

        private void Fechar()
        {
            if (tela.Aberta)
            {
                // Volta por baixo do véu, que ainda segura o dedo.
                menu.alpha = 1f;
                tela.Fechar();
            }
        }

        private void Soltar() => menu.blocksRaycasts = true;

        private void MostrarAba(int qual)
        {
            for (int i = 0; i < abas.Length; i++)
            {
                abas[i].botao.gameObject.SetActive(i != qual);
                abas[i].ativa.SetActive(i == qual);
                abas[i].conteudo.SetActive(i == qual);
            }
            if (qual == 1)
            {
                MostrarArmaEmUso();
            }
        }

        private void Atualizar()
        {
            int perolas = CarteiraDePerolas.Total;
            total.Mostrar(perolas);
            foreach (ItemNaTela item in itens)
            {
                Pintar(item, perolas);
            }
            ConfigLoja.ArmaDaLoja emUso = ComprasDaLoja.ArmaEmUso(loja);
            for (int i = 0; i < armas.Length; i++)
            {
                Pintar(armas[i], loja.Armas[i], emUso, perolas);
            }
        }

        // A linha mostra o que a compra dá: o próximo nível. No máximo, o nível que o jogador tem.
        private void Pintar(ItemNaTela item, int perolas)
        {
            ConfigLoja.Item dados = loja.DoTipo(item.tipo);
            int nivel = ComprasDaLoja.Nivel(loja, item.tipo);
            bool maximo = nivel >= dados.NivelMaximo;
            int mostrado = maximo ? nivel : nivel + 1;
            item.icone.sprite = item.icones[mostrado - 1];
            Trocar(item.nome, item.nomes[mostrado - 1]);
            for (int i = 0; i < item.pinos.Length; i++)
            {
                item.pinos[i].sprite = i < nivel ? pinoTem : i == nivel ? pinoCompra : pinoFalta;
            }

            int x = lugarDoValor.x;
            item.agora.enabled = item.seta.enabled = !maximo;
            if (!maximo)
            {
                item.agora.sprite = item.valoresDeAgora[nivel];
                x = PorValor(item.agora, x);
                x = PorValor(item.seta, x);
            }
            item.depois.sprite = item.valoresDeDepois[mostrado - 1];
            PorValor(item.depois, x);

            item.maximo.SetActive(maximo);
            MostrarPreco(item.comprar, item.semPerolas, !maximo, maximo ? 0 : dados.DoNivel(mostrado).Preco, perolas);
        }

        private int PorValor(Image parte, int x)
        {
            PixelDaArte.Posicionar(parte, x, lugarDoValor.y);
            return x + (int)parte.sprite.rect.width + entrePartesDoValor;
        }

        private void Pintar(ArmaNaTela lugar, ConfigLoja.ArmaDaLoja arma, ConfigLoja.ArmaDaLoja emUso, int perolas)
        {
            bool usando = arma == emUso;
            bool tem = ComprasDaLoja.Tem(loja, arma);
            lugar.fundo.sprite = usando ? cartaoEmUso : cartao;
            Encher(lugar.rapidez, arma.Rapidez);
            Encher(lugar.alcance, arma.Alcance);
            lugar.emUso.SetActive(usando);
            lugar.usar.gameObject.SetActive(tem && !usando);
            MostrarPreco(lugar.comprar, lugar.semPerolas, !tem, arma.Preco, perolas);
        }

        private void Encher(Image[] barra, int valor)
        {
            for (int i = 0; i < barra.Length; i++)
            {
                barra[i].sprite = i < valor ? barraCheia : barraVazia;
            }
        }

        private static void MostrarPreco(PrecoNaTela comprar, PrecoNaTela semPerolas, bool aVenda, int preco, int perolas)
        {
            comprar.Esconder();
            semPerolas.Esconder();
            if (aVenda)
            {
                (perolas >= preco ? comprar : semPerolas).Mostrar(preco);
            }
        }

        // Troca o desenho e acerta o tamanho, no mesmo canto.
        private static void Trocar(Image peca, Sprite sprite)
        {
            peca.sprite = sprite;
            peca.rectTransform.sizeDelta = sprite.rect.size * PixelDaArte.Unidades;
        }

        // Só rola quando as armas passam da altura da lista. Abre com a arma em uso à vista.
        private void MostrarArmaEmUso()
        {
            float sobra = lista.content.rect.height - lista.viewport.rect.height;
            bool rola = sobra > 0f;
            lista.enabled = rola;
            trilho.gameObject.SetActive(rola);
            punho.gameObject.SetActive(rola);
            float y = 0f;
            if (rola)
            {
                ConfigLoja.ArmaDaLoja emUso = ComprasDaLoja.ArmaEmUso(loja);
                for (int i = 0; i < armas.Length; i++)
                {
                    if (loja.Armas[i] == emUso)
                    {
                        y = Mathf.Clamp(-armas[i].fundo.rectTransform.anchoredPosition.y, 0f, sobra);
                    }
                }
                punho.sizeDelta = new Vector2(punho.sizeDelta.x,
                    trilho.sizeDelta.y * lista.viewport.rect.height / lista.content.rect.height);
            }
            lista.content.anchoredPosition = new Vector2(lista.content.anchoredPosition.x, y);
        }

        private void MoverPunho()
        {
            float sobra = lista.content.rect.height - lista.viewport.rect.height;
            float parte = Mathf.Clamp01(lista.content.anchoredPosition.y / sobra);
            punho.anchoredPosition = trilho.anchoredPosition +
                                     Vector2.down * ((trilho.sizeDelta.y - punho.sizeDelta.y) * parte);
        }
    }
}
