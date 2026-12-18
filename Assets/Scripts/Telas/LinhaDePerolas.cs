using System;
using DeepDiver.Hud;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Telas
{
    /// <summary>
    /// Uma linha de pérolas numa tela: a pérola e o número, presos à direita, com o + opcional na frente do número.
    /// Medidas em pixels da arte, do canto de cima à esquerda do painel.
    /// </summary>
    [Serializable]
    public class LinhaDePerolas
    {
        [Tooltip("A quantidade de algarismos limita o maior número mostrado.")]
        [SerializeField] private NumeroNaTela numero;
        [SerializeField] private Color cor = Color.white;
        [SerializeField] private Image perola;

        [Tooltip("O + antes do número, só acima de zero. Vazio na linha sem sinal.")]
        [SerializeField] private Image sinal;

        [Tooltip("Onde o número termina.")]
        [SerializeField] private int direita = 140;
        [SerializeField] private int yDoNumero = 51;
        [SerializeField] private int yDaPerola = 48;

        [Tooltip("Pixels entre o + e o número, os mesmos entre os algarismos.")]
        [SerializeField, Min(0)] private int espaco = 1;

        [SerializeField, Min(0)] private int perolaAteONumero = 3;

        public void Mostrar(int quantidade)
        {
            int x = direita - numero.Escrever(quantidade);
            numero.Pintar(cor);
            numero.Posicionar(x, yDoNumero);
            bool comSinal = sinal != null && quantidade > 0;
            if (sinal != null)
            {
                sinal.enabled = comSinal;
            }
            if (comSinal)
            {
                x -= (int)sinal.sprite.rect.width + espaco;
                sinal.color = cor;
                PixelDaArte.Posicionar(sinal, x, yDoNumero);
            }
            PixelDaArte.Posicionar(perola, x - perolaAteONumero - (int)perola.sprite.rect.width, yDaPerola);
        }
    }
}
