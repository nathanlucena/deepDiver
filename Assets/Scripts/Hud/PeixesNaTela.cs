using DeepDiver.Cenario;
using UnityEngine;

namespace DeepDiver.Hud
{
    /// <summary>Mostra na barra do topo quantos peixes faltam derrotar. A placa tem largura fixa.</summary>
    // Depois do PosicionadorDePeixes: no Start, ele já contou os peixes da fase.
    [DefaultExecutionOrder(10)]
    public class PeixesNaTela : MonoBehaviour
    {
        // Em pixels da arte, do design/hud/base.py, a partir do canto da placa.
        private const int XDoNumero = 20;
        private const int YDoNumero = 4;

        [SerializeField] private PosicionadorDePeixes peixes;
        [SerializeField] private NumeroNaTela numero;

        private int mostrados = -1;

        private void OnEnable() => peixes.AoMudarContagem += Atualizar;

        private void OnDisable() => peixes.AoMudarContagem -= Atualizar;

        private void Start() => Atualizar();

        // A contagem também avisa quando um peixe passa de "por nascer" para a água: aí nada muda aqui.
        private void Atualizar()
        {
            if (peixes.Restantes == mostrados)
            {
                return;
            }
            mostrados = peixes.Restantes;
            numero.Escrever(mostrados);
            numero.Posicionar(XDoNumero, YDoNumero);
        }
    }
}
