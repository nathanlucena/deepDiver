using System;
using UnityEngine;

namespace DeepDiver.Audio
{
    /// <summary>
    /// Volume que o jogador escolheu, guardado no aparelho em porcentagem. Sem escolha, vale o padrão.
    /// </summary>
    public class VolumeEscolhido
    {
        private readonly string chave;
        private readonly Func<float> padrao;
        private int? escolha;

        /// <summary>Lê a escolha guardada: crie a partir do Awake. O padrão vai de 0 a 1.</summary>
        public VolumeEscolhido(string chave, Func<float> padrao)
        {
            this.chave = chave;
            this.padrao = padrao;
            if (PlayerPrefs.HasKey(chave))
            {
                escolha = Mathf.Clamp(PlayerPrefs.GetInt(chave), 0, 100);
            }
        }

        /// <summary>De 0 a 1, para as saídas de som.</summary>
        public float Valor => escolha.HasValue ? escolha.Value / 100f : padrao();

        public int Porcentagem => Mathf.RoundToInt(Valor * 100f);

        /// <summary>Vale na hora, mas só fica para a próxima cena depois do Guardar.</summary>
        public void Mudar(int porcentagem)
        {
            escolha = Mathf.Clamp(porcentagem, 0, 100);
        }

        public void Guardar()
        {
            if (!escolha.HasValue)
            {
                return;
            }
            PlayerPrefs.SetInt(chave, escolha.Value);
            // Grava na hora: no celular o sistema pode encerrar o jogo sem aviso.
            PlayerPrefs.Save();
        }
    }
}
