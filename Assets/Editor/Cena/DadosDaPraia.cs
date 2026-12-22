using System;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Lê o praia.json (camadas do cenário, gravado pelo praia.py) e o entrada.json (a personagem na
    /// praia, com o mergulhador de 32 pixels por unidade). Medidas em pixels do jogo, do canto de cima à esquerda.
    /// </summary>
    public class DadosDaPraia
    {
        private const string CaminhoDoCenario = "pixel-art/praia/pecas/praia.json";
        private const string CaminhoDaEntrada = "pixel-art/mergulhador/base/jogo/entrada.json";

        // Os nomes dos campos são os do JSON.
        [Serializable]
        public class Camada
        {
            public string peca;
            public int[] xy;
            public int[] quadros;
            public float fps;
            public float px_por_segundo;
            public int desde = -50;
            public int volta;
            public int repete;
            public int corte;
            public bool do_fundo;
        }

        [Serializable]
        public class Animacao
        {
            public float fps;
            public int[] quadros;
        }

        [Serializable]
        private class Cenario
        {
            public int[] cenario;
            public Camada[] camadas;
        }

        [Serializable]
        private class Entrada
        {
            public Animacao pe;
            public int[] parado_xy;
            public Animacao entrada;
        }

        private readonly Cenario praia = JsonUtility.FromJson<Cenario>(File.ReadAllText(CaminhoDoCenario));
        private readonly Entrada personagem = JsonUtility.FromJson<Entrada>(File.ReadAllText(CaminhoDaEntrada));

        public int Largura => praia.cenario[0];
        public int Altura => praia.cenario[1];

        /// <summary>De trás para a frente.</summary>
        public Camada[] Camadas => praia.camadas;

        public Animacao DePe => personagem.pe;
        public Vector2Int LugarDePe => new Vector2Int(personagem.parado_xy[0], personagem.parado_xy[1]);
        public Animacao EntradaNaAgua => personagem.entrada;

        /// <summary>Lugar da personagem em cada quadro da entrada na água.</summary>
        public Vector2Int[] Caminho()
        {
            // O JsonUtility não lê lista dentro de lista.
            string lista = Regex.Match(File.ReadAllText(CaminhoDaEntrada),
                "\"caminho_xy\":\\s*\\[(.*?\\])\\s*\\]", RegexOptions.Singleline).Groups[1].Value;
            Vector2Int[] caminho = Regex.Matches(lista, "\\[\\s*(-?\\d+),\\s*(-?\\d+)\\s*\\]")
                .Select(par => new Vector2Int(int.Parse(par.Groups[1].Value), int.Parse(par.Groups[2].Value))).ToArray();
            if (caminho.Length != personagem.entrada.quadros.Length)
            {
                throw new FormatException($"Em {CaminhoDaEntrada}, \"caminho_xy\" precisa de um lugar por quadro da entrada.");
            }
            return caminho;
        }
    }
}
