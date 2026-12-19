using System;
using UnityEngine;

namespace DeepDiver.Combate
{
    /// <summary>
    /// Vida de quem leva dano: o mergulhador e os peixes. Cada dano tira a quantidade dada (1 se não
    /// disser), faz piscar e deixa invulnerável por um instante.
    /// </summary>
    public class Vida : MonoBehaviour
    {
        [SerializeField] private ConfigVida config;

        [Tooltip("Objeto com os sprites que piscam ao levar dano.")]
        [SerializeField] private Transform visual;

        /// <summary>Dispara a cada dano que tira vida, inclusive o último.</summary>
        public event Action AoReceberDano;

        /// <summary>Dispara uma vez só, quando a vida chega a zero.</summary>
        public event Action AoMorrer;

        private SpriteRenderer[] sprites;
        private float invulneravelAte;
        private bool piscando;

        public int Maxima => config.VidaMaxima;
        public int Atual { get; private set; }
        public bool EstaMorto => Atual <= 0;
        public bool EstaInvulneravel => Time.time < invulneravelAte;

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

        /// <summary>Tira a quantidade de vida dada, sem passar de zero. Devolve falso se estava invulnerável ou morto.</summary>
        public bool ReceberDano(int quantidade = 1)
        {
            if (EstaMorto || EstaInvulneravel || quantidade <= 0)
            {
                return false;
            }

            Atual = Mathf.Max(0, Atual - quantidade);
            AoReceberDano?.Invoke();
            if (EstaMorto)
            {
                AoMorrer?.Invoke();
                return true;
            }
            invulneravelAte = Time.time + config.TempoInvulneravel;
            piscando = true;
            return true;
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
