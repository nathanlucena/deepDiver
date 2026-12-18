using UnityEngine;

namespace DeepDiver.Combate
{
    /// <summary>
    /// Tempo de espera entre dois golpes. Não lê o relógio sozinha: quem usa passa o agora, no tempo do
    /// jogo (Time.time), para ela parar junto com a pausa. Começa pronta.
    /// </summary>
    public class Recarga
    {
        private float inicio;
        private float fim;

        /// <summary>Começa a recarga agora. Duração zero ou negativa deixa pronta na hora.</summary>
        public void Comecar(float agora, float duracao)
        {
            inicio = agora;
            fim = agora + Mathf.Max(0f, duracao);
        }

        /// <summary>Verdadeiro quando a recarga já terminou.</summary>
        public bool Pronta(float agora) => agora >= fim;

        /// <summary>Quanto da recarga já passou, de 0 (logo depois do golpe) a 1 (pronta).</summary>
        public float Progresso(float agora)
        {
            if (fim <= inicio)
            {
                return 1f;
            }
            return Mathf.Clamp01((agora - inicio) / (fim - inicio));
        }
    }
}
