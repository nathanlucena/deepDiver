using System;
using System.Collections.Generic;

namespace DeepDiver.Cartas
{
    /// <summary>
    /// Sorteio das cartas de um baú (DIVE-76). Cada carta oferecida mostra o próximo nível do jogador: nova = I,
    /// repetida = atual + 1. Só entra a carta cujo próximo nível cabe no teto do baú, e a carta em V sai do sorteio.
    /// As cartas oferecidas são sempre diferentes; com menos possíveis do que o pedido, vêm as que houver.
    /// </summary>
    public static class SorteioDeCartas
    {
        private static readonly TipoDeCarta[] Todas = (TipoDeCarta[])Enum.GetValues(typeof(TipoDeCarta));

        /// <param name="niveis">Nível do jogador em cada carta, na ordem de TipoDeCarta. 0 = não tem.</param>
        /// <param name="teto">O maior nível que o baú oferece.</param>
        /// <param name="quantas">Quantas cartas oferecer.</param>
        /// <param name="sortear">Devolve um inteiro de 0 até o valor dado, sem ele. Nos testes, pode ser fixo.</param>
        /// <param name="saida">Recebe as cartas oferecidas. É esvaziada antes.</param>
        public static void Sortear(IReadOnlyList<int> niveis, int teto, int quantas, Func<int, int> sortear,
            List<CartaOferecida> saida)
        {
            saida.Clear();
            var possiveis = new List<CartaOferecida>(Todas.Length);
            foreach (TipoDeCarta tipo in Todas)
            {
                int atual = niveis[(int)tipo];
                if (atual < ConfigCartas.NivelMaximo && atual + 1 <= teto)
                {
                    possiveis.Add(new CartaOferecida(tipo, atual));
                }
            }
            // Embaralha só o que vai ser usado: cada posição recebe uma das que sobraram.
            for (int i = 0; i < possiveis.Count && saida.Count < quantas; i++)
            {
                int outra = i + sortear(possiveis.Count - i);
                (possiveis[i], possiveis[outra]) = (possiveis[outra], possiveis[i]);
                saida.Add(possiveis[i]);
            }
        }
    }
}
