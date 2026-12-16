using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Peixes
{
    /// <summary>
    /// Patrulha como o passivo e, com o mergulhador no mesmo andar, nada na direção dele.
    /// O dano fica no componente DanoAoEncostar.
    /// </summary>
    public class PeixeAgressivo : Peixe
    {
        // Distância em que ele já está em cima do mergulhador. Sem ela, viraria a cada passo.
        private const float FolgaDeAlinhamento = 0.1f;

        public override float VelocidadeMaxima => Mathf.Max(Config.Velocidade, Config.VelocidadePerseguicao);

        protected override float Nadar()
        {
            bool persegue = Mergulhador.AndarAtual == Andar && Mergulhador.Estado != EstadoMergulhador.Morto;
            if (!persegue)
            {
                return base.Nadar();
            }

            float distancia = Mergulhador.transform.position.x - Corpo.position.x;
            if (Mathf.Abs(distancia) <= FolgaDeAlinhamento)
            {
                return 0f;
            }

            int lado = distancia > 0f ? 1 : -1;
            if (lado != Sentido)
            {
                Virar(lado);
            }
            return TemParede(lado) ? 0f : lado * Config.VelocidadePerseguicao;
        }
    }
}
