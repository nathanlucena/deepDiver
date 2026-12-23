using System;
using System.Collections.Generic;
using DeepDiver.Combate;
using UnityEngine;

namespace DeepDiver.Loja
{
    /// <summary>
    /// Catálogo da loja: os itens com nível e as armas, com nome, preço e efeito. Arma nova é uma ConfigArma e mais
    /// uma linha em Armas. O que o jogador já comprou fica na ComprasDaLoja.
    /// </summary>
    [CreateAssetMenu(fileName = "ConfigLoja", menuName = "DeepDiver/Config da loja")]
    public class ConfigLoja : ScriptableObject
    {
        [Serializable]
        public class Nivel
        {
            [SerializeField] private string nome;
            [SerializeField, Min(0)] private int preco;

            [Tooltip("Valor do efeito neste nível: corações, oxigênio, parte tirada do turvo ou da escuridão (0 a 1) " +
                     "ou velocidade do nado.")]
            [SerializeField] private float valor;

            public string Nome => nome;
            public int Preco => preco;
            public float Valor => valor;
        }

        [Serializable]
        public class Item
        {
            [SerializeField] private ItemDaLoja tipo;

            [Tooltip("Nível que o jogador já tem sem comprar. 0: começa sem o item.")]
            [SerializeField, Min(0)] private int nivelInicial;

            [Tooltip("Valor do efeito sem nenhum nível.")]
            [SerializeField] private float valorSemNivel;

            [Tooltip("Do nível 1 em diante.")]
            [SerializeField] private Nivel[] niveis = Array.Empty<Nivel>();

            public ItemDaLoja Tipo => tipo;
            public int NivelInicial => nivelInicial;
            public int NivelMaximo => niveis.Length;

            /// <summary>Dados do nível, de 1 ao máximo.</summary>
            public Nivel DoNivel(int nivel) => niveis[nivel - 1];

            /// <summary>Valor do efeito no nível dado; 0 é sem o item.</summary>
            public float Valor(int nivel) => nivel <= 0 ? valorSemNivel : DoNivel(nivel).Valor;
        }

        [Serializable]
        public class ArmaDaLoja
        {
            [Tooltip("Identifica a arma nas compras salvas no aparelho. Única e fixa: mudar faz quem comprou perder a arma.")]
            [SerializeField] private string chave;
            [SerializeField] private string nome;

            [Tooltip("Preço em pérolas. A primeira arma da lista é a inicial: o jogador já a tem, e o preço não conta.")]
            [SerializeField, Min(0)] private int preco;

            [Tooltip("Números da arma na partida.")]
            [SerializeField] private ConfigArma config;

            [Header("Barras da tela")]
            [Tooltip("Recarga mais curta, barra maior.")]
            [SerializeField, Range(1, 5)] private int rapidez = 1;
            [SerializeField, Range(1, 5)] private int alcance = 1;

            public string Chave => chave;
            public string Nome => nome;
            public int Preco => preco;
            public ConfigArma Config => config;
            public int Rapidez => rapidez;
            public int Alcance => alcance;
        }

        [SerializeField] private Item[] itens = Array.Empty<Item>();

        [Tooltip("Na ordem da tela. A primeira é a arma com que o jogador começa.")]
        [SerializeField] private ArmaDaLoja[] armas = Array.Empty<ArmaDaLoja>();

        public IReadOnlyList<Item> Itens => itens;
        public IReadOnlyList<ArmaDaLoja> Armas => armas;

        public Item DoTipo(ItemDaLoja tipo)
        {
            foreach (Item item in itens)
            {
                if (item.Tipo == tipo)
                {
                    return item;
                }
            }
            throw new ArgumentException($"[ConfigLoja] Falta o item {tipo} em {name}.");
        }

        private void OnValidate()
        {
            var chaves = new HashSet<string>();
            foreach (ArmaDaLoja arma in armas)
            {
                if (string.IsNullOrEmpty(arma.Chave) || !chaves.Add(arma.Chave))
                {
                    Debug.LogWarning($"[ConfigLoja] A arma \"{arma.Nome}\" está sem chave ou com chave repetida.", this);
                }
            }
        }
    }
}
