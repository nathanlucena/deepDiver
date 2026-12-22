using System;
using System.Collections.Generic;
using UnityEngine;

namespace DeepDiver.Cartas
{
    /// <summary>
    /// As cartas escolhidas na partida e o nível de cada uma. Fica na cena da fase: recomeçar recarrega a cena, e a
    /// partida nova começa sem carta nenhuma. Quem aplica cada carta ouve AoEscolher ou lê Nivel.
    /// </summary>
    public class CartasDaPartida : MonoBehaviour
    {
        [SerializeField] private ConfigCartas config;

        private readonly int[] niveis = new int[Enum.GetValues(typeof(TipoDeCarta)).Length];
        private readonly List<CartaOferecida> oferta = new List<CartaOferecida>();

        /// <summary>Dispara ao escolher uma carta, com o tipo e o nível novo dela.</summary>
        public event Action<TipoDeCarta, int> AoEscolher;

        public ConfigCartas Config => config;

        /// <summary>Nível da carta na partida, de 0 (não tem) a 5.</summary>
        public int Nivel(TipoDeCarta tipo) => niveis[(int)tipo];

        /// <summary>
        /// Sorteia as cartas do baú da profundidade cumprida. A lista devolvida é reaproveitada no próximo sorteio.
        /// </summary>
        public IReadOnlyList<CartaOferecida> Sortear(int profundidadeCumprida)
        {
            SorteioDeCartas.Sortear(niveis, config.TetoDoBau(profundidadeCumprida), config.CartasPorBau,
                maximo => UnityEngine.Random.Range(0, maximo), oferta);
            Debug.Log($"[Cartas] Baú da profundidade {profundidadeCumprida} (até o nível " +
                      $"{config.TetoDoBau(profundidadeCumprida)}): {string.Join(", ", oferta)}.");
            return oferta;
        }

        /// <summary>Sobe a carta um nível e avisa quem a aplica.</summary>
        public void Escolher(TipoDeCarta tipo)
        {
            int nivel = Mathf.Min(niveis[(int)tipo] + 1, ConfigCartas.NivelMaximo);
            niveis[(int)tipo] = nivel;
            Debug.Log($"[Cartas] Escolhida: {tipo} {nivel}.");
            AoEscolher?.Invoke(tipo, nivel);
        }
    }
}
