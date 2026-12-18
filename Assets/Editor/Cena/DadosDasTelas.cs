using System;
using System.IO;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Lê o telas.json (gravado pelo design/telas/pecas.py), só a opção A, que é a aprovada. Medidas em pixels da
    /// arte, do canto de cima à esquerda do painel; o botão de pausa, do canto da área segura.
    /// </summary>
    [Serializable]
    public class DadosDasTelas
    {
        private const string Caminho = "design/telas/pecas/telas.json";

        // Os nomes dos campos são os do JSON. Os retângulos são x, y, largura e altura.
        [Serializable]
        public class Veu
        {
            public string cor;
            public float opacidade;
        }

        [Serializable]
        public class Entrar
        {
            public float segundos;
            public float veu_segundos;
            public int sobe;
        }

        [Serializable]
        public class Sair
        {
            public float segundos;
        }

        [Serializable]
        public class PausaNoHud
        {
            public string peca_normal;
            public string peca_pressionado;
            public int[] xywh_na_area_segura;
            public int[] toque;
        }

        [Serializable]
        public class Peca
        {
            public string peca;
            public int[] xywh;
        }

        [Serializable]
        public class Botao
        {
            public string peca;
            public int[] xywh;
            public string texto;
            public int[] texto_xy;
            public int[] toque;
        }

        [Serializable]
        public class Aviso
        {
            public int[] perola;
            public int[] linha1;
            public int numero_x;
            public int numero_y;
            public int linha2_y;
            public int linha2_depois_do_numero;
            public string linha2_plural;
            public string linha2_singular;
        }

        [Serializable]
        public class Tela
        {
            public Peca titulo;
            public Peca frase;
            public Aviso aviso;
            public Botao[] botoes;
            public int altura;
        }

        [Serializable]
        public class Telas
        {
            public Tela pausa_com_aviso;
            public Tela pausa_sem_perolas;
        }

        public int largura_do_painel;
        public Veu veu;
        public int pressionado_desce;
        public Entrar entrar;
        public Sair sair;
        public PausaNoHud pausa_no_hud;
        public Telas telas;

        // O JsonUtility não lê chave com hífen: os nomes das telas viram nomes de campo.
        public static DadosDasTelas Ler()
        {
            string texto = File.ReadAllText(Caminho)
                .Replace("\"pausa-com-aviso\"", "\"pausa_com_aviso\"")
                .Replace("\"pausa-sem-perolas\"", "\"pausa_sem_perolas\"");
            return JsonUtility.FromJson<DadosDasTelas>(texto);
        }
    }
}
