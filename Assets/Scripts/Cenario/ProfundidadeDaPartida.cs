using System;
using DeepDiver.Peixes;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Profundidade da partida e a cota de peixes de cada uma. A partida começa na profundidade 1, e cada cota
    /// cumprida soma 1. Quem precisa saber o quanto o mergulhador desceu (baú, descida, derrota) lê daqui.
    /// Peixe retirado da tela sem morrer não conta.
    /// </summary>
    public class ProfundidadeDaPartida : MonoBehaviour
    {
        [SerializeField] private ConfigFase config;
        [SerializeField] private Fase fase;

        /// <summary>Dispara a cada peixe derrotado e a cada troca de profundidade, com os números já certos.</summary>
        public event Action AoMudar;

        /// <summary>
        /// Dispara uma vez por cota cumprida, com a profundidade cumprida. A Profundidade já é a seguinte.
        /// </summary>
        public event Action<int> AoCumprirCota;

        /// <summary>A partir de 1.</summary>
        public int Profundidade { get; private set; } = 1;

        /// <summary>Ciclo da profundidade atual, a partir de 0. A dificuldade cresce com ele.</summary>
        public int Ciclo => config.CicloDaProfundidade(Profundidade);

        /// <summary>Peixes derrotados na profundidade atual.</summary>
        public int Derrotados { get; private set; }

        /// <summary>Peixes a derrotar na profundidade atual.</summary>
        public int Cota => config.CotaDaProfundidade(Profundidade);

        /// <summary>Quantos faltam para cumprir a cota da profundidade atual.</summary>
        public int Faltam => Mathf.Max(0, Cota - Derrotados);

        /// <summary>Verdadeiro se cumprir a cota da profundidade dada traz o baú.</summary>
        public bool TemBau(int profundidadeCumprida) => profundidadeCumprida % config.ProfundidadesEntreBaus == 0;

        private void OnEnable() => fase.AoPeixeMorrer += Contar;

        private void OnDisable() => fase.AoPeixeMorrer -= Contar;

        private void Contar(Peixe peixe)
        {
            Derrotados++;
            if (Derrotados < Cota)
            {
                AoMudar?.Invoke();
                return;
            }
            int cumprida = Profundidade;
            Profundidade++;
            Derrotados = 0;
            Debug.Log($"[Fase] Cota da profundidade {cumprida} cumprida. Agora: profundidade {Profundidade}, " +
                      $"cota {Cota}.");
            AoMudar?.Invoke();
            AoCumprirCota?.Invoke(cumprida);
        }
    }
}
