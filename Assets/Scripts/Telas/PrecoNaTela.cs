using System;
using DeepDiver.Hud;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Telas
{
    /// <summary>
    /// O preço num botão da loja: a pérola e o número, centrados juntos. Medidas em pixels da arte, do canto do botão.
    /// </summary>
    [Serializable]
    public class PrecoNaTela
    {
        [SerializeField] private GameObject botao;
        [SerializeField] private Image perola;
        [SerializeField] private NumeroNaTela numero;
        [SerializeField] private Color cor = Color.white;
        [SerializeField] private int larguraDoBotao = 54;
        [SerializeField] private int yDaPerola = 4;
        [SerializeField] private int yDoNumero = 7;
        [SerializeField, Min(0)] private int perolaAteONumero = 2;

        public void Mostrar(int preco)
        {
            botao.SetActive(true);
            int perolaInteira = (int)perola.sprite.rect.width + perolaAteONumero;
            int x = (larguraDoBotao - perolaInteira - numero.Escrever(preco)) / 2;
            numero.Pintar(cor);
            PixelDaArte.Posicionar(perola, x, yDaPerola);
            numero.Posicionar(x + perolaInteira, yDoNumero);
        }

        public void Esconder() => botao.SetActive(false);
    }
}
