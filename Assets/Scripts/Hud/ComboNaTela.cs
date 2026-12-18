using System;
using DeepDiver.Cenario;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Hud
{
    /// <summary>
    /// Mostra o combo na barra do topo: o número, a cor do nível e a barra de tempo. Só desenha: a conta é
    /// do Combo. Usa o tempo do jogo, então a pausa congela tudo. Tem um Canvas só dele, para a barra não
    /// refazer o resto do HUD.
    /// </summary>
    [RequireComponent(typeof(Canvas))]
    public class ComboNaTela : MonoBehaviour
    {
        // Medidas em pixels da arte, do design/hud/base.py. A origem é o canto de cima, à esquerda, da placa.
        private const int LarguraDaPlaca = 61;
        private const int AlturaDoVezes = 14;
        private const int AlturaDoNumero = 4;
        private const int EspacoDepoisDoVezes = 3;

        // A barra tem 4 casas de 12 pixels, com 1 de separação entre elas.
        private const int Casas = 4;
        private const int PixelsPorCasa = 12;
        private const int LarguraDaBarra = Casas * PixelsPorCasa + Casas - 1;

        private enum Etapa
        {
            Escondido,
            Acerto,
            Contando,
            Fim
        }

        [Serializable]
        private struct Estilo
        {
            public Sprite placa;
            public Sprite barra;
            public Color numero;
        }

        [SerializeField] private Combo combo;
        [SerializeField] private ConfigCombo config;

        [Header("Peças")]
        [SerializeField] private Image placa;
        [SerializeField] private Image aro;
        [SerializeField] private Image barra;
        [SerializeField] private Image vezes;
        [SerializeField] private NumeroNaTela numero;

        [Header("Estilos")]
        [SerializeField] private Estilo nivel1;
        [SerializeField] private Estilo nivel2;
        [SerializeField] private Estilo nivel3;
        [SerializeField] private Estilo acerto;
        [SerializeField] private Estilo fim;

        [Tooltip("Quanto a placa cresce no acerto, na largura e na altura, em pixels da arte.")]
        [SerializeField] private Vector2 crescimentoNoAcerto = new Vector2(4f, 2f);

        private Canvas tela;
        private Etapa etapa;
        private float acabaEm;
        private int valor;
        private int pixelsDaBarra = -1;

        private void Awake()
        {
            tela = GetComponent<Canvas>();
        }

        private void OnEnable()
        {
            combo.AoMudar += Mudar;
            combo.AoAcabar += Acabar;
            Esconder();
        }

        private void OnDisable()
        {
            combo.AoMudar -= Mudar;
            combo.AoAcabar -= Acabar;
        }

        private void Update()
        {
            if (etapa == Etapa.Escondido)
            {
                return;
            }
            if (etapa == Etapa.Acerto && Time.time >= acabaEm)
            {
                etapa = Etapa.Contando;
                Vestir(EstiloDoNivel());
            }
            if (etapa == Etapa.Fim)
            {
                if (Time.time >= acabaEm)
                {
                    Esconder();
                }
                return;
            }

            float resta = combo.Resta;
            Encher(resta);
            aro.enabled = etapa == Etapa.Contando && resta * config.TempoDaBarra <= config.TempoDoAviso;
        }

        private void Mudar(int novo)
        {
            // O zero vem logo antes do AoAcabar, que traz o número final.
            if (novo == 0)
            {
                return;
            }
            if (novo < config.MinimoNaTela)
            {
                Esconder();
                return;
            }
            Mostrar(Etapa.Acerto, novo, acerto, config.TempoDoAcerto);
            Encher(combo.Resta);
        }

        private void Acabar(int final)
        {
            if (final < config.MinimoNaTela)
            {
                return;
            }
            Mostrar(Etapa.Fim, final, fim, config.TempoDoFim);
            Encher(0f);
        }

        private void Mostrar(Etapa nova, int novoValor, in Estilo estilo, float duracao)
        {
            etapa = nova;
            acabaEm = Time.time + duracao;
            valor = novoValor;
            aro.enabled = false;
            Escrever(novoValor);
            Vestir(estilo);
            tela.enabled = true;
        }

        private void Esconder()
        {
            etapa = Etapa.Escondido;
            tela.enabled = false;
        }

        private Estilo EstiloDoNivel()
        {
            if (valor >= config.InicioDoNivel3)
            {
                return nivel3;
            }
            return valor >= config.InicioDoNivel2 ? nivel2 : nivel1;
        }

        private void Vestir(in Estilo estilo)
        {
            placa.sprite = estilo.placa;
            placa.rectTransform.sizeDelta =
                etapa == Etapa.Acerto ? crescimentoNoAcerto * PixelDaArte.Unidades : Vector2.zero;
            barra.sprite = estilo.barra;
            vezes.color = estilo.numero;
            numero.Pintar(estilo.numero);
        }

        // O "x" e o número ficam juntos no centro da placa.
        private void Escrever(int novoValor)
        {
            int larguraDoVezes = (int)vezes.sprite.rect.width + EspacoDepoisDoVezes;
            int x = (LarguraDaPlaca - larguraDoVezes - numero.Escrever(novoValor)) / 2;
            PixelDaArte.Posicionar(vezes, x, AlturaDoVezes);
            numero.Posicionar(x + larguraDoVezes, AlturaDoNumero);
        }

        // De pixel em pixel da arte, e só quando ele muda: cada mudança refaz o desenho deste Canvas.
        private void Encher(float resta)
        {
            int pixels = Mathf.CeilToInt(resta * Casas * PixelsPorCasa);
            if (pixels == pixelsDaBarra)
            {
                return;
            }
            pixelsDaBarra = pixels;
            int separacoes = pixels > 0 ? (pixels - 1) / PixelsPorCasa : 0;
            barra.fillAmount = (float)(pixels + separacoes) / LarguraDaBarra;
        }
    }
}
