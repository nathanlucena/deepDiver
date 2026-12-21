using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// A conta da barra de oxigênio: o que ela gasta, o que recupera e quando a falta de ar tira vida. Não lê
    /// o relógio sozinha: quem usa passa os segundos do jogo, para ela parar junto com ele. Começa cheia.
    /// </summary>
    public class Oxigenio
    {
        // A soma de muitos passos de física não dá o intervalo exato: sem a folga, o dano atrasaria um passo.
        private const float Folga = 0.001f;

        private readonly float intervaloDoDano;
        private float semAr;

        public Oxigenio(float maxima, float intervaloDoDano)
        {
            Maxima = maxima;
            Atual = maxima;
            this.intervaloDoDano = intervaloDoDano;
        }

        public float Maxima { get; private set; }
        public float Atual { get; private set; }

        /// <summary>Quanto há na barra, de 0 a 1.</summary>
        public float Fracao => Maxima > 0f ? Atual / Maxima : 0f;

        public bool Vazia => Atual <= 0f;

        /// <summary>Gasto por segundo num ciclo (a partir de 0). O aumento é simples, sobre a base, até o teto.</summary>
        public static float Gasto(float porSegundo, float aumentoPorCiclo, int ciclo, float teto)
        {
            return Mathf.Min(porSegundo * (1f + aumentoPorCiclo * ciclo), teto);
        }

        /// <summary>
        /// Gasta os segundos dados. Devolve quantas vezes a falta de ar tirou vida neles: uma a cada intervalo
        /// completo com a barra vazia, contado desde que ela esvaziou.
        /// </summary>
        public int Gastar(float segundos, float porSegundo)
        {
            float vaziaPor = segundos;
            if (!Vazia)
            {
                float gasto = segundos * porSegundo;
                if (gasto < Atual)
                {
                    Atual -= gasto;
                    return 0;
                }
                vaziaPor = segundos - Atual / porSegundo;
                Atual = 0f;
            }
            semAr += vaziaPor;
            int danos = 0;
            while (semAr + Folga >= intervaloDoDano)
            {
                semAr -= intervaloDoDano;
                danos++;
            }
            return danos;
        }

        /// <summary>Devolve uma parte da barra máxima, sem passar dela. Com ar, a contagem do dano recomeça.</summary>
        public void Repor(float fracao)
        {
            if (fracao <= 0f)
            {
                return;
            }
            Atual = Mathf.Min(Maxima, Atual + Maxima * fracao);
            semAr = 0f;
        }

        /// <summary>Troca o tamanho da barra. Ela continua na mesma fração: cheia, segue cheia.</summary>
        public void MudarMaxima(float nova)
        {
            float fracao = Fracao;
            Maxima = nova;
            Atual = nova * fracao;
        }
    }
}
