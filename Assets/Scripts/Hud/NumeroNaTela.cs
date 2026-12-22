using System;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Hud
{
    /// <summary>
    /// Número escrito com as imagens dos algarismos, cada um com a própria largura. Medidas em pixels da arte.
    /// </summary>
    [Serializable]
    public class NumeroNaTela
    {
        [Tooltip("Da esquerda para a direita. A quantidade limita o maior número mostrado.")]
        [SerializeField] private Image[] algarismos;

        [Tooltip("De 0 a 9.")]
        [SerializeField] private Sprite[] numeros;

        [Tooltip("Pixels entre um algarismo e outro.")]
        [SerializeField, Min(0)] private int espaco = 1;

        /// <summary>Troca as imagens e devolve a largura do número. Depois chame o Posicionar.</summary>
        public int Escrever(int numero)
        {
            int limite = 1;
            for (int i = 0; i < algarismos.Length; i++)
            {
                limite *= 10;
            }
            numero = Mathf.Min(numero, limite - 1);

            int divisor = 1;
            while (numero / divisor >= 10)
            {
                divisor *= 10;
            }

            int largura = -espaco;
            foreach (Image algarismo in algarismos)
            {
                algarismo.enabled = divisor > 0;
                if (divisor > 0)
                {
                    algarismo.sprite = numeros[numero / divisor % 10];
                    divisor /= 10;
                    largura += (int)algarismo.sprite.rect.width + espaco;
                }
            }
            return largura;
        }

        /// <summary>Lugar do canto de cima, à esquerda, do primeiro algarismo.</summary>
        public void Posicionar(int x, int y)
        {
            foreach (Image algarismo in algarismos)
            {
                if (algarismo.enabled)
                {
                    PixelDaArte.Posicionar(algarismo, x, y);
                    x += (int)algarismo.sprite.rect.width + espaco;
                }
            }
        }

        /// <summary>Apaga todos os algarismos. O próximo Escrever mostra de novo.</summary>
        public void Esconder()
        {
            foreach (Image algarismo in algarismos)
            {
                algarismo.enabled = false;
            }
        }

        public void Pintar(Color cor)
        {
            foreach (Image algarismo in algarismos)
            {
                algarismo.color = cor;
            }
        }
    }
}
