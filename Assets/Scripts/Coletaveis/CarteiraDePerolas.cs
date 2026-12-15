using System;
using UnityEngine;

namespace DeepDiver.Coletaveis
{
    /// <summary>Total de pérolas do jogador, guardado no aparelho entre as partidas.</summary>
    public static class CarteiraDePerolas
    {
        // "Pérola" é nome provisório da moeda. Mudar a chave zera o total de quem já jogou.
        private const string Chave = "DeepDiver.Perolas";

        /// <summary>Dispara depois de cada pérola somada. É estático: quem assina precisa cancelar no OnDisable.</summary>
        public static event Action AoSomar;

        public static int Total => PlayerPrefs.GetInt(Chave, 0);

        public static void Somar(int quantidade)
        {
            PlayerPrefs.SetInt(Chave, Total + quantidade);
            // Grava na hora: no celular o sistema pode encerrar o jogo sem aviso.
            PlayerPrefs.Save();
            AoSomar?.Invoke();
        }
    }
}
