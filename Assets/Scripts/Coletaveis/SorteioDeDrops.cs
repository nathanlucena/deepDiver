using UnityEngine;

namespace DeepDiver.Coletaveis
{
    /// <summary>O que um peixe solta além da pérola de sempre.</summary>
    public readonly struct DropsDoPeixe
    {
        public readonly bool Coracao;

        /// <summary>A segunda pérola da dupla.</summary>
        public readonly bool PerolaDupla;

        /// <summary>A pérola que entra no lugar do coração, com a vida cheia.</summary>
        public readonly bool PerolaDoCoracao;

        public DropsDoPeixe(bool coracao, bool perolaDupla, bool perolaDoCoracao)
        {
            Coracao = coracao;
            PerolaDupla = perolaDupla;
            PerolaDoCoracao = perolaDoCoracao;
        }
    }

    /// <summary>
    /// A conta do que um peixe solta. Não sorteia sozinha: quem usa passa os dois números sorteados, de 0 a 1. O
    /// coração e a dupla são independentes, e podem sair do mesmo peixe.
    /// </summary>
    public static class SorteioDeDrops
    {
        /// <param name="bonusDaDupla">Soma na chance da dupla: 0,6 é mais 60 pontos.</param>
        /// <param name="tetoDaDupla">A chance da dupla não passa disto, com o bônus.</param>
        public static DropsDoPeixe Sortear(ConfigDrops.Chances chances, float bonusDaDupla, float tetoDaDupla,
            bool vidaCheia, float sorteioDoCoracao, float sorteioDaDupla)
        {
            bool coracao = Saiu(chances.coracao, sorteioDoCoracao);
            bool dupla = Saiu(ChanceDaDupla(chances.perolaDupla, bonusDaDupla, tetoDaDupla), sorteioDaDupla);
            return new DropsDoPeixe(coracao && !vidaCheia, dupla, coracao && vidaCheia);
        }

        public static float ChanceDaDupla(float chance, float bonus, float teto) => Mathf.Min(chance + bonus, teto);

        // O Random.value pode dar 1: com chance de 100%, ele também conta.
        private static bool Saiu(float chance, float sorteio) => sorteio < chance || chance >= 1f;
    }
}
