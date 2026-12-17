using DeepDiver.Peixes;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>Onde um peixe vai nascer, e de que tipo ele é.</summary>
    public readonly struct LugarDeNascimento
    {
        public readonly Peixe Tipo;
        public readonly int Andar;

        /// <summary>Altura do centro acima do chão do andar.</summary>
        public readonly float Altura;

        /// <summary>Centro do peixe, no mundo.</summary>
        public readonly Vector2 Posicao;

        public LugarDeNascimento(Peixe tipo, int andar, float altura, Vector2 posicao)
        {
            Tipo = tipo;
            Andar = andar;
            Altura = altura;
            Posicao = posicao;
        }
    }
}
