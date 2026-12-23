using UnityEngine;

namespace DeepDiver.Coletaveis
{
    /// <summary>
    /// Total de pérolas do jogador, guardado no aparelho entre as partidas. Quem soma é o PerolasDaFase; quem gasta é a
    /// ComprasDaLoja.
    /// </summary>
    public static class CarteiraDePerolas
    {
        // "Pérola" é nome provisório da moeda. Mudar a chave zera o total de quem já jogou.
        private const string Chave = "DeepDiver.Perolas";

        public static int Total => PlayerPrefs.GetInt(Chave, 0);

        public static void Somar(int quantidade)
        {
            PlayerPrefs.SetInt(Chave, Total + quantidade);
            // Grava na hora: no celular o sistema pode encerrar o jogo sem aviso.
            PlayerPrefs.Save();
        }

        /// <summary>
        /// Tira do total. Falso, sem mudar nada, se faltam pérolas. Não grava no aparelho: quem compra marca a compra
        /// e chama PlayerPrefs.Save, para o gasto e a compra irem juntos.
        /// </summary>
        public static bool Gastar(int quantidade)
        {
            if (quantidade < 0 || quantidade > Total)
            {
                return false;
            }
            PlayerPrefs.SetInt(Chave, Total - quantidade);
            return true;
        }
    }
}
