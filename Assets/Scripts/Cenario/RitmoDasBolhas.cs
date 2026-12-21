using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Quando vem a próxima bolha de oxigênio. Não lê o relógio nem sorteia sozinha: quem usa passa os segundos
    /// do jogo e o número sorteado.
    /// </summary>
    public class RitmoDasBolhas
    {
        /// <summary>Segundos até a próxima bolha. Zero ou menos: já pode nascer.</summary>
        public float Falta { get; private set; }

        public bool Pronta => Falta <= 0f;

        /// <summary>
        /// Segundos, em média, entre duas bolhas, para elas reporem a parte dada (fator) do que a barra gasta.
        /// Sem gasto ou sem reposição, é infinito: não vem bolha.
        /// </summary>
        public static float Media(float oxigenioDaBolha, float gastoPorSegundo, float fator)
        {
            float reposto = gastoPorSegundo * fator;
            return reposto > 0f ? oxigenioDaBolha / reposto : float.PositiveInfinity;
        }

        /// <summary>Marca a próxima, a partir de agora.</summary>
        /// <param name="variacao">Segundos a mais ou a menos, no máximo, em volta da média.</param>
        /// <param name="sorteio">De 0 (a mais cedo) a 1 (a mais tarde).</param>
        public void Marcar(float media, float variacao, float sorteio)
        {
            Falta = Mathf.Max(0f, media + Mathf.Lerp(-variacao, variacao, sorteio));
        }

        /// <summary>Encurta uma espera longa até o máximo dado. Uma espera menor fica como está.</summary>
        public void Socorrer(float maximo) => Falta = Mathf.Min(Falta, maximo);

        public void Passar(float segundos) => Falta -= segundos;
    }
}
