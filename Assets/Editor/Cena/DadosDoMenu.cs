using System;
using System.IO;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Lê o menu.json (gravado pelo design/menu/menu.py), só a opção A, que é a aprovada. Medidas em pixels
    /// da arte, do canto de cima à esquerda do bloco do menu.
    /// </summary>
    [Serializable]
    public class DadosDoMenu
    {
        private const string Caminho = "design/menu/pecas/menu.json";

        // Os nomes dos campos são os do JSON. Os retângulos são x, y, largura e altura.
        [Serializable]
        public class Titulo
        {
            public string peca;
            public int[] xywh;
        }

        [Serializable]
        public class Jogar
        {
            public int[] botao;
            public int[] texto;
            public int[] toque;
        }

        [Serializable]
        public class Volume
        {
            public int[] trilho;
            public int[] icone;
            public int[] rotulo;
            public int[] numero_direita;
            public int[] toque;
        }

        [Serializable]
        public class Volumes
        {
            public Volume efeitos;
            public Volume ambiente;
        }

        [Serializable]
        public class Opcao
        {
            public Titulo titulo;
            public Jogar jogar;
            public int[] painel;
            public int[] divisa;
            public Volumes volumes;
            public int altura;
        }

        [Serializable]
        public class Opcoes
        {
            public Opcao A;
        }

        [Serializable]
        public class Numeros
        {
            public string cor;
            public string cor_arrastando;
        }

        [Serializable]
        public class Sumir
        {
            public float segundos;
            public int sobe;
        }

        public int largura;
        public int base_do_bloco_abaixo_do_centro_da_tela;
        public int jogar_pressionado_desce;
        public Numeros numeros;
        public Sumir sumir;
        public Opcoes opcoes;

        public static DadosDoMenu Ler() => JsonUtility.FromJson<DadosDoMenu>(File.ReadAllText(Caminho));

        public static Rect Area(int[] xywh) => new Rect(xywh[0], xywh[1], xywh[2], xywh[3]);
    }
}
