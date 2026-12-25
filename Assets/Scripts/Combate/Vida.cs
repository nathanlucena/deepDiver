using System;
using UnityEngine;

namespace DeepDiver.Combate
{
    /// <summary>De onde veio o dano. A falta de ar não é um golpe: a invulnerabilidade não a barra.</summary>
    public enum OrigemDoDano
    {
        Arma,
        Peixe,
        FaltaDeAr
    }

    /// <summary>
    /// Vida de quem leva dano: o mergulhador e os peixes. Cada golpe tira a quantidade dada (1 se não
    /// disser), faz piscar e deixa invulnerável por um instante. A falta de ar passa pela invulnerabilidade
    /// e não dá nenhuma: ficar sem ar não protege dos peixes.
    /// </summary>
    public class Vida : MonoBehaviour
    {
        [SerializeField] private ConfigVida config;

        [Tooltip("Objeto com os sprites que piscam ao levar dano.")]
        [SerializeField] private Transform visual;

        /// <summary>Dispara a cada dano que tira vida, inclusive o último.</summary>
        public event Action AoReceberDano;

        /// <summary>Dispara a cada cura que devolve vida, com o Atual já novo.</summary>
        public event Action AoCurar;

        /// <summary>Dispara quando a vida máxima muda, com a Maxima já nova.</summary>
        public event Action AoMudarMaxima;

        /// <summary>Dispara uma vez só, quando a vida chega a zero.</summary>
        public event Action AoMorrer;

        private SpriteRenderer[] sprites;
        private float invulneravelAte;
        private bool piscando;
        private int daLoja;
        private int aMais;

        /// <summary>A da config, mais o que a roupa da loja e as cartas deram.</summary>
        public int Maxima => Base + aMais;

        private int Base => config.VidaMaxima + daLoja;
        public int Atual { get; private set; }
        public bool EstaMorto => Atual <= 0;
        public bool EstaCheia => Atual >= Maxima;
        public bool EstaInvulneravel => Time.time < invulneravelAte;

        /// <summary>
        /// Com verdadeiro, nenhum golpe tira vida, sem piscar e sem limite de tempo: é o estado de um inimigo que
        /// não pode morrer agora, como o baiacu inflado. A falta de ar continua valendo. Quem liga desliga.
        /// </summary>
        public bool Imune { get; set; }

        /// <summary>
        /// Chamado a cada golpe que ia tirar vida. Devolvendo verdadeiro, o golpe é barrado: nada de vida a menos, e
        /// a invulnerabilidade de um golpe vale sem piscar, para o mesmo peixe não acertar no passo seguinte. A falta
        /// de ar não passa por aqui. É a porta da Bolha Escudo.
        /// </summary>
        public Func<bool> Bloqueio { get; set; }

        private void Awake()
        {
            Atual = config.VidaMaxima;
            sprites = visual.GetComponentsInChildren<SpriteRenderer>();
        }

        private void Update()
        {
            if (!piscando)
            {
                return;
            }
            piscando = EstaInvulneravel;
            float resta = invulneravelAte - Time.time;
            bool apagado = piscando && Mathf.FloorToInt(resta / config.IntervaloPiscar) % 2 == 1;
            MostrarSprites(!apagado);
        }

        /// <summary>
        /// Tira a quantidade de vida dada, sem passar de zero. Devolve falso se estava morto ou, num golpe,
        /// invulnerável.
        /// </summary>
        public bool ReceberDano(OrigemDoDano origem, int quantidade = 1)
        {
            bool golpe = origem != OrigemDoDano.FaltaDeAr;
            if (EstaMorto || (golpe && (EstaInvulneravel || Imune)) || quantidade <= 0)
            {
                return false;
            }
            if (golpe && Bloqueio != null && Bloqueio())
            {
                invulneravelAte = Time.time + config.TempoInvulneravel;
                return false;
            }

            Atual = Mathf.Max(0, Atual - quantidade);
            AoReceberDano?.Invoke();
            if (EstaMorto)
            {
                // A falta de ar mata também no meio do pisca. Antes do AoMorrer: quem ouve ainda desliga o que
                // não deve aparecer, como as partes da arma.
                piscando = false;
                MostrarSprites(true);
                AoMorrer?.Invoke();
                return true;
            }
            if (golpe)
            {
                invulneravelAte = Time.time + config.TempoInvulneravel;
                piscando = true;
            }
            return true;
        }

        /// <summary>Devolve a quantidade de vida dada, até a máxima. Devolve falso se já estava cheia ou morto.</summary>
        public bool Curar(int quantidade = 1)
        {
            if (EstaMorto || EstaCheia || quantidade <= 0)
            {
                return false;
            }
            Atual = Mathf.Min(Maxima, Atual + quantidade);
            AoCurar?.Invoke();
            return true;
        }

        /// <summary>
        /// Põe a vida máxima na base + a quantidade, sem passar do teto e sem ficar abaixo da base. A vida atual não
        /// sobe junto: quem quer curar chama o Curar. Se a máxima cair abaixo da atual, a atual acompanha.
        /// </summary>
        public void DefinirMaximaAMais(int quantidade, int teto)
        {
            int novo = Mathf.Clamp(quantidade, 0, Mathf.Max(0, teto - Base));
            if (novo == aMais)
            {
                return;
            }
            aMais = novo;
            Atual = Mathf.Min(Atual, Maxima);
            AoMudarMaxima?.Invoke();
        }

        /// <summary>
        /// Troca a vida de partida, sem ficar abaixo da config, e enche. É da roupa da loja, no começo da partida; as
        /// cartas somam por cima.
        /// </summary>
        public void DefinirBase(int coracoes)
        {
            daLoja = Mathf.Max(0, coracoes - config.VidaMaxima);
            Atual = Maxima;
            AoMudarMaxima?.Invoke();
        }

        /// <summary>
        /// Deixa invulnerável, piscando, pelos segundos dados, contados no tempo do jogo. Não encurta uma
        /// invulnerabilidade mais longa que já esteja valendo.
        /// </summary>
        public void Proteger(float segundos)
        {
            if (EstaMorto || segundos <= 0f)
            {
                return;
            }
            invulneravelAte = Mathf.Max(invulneravelAte, Time.time + segundos);
            piscando = true;
        }

        private void MostrarSprites(bool mostrar)
        {
            foreach (SpriteRenderer sprite in sprites)
            {
                sprite.enabled = mostrar;
            }
        }
    }
}
