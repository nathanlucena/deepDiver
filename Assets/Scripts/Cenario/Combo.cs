using System;
using DeepDiver.Peixes;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Conta os peixes derrotados em sequência. Cada um soma 1 e enche a barra de tempo; quando ela
    /// esvazia, o combo volta a zero. Com o baú na tela (RumoAoBau) o tempo anda: a barra segue
    /// esvaziando enquanto o mergulhador vai até o baú, e pode zerar o combo no caminho. A pausa e a
    /// descida param o tempo, e a barra espera junto. Na derrota o combo congela como está e deixa de
    /// contar.
    /// </summary>
    // Antes dos outros, para assinar a morte do peixe antes da ProfundidadeDaPartida: quando a cota
    // pede o baú ou a descida, o último peixe já está somado. E assina o AoPerder antes da tela do fim
    // e do som, para quem ouvir a derrota já encontrar o combo congelado.
    [DefaultExecutionOrder(-10)]
    [RequireComponent(typeof(GerenciadorDaFase))]
    public class Combo : MonoBehaviour
    {
        [SerializeField] private ConfigCombo config;
        [SerializeField] private Fase fase;

        [Header("Depuração")]
        [Tooltip("Escreve no Console cada mudança do combo, ao jogar no Editor.")]
        [SerializeField] private bool logNoEditor = true;

        [Tooltip("O mesmo no aparelho, só em build de desenvolvimento. O build final nunca escreve.")]
        [SerializeField] private bool logNoBuild;

        private GerenciadorDaFase gerenciador;
        private float esvaziaEm;
        private bool parado;
        private float restaAoParar;

        /// <summary>Dispara a cada peixe somado, com o valor novo, e com 0 quando o combo acaba.</summary>
        public event Action<int> AoMudar;

        /// <summary>
        /// Dispara quando a barra esvazia, com o valor que o combo tinha, logo depois do AoMudar com 0.
        /// Na derrota não dispara: o combo em andamento continua no Valor.
        /// </summary>
        public event Action<int> AoAcabar;

        /// <summary>Peixes do combo atual. Zero é sem combo.</summary>
        public int Valor { get; private set; }

        /// <summary>Quanto resta da barra, de 0 a 1. Muda a cada quadro, sem evento.</summary>
        public float Resta
        {
            get
            {
                if (parado)
                {
                    return restaAoParar;
                }
                return Valor == 0 ? 0f : Mathf.Clamp01((esvaziaEm - Time.time) / config.TempoDaBarra);
            }
        }

        private void Awake()
        {
            gerenciador = GetComponent<GerenciadorDaFase>();
        }

        private void OnEnable()
        {
            fase.AoPeixeMorrer += Somar;
            gerenciador.AoPerder += Parar;
        }

        private void OnDisable()
        {
            fase.AoPeixeMorrer -= Somar;
            gerenciador.AoPerder -= Parar;
        }

        // Com o jogo pausado o FixedUpdate não roda e o Time.time não anda: a barra espera junto.
        private void FixedUpdate() => ConferirBarra();

        private void Somar(Peixe peixe)
        {
            if (parado)
            {
                return;
            }
            // O golpe pode vir antes do FixedUpdate deste objeto: a barra já vazia acaba o combo do mesmo jeito.
            ConferirBarra();
            Valor++;
            esvaziaEm = Time.time + config.TempoDaBarra;
            Escrever($"[Combo] {Valor}");
            AoMudar?.Invoke(Valor);
        }

        private void ConferirBarra()
        {
            if (parado || Valor == 0 || Time.time < esvaziaEm)
            {
                return;
            }
            int final = Valor;
            Valor = 0;
            Escrever($"[Combo] fim em {final}");
            AoMudar?.Invoke(0);
            AoAcabar?.Invoke(final);
        }

        private void Parar()
        {
            restaAoParar = Resta;
            parado = true;
        }

        private void Escrever(string texto)
        {
            if (Application.isEditor ? logNoEditor : logNoBuild && Debug.isDebugBuild)
            {
                Debug.Log(texto, this);
            }
        }
    }
}
