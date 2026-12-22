using System;
using DeepDiver.Hud;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Telas
{
    /// <summary>
    /// Véu e painel de uma tela por cima da fase. Na entrada, o véu escurece e o painel sobe e aparece; os
    /// botões do painel só recebem o dedo depois dela. Anda no relógio de verdade: a tela costuma abrir com o
    /// jogo parado. Fechada, não desenha nada.
    /// </summary>
    public class PainelDaTela : MonoBehaviour
    {
        private enum Etapa
        {
            Fechada,
            Entrando,
            Aberta,
            Escolhida,
            Saindo
        }

        // Um quadro demorado, como a volta do segundo plano, não pula a entrada.
        private const float MaiorQuadro = 1f / 30f;

        [Tooltip("Cobre a tela inteira e segura o dedo enquanto a tela está aberta.")]
        [SerializeField] private Image veu;
        [SerializeField] private CanvasGroup painel;

        [Tooltip("Opacidade do véu aberto. Em espaço linear, 0,86 fica perto dos 72% do desenho.")]
        [SerializeField, Range(0f, 1f)] private float opacidadeDoVeu = 0.86f;
        [SerializeField, Min(0.01f)] private float tempoDoVeu = 0.15f;
        [SerializeField, Min(0.01f)] private float tempoParaEntrar = 0.2f;

        [Tooltip("Quanto o painel sobe ao entrar, em pixels da arte.")]
        [SerializeField, Min(0)] private int subida = 6;

        [Tooltip("Segundos para sumir, só no Fechar.")]
        [SerializeField, Min(0.01f)] private float tempoParaSair = 0.15f;

        private Etapa etapa;
        private float tempo;
        private RectTransform lugar;
        private Vector2 partida;
        private Color corDoVeu;

        /// <summary>Dispara quando a tela termina de sumir, depois do Fechar.</summary>
        public event Action AoFechar;

        /// <summary>Aberta e parada: só agora os botões valem.</summary>
        public bool Aberta => etapa == Etapa.Aberta;

        /// <summary>Fechada de todo: só assim o Abrir vale.</summary>
        public bool Fechada => etapa == Etapa.Fechada;

        /// <summary>Sumindo depois do Fechar, ainda sem o AoFechar.</summary>
        public bool Saindo => etapa == Etapa.Saindo;

        private void Awake()
        {
            lugar = (RectTransform)painel.transform;
            partida = lugar.anchoredPosition;
            corDoVeu = veu.color;
            Mostrar(false);
        }

        /// <summary>Começa a entrada. Só vale com a tela fechada.</summary>
        public void Abrir()
        {
            if (etapa != Etapa.Fechada)
            {
                return;
            }
            Mostrar(true);
            MudarEtapa(Etapa.Entrando);
            Entrar();
        }

        /// <summary>Some com a tela e devolve o jogo. Só vale com ela aberta.</summary>
        public void Fechar()
        {
            if (etapa == Etapa.Aberta)
            {
                MudarEtapa(Etapa.Saindo);
            }
        }

        /// <summary>
        /// Desiste do Fechar no meio da saída: a tela volta inteira e aberta, e o AoFechar não dispara.
        /// Só vale com ela saindo.
        /// </summary>
        public void CancelarSaida()
        {
            if (etapa != Etapa.Saindo)
            {
                return;
            }
            PintarVeu(1f);
            painel.alpha = 1f;
            lugar.anchoredPosition = partida;
            MudarEtapa(Etapa.Aberta);
        }

        /// <summary>
        /// Uma escolha que sai da fase: a tela fica como está, sem receber mais nenhum toque. Só vale com ela aberta.
        /// </summary>
        public void Escolher()
        {
            if (etapa == Etapa.Aberta)
            {
                MudarEtapa(Etapa.Escolhida);
            }
        }

        private void MudarEtapa(Etapa nova)
        {
            etapa = nova;
            tempo = 0f;
            painel.blocksRaycasts = nova == Etapa.Aberta;
        }

        private void Update()
        {
            switch (etapa)
            {
                case Etapa.Entrando:
                    tempo += Mathf.Min(Time.unscaledDeltaTime, MaiorQuadro);
                    Entrar();
                    if (tempo >= tempoParaEntrar)
                    {
                        MudarEtapa(Etapa.Aberta);
                    }
                    break;
                case Etapa.Saindo:
                    tempo += Mathf.Min(Time.unscaledDeltaTime, MaiorQuadro);
                    Sair();
                    if (tempo >= tempoParaSair)
                    {
                        Mostrar(false);
                        MudarEtapa(Etapa.Fechada);
                        AoFechar?.Invoke();
                    }
                    break;
            }
        }

        // O painel desacelera ao chegar; a posição anda em pixels inteiros da arte.
        private void Entrar()
        {
            PintarVeu(Mathf.Clamp01(tempo / tempoDoVeu));
            float parte = Mathf.Clamp01(tempo / tempoParaEntrar);
            float chegada = 1f - (1f - parte) * (1f - parte);
            painel.alpha = chegada;
            lugar.anchoredPosition = partida + Vector2.down * (Mathf.Round(subida * (1f - chegada)) * PixelDaArte.Unidades);
        }

        private void Sair()
        {
            float resta = 1f - Mathf.Clamp01(tempo / tempoParaSair);
            PintarVeu(resta);
            painel.alpha = resta;
        }

        private void PintarVeu(float parte)
        {
            corDoVeu.a = opacidadeDoVeu * parte;
            veu.color = corDoVeu;
        }

        private void Mostrar(bool mostrar)
        {
            veu.gameObject.SetActive(mostrar);
            painel.gameObject.SetActive(mostrar);
            if (!mostrar)
            {
                lugar.anchoredPosition = partida;
            }
        }
    }
}
