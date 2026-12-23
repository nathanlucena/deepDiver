using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// O andar mais fundo a que o jogador já chegou, salvo no aparelho. Muda só na derrota: quem sai pela pausa não
    /// registra.
    /// </summary>
    public static class RecordeDeProfundidade
    {
        private const string Chave = "DeepDiver.Recorde";

        // Toda partida começa no andar 1: morrer nele não é recorde.
        private const int Inicio = 1;

        public static int Atual => Mathf.Max(Inicio, PlayerPrefs.GetInt(Chave, Inicio));

        /// <summary>Guarda o andar se ele passou do recorde. Devolve verdadeiro só nesse caso: igualar não conta.</summary>
        public static bool Registrar(int andar)
        {
            if (andar <= Atual)
            {
                return false;
            }
            PlayerPrefs.SetInt(Chave, andar);
            // Grava na hora: no celular o sistema pode encerrar o jogo sem aviso.
            PlayerPrefs.Save();
            return true;
        }
    }
}
