using System;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Lê o panoramas.json, gravado pelo montar.py junto com as peças: quadros, ritmo e lugar de cada uma.
    /// </summary>
    public class DadosDoFundo
    {
        private const string Caminho = "pixel-art/panoramas/pecas/panoramas.json";

        private readonly string json = File.ReadAllText(Caminho);

        /// <summary>A largura do quadro, em pixels da imagem, ou 0 se a peça não está na lista (é um desenho só).</summary>
        public int LarguraDoQuadro(string peca)
        {
            Match achado = Regex.Match(json, $"\"{peca}\":\\s*{{.*?\"quadro\":\\s*\\[\\s*(\\d+)", RegexOptions.Singleline);
            return achado.Success ? int.Parse(achado.Groups[1].Value) : 0;
        }

        /// <summary>Quadros por segundo e a ordem dos quadros de uma peça animada.</summary>
        public (float ritmo, int[] quadros) Animacao(string peca)
        {
            Match achado = Exigir($"\"{peca}\":\\s*{{.*?\"fps\":\\s*(\\d+),\\s*\"quadros\":\\s*\\[(.*?)\\]", peca);
            return (int.Parse(achado.Groups[1].Value), Numeros(achado.Groups[2].Value));
        }

        /// <summary>Uma das listas da montagem: em cada item, o nome da peça e os números dela.</summary>
        public (string peca, int[] valores)[] Lista(string nome)
        {
            string lista = Exigir($"\"{nome}\":\\s*\\[(.*?\\])\\s*\\]", nome).Groups[1].Value;
            return Regex.Matches(lista, "\"([a-z-]+)\",([^\\]]*)")
                .Select(item => (item.Groups[1].Value, Numeros(item.Groups[2].Value))).ToArray();
        }

        private Match Exigir(string busca, string nome)
        {
            Match achado = Regex.Match(json, busca, RegexOptions.Singleline);
            return achado.Success ? achado : throw new FormatException($"Faltou \"{nome}\" em {Caminho}.");
        }

        private static int[] Numeros(string texto)
        {
            return Regex.Matches(texto, "-?\\d+").Select(numero => int.Parse(numero.Value)).ToArray();
        }
    }
}
