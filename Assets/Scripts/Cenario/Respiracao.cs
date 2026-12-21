using System;
using DeepDiver.Combate;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// O oxigênio do mergulhador no jogo. A barra só gasta no Jogando: para na pausa, na abertura, na descida e
    /// no RumoAoBau inteiro, onde o tempo do jogo anda (diferente do Combo). Vazia, ela tira 1 coração a cada
    /// intervalo. Cumprir a cota devolve uma parte, e abrir o baú enche. A conta fica na classe Oxigenio.
    /// </summary>
    // Depois dos outros no passo de física: a cota ou o baú do mesmo passo já devolveram o ar e já mudaram o
    // estado quando a falta de ar é conferida. E, se ela matar, ninguém mais age no passo depois da morte.
    [DefaultExecutionOrder(10)]
    [RequireComponent(typeof(GerenciadorDaFase))]
    public class Respiracao : MonoBehaviour
    {
        [SerializeField] private ConfigRespiracao config;
        [SerializeField] private ProfundidadeDaPartida profundidade;
        [SerializeField] private Vida vidaDoMergulhador;

        [Header("Depuração")]
        [Tooltip("Escreve no Console a barra a cada 10%, cada reposição e cada coração perdido, ao jogar no Editor.")]
        [SerializeField] private bool logNoEditor = true;

        [Tooltip("O mesmo no aparelho, só em build de desenvolvimento. O build final nunca escreve.")]
        [SerializeField] private bool logNoBuild;

        private GerenciadorDaFase gerenciador;
        private Oxigenio oxigenio;
        private float multiplicadorDoGasto = 1f;
        private int dezenaNoLog;

        /// <summary>Dispara quando a barra recebe oxigênio (cota, baú ou bolha), com o valor já novo.</summary>
        public event Action AoRepor;

        /// <summary>Dispara quando a barra chega a zero. O primeiro coração só sai um intervalo depois.</summary>
        public event Action AoEsvaziar;

        /// <summary>Oxigênio na barra. Cai a cada passo do jogo, sem evento: quem mostra lê a cada quadro.</summary>
        public float Atual => oxigenio.Atual;

        public float Maxima => oxigenio.Maxima;

        /// <summary>Quanto há na barra, de 0 a 1.</summary>
        public float Fracao => oxigenio.Fracao;

        public bool Vazia => oxigenio.Vazia;

        /// <summary>Verdadeiro com a barra abaixo do limite do socorro: a barra e o mergulhador avisam e a bolha vem mais cedo.</summary>
        public bool EmAlerta => oxigenio.Fracao < config.LimiteDoSocorro;

        /// <summary>Gasto por segundo na profundidade atual, com o teto e o multiplicador.</summary>
        public float GastoPorSegundo => config.GastoDoCiclo(profundidade.Ciclo) * multiplicadorDoGasto;

        private void Awake()
        {
            gerenciador = GetComponent<GerenciadorDaFase>();
            oxigenio = new Oxigenio(config.BarraMaxima, config.IntervaloDoDano);
            dezenaNoLog = Dezena;
        }

        private void OnEnable()
        {
            profundidade.AoCumprirCota += DevolverNaCota;
            gerenciador.AoAbrirBau += Encher;
        }

        private void OnDisable()
        {
            profundidade.AoCumprirCota -= DevolverNaCota;
            gerenciador.AoAbrirBau -= Encher;
        }

        private void FixedUpdate()
        {
            if (gerenciador.Estado != EstadoDaFase.Jogando || gerenciador.Pausada || vidaDoMergulhador.EstaMorto)
            {
                return;
            }
            bool tinhaAr = !oxigenio.Vazia;
            int danos = oxigenio.Gastar(Time.fixedDeltaTime, GastoPorSegundo);
            EscreverADezena();
            if (tinhaAr && oxigenio.Vazia)
            {
                AoEsvaziar?.Invoke();
            }
            if (danos > 0)
            {
                vidaDoMergulhador.ReceberDano(OrigemDoDano.FaltaDeAr, danos);
                Escrever($"[Respiração] Sem ar: restam {vidaDoMergulhador.Atual} corações.");
            }
        }

        /// <summary>
        /// Devolve uma parte da barra máxima (0,25 é 25%), sem passar dela. Morto, não respira: devolve falso.
        /// </summary>
        public bool Repor(float fracao)
        {
            if (fracao <= 0f || vidaDoMergulhador.EstaMorto)
            {
                return false;
            }
            float antes = oxigenio.Atual;
            oxigenio.Repor(fracao);
            dezenaNoLog = Dezena;
            Escrever($"[Respiração] Reposição: de {antes:0.0} para {oxigenio.Atual:0.0}.");
            AoRepor?.Invoke();
            return true;
        }

        /// <summary>Multiplica a barra máxima da config. A barra continua na mesma fração. 1 é sem melhoria.</summary>
        public void MultiplicarMaxima(float multiplicador)
        {
            oxigenio.MudarMaxima(config.BarraMaxima * Mathf.Max(0.01f, multiplicador));
        }

        /// <summary>Multiplica o gasto, depois do teto: 0,8 gasta 20% menos em qualquer ciclo. 1 é sem melhoria.</summary>
        public void MultiplicarGasto(float multiplicador)
        {
            multiplicadorDoGasto = Mathf.Max(0f, multiplicador);
        }

        private void DevolverNaCota(int cumprida) => Repor(config.DevolucaoPorAndar);

        private void Encher() => Repor(1f);

        private int Dezena => Mathf.CeilToInt(oxigenio.Fracao * 10f);

        private void EscreverADezena()
        {
            if (Dezena != dezenaNoLog)
            {
                dezenaNoLog = Dezena;
                Escrever($"[Respiração] {oxigenio.Atual:0.0} de {oxigenio.Maxima:0}, gasto {GastoPorSegundo:0.00}/s.");
            }
        }

        private void Escrever(string texto)
        {
            if (Application.isEditor ? logNoEditor : logNoBuild && Debug.isDebugBuild)
            {
                Debug.Log(texto, this);
            }
        }

#if UNITY_EDITOR
        // No menu do componente (os três pontos), com o jogo rodando.
        [ContextMenu("Testar: barra em 30%")]
        private void TestarEm30() => TestarEm(0.3f);

        [ContextMenu("Testar: barra em 10%")]
        private void TestarEm10() => TestarEm(0.1f);

        [ContextMenu("Testar: barra vazia")]
        private void TestarVazia() => TestarEm(0f);

        [ContextMenu("Testar: repor uma bolha")]
        private void TestarBolha()
        {
            if (Application.isPlaying)
            {
                Repor(config.ValorDaBolha);
            }
        }

        private void TestarEm(float fracao)
        {
            if (Application.isPlaying)
            {
                oxigenio = new Oxigenio(oxigenio.Maxima, config.IntervaloDoDano);
                oxigenio.Gastar(1f, oxigenio.Maxima * (1f - fracao));
                dezenaNoLog = Dezena;
                Escrever($"[Respiração] Teste: barra em {oxigenio.Atual:0.0}.");
            }
        }
#endif
    }
}
