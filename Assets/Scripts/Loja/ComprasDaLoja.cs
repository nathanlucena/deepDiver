using System;
using DeepDiver.Coletaveis;
using UnityEngine;

namespace DeepDiver.Loja
{
    /// <summary>
    /// O que o jogador comprou na loja e a arma em uso, guardados no aparelho entre as partidas. Nomes, preços e
    /// valores vêm da ConfigLoja. Paga com a CarteiraDePerolas.
    /// </summary>
    public static class ComprasDaLoja
    {
        // Mudar as chaves apaga as compras de quem já jogou.
        private const string ChaveDoItem = "DeepDiver.Loja.Item.";
        private const string ChaveDaArma = "DeepDiver.Loja.Arma.";
        private const string ChaveDaArmaEmUso = "DeepDiver.Loja.ArmaEmUso";

        /// <summary>Dispara depois de uma compra ou de trocar a arma em uso.</summary>
        public static event Action AoMudar;

        /// <summary>Nível que o jogador tem do item. 0: não tem.</summary>
        public static int Nivel(ConfigLoja loja, ItemDaLoja tipo)
        {
            ConfigLoja.Item item = loja.DoTipo(tipo);
            return Mathf.Clamp(PlayerPrefs.GetInt(ChaveDoItem + tipo, 0), item.NivelInicial, item.NivelMaximo);
        }

        /// <summary>Valor do efeito do item no nível que o jogador tem.</summary>
        public static float Valor(ConfigLoja loja, ItemDaLoja tipo)
        {
            return loja.DoTipo(tipo).Valor(Nivel(loja, tipo));
        }

        /// <summary>Compra o próximo nível do item. Falso, sem mudar nada, no nível máximo ou sem pérolas.</summary>
        public static bool ComprarNivel(ConfigLoja loja, ItemDaLoja tipo)
        {
            ConfigLoja.Item item = loja.DoTipo(tipo);
            int proximo = Nivel(loja, tipo) + 1;
            if (proximo > item.NivelMaximo || !CarteiraDePerolas.Gastar(item.DoNivel(proximo).Preco))
            {
                return false;
            }
            PlayerPrefs.SetInt(ChaveDoItem + tipo, proximo);
            Gravar();
            return true;
        }

        /// <summary>Verdadeiro para a arma inicial, a primeira da lista, e para as compradas.</summary>
        public static bool Tem(ConfigLoja loja, ConfigLoja.ArmaDaLoja arma)
        {
            return arma == loja.Armas[0] || PlayerPrefs.GetInt(ChaveDaArma + arma.Chave, 0) == 1;
        }

        /// <summary>A arma escolhida pelo jogador, ou a inicial se ele não escolheu ou a escolhida saiu da loja.</summary>
        public static ConfigLoja.ArmaDaLoja ArmaEmUso(ConfigLoja loja)
        {
            string chave = PlayerPrefs.GetString(ChaveDaArmaEmUso, string.Empty);
            foreach (ConfigLoja.ArmaDaLoja arma in loja.Armas)
            {
                if (arma.Chave == chave && Tem(loja, arma))
                {
                    return arma;
                }
            }
            return loja.Armas[0];
        }

        /// <summary>Compra a arma e já a põe em uso. Falso, sem mudar nada, se já a tem ou faltam pérolas.</summary>
        public static bool ComprarArma(ConfigLoja loja, ConfigLoja.ArmaDaLoja arma)
        {
            if (Tem(loja, arma) || !CarteiraDePerolas.Gastar(arma.Preco))
            {
                return false;
            }
            PlayerPrefs.SetInt(ChaveDaArma + arma.Chave, 1);
            PlayerPrefs.SetString(ChaveDaArmaEmUso, arma.Chave);
            Gravar();
            return true;
        }

        /// <summary>Troca a arma em uso, de graça. Falso se o jogador não tem a arma.</summary>
        public static bool Usar(ConfigLoja loja, ConfigLoja.ArmaDaLoja arma)
        {
            if (!Tem(loja, arma))
            {
                return false;
            }
            PlayerPrefs.SetString(ChaveDaArmaEmUso, arma.Chave);
            Gravar();
            return true;
        }

        // O gasto e a compra vão juntos para o aparelho: nunca fica salvo só um dos dois.
        private static void Gravar()
        {
            PlayerPrefs.Save();
            AoMudar?.Invoke();
        }
    }
}
