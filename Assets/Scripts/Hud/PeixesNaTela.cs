using DeepDiver.Cenario;
using UnityEngine;

namespace DeepDiver.Hud
{
    /// <summary>
    /// Mostra na barra do topo quantos peixes faltam para a cota da profundidade atual. Quando a cota é cumprida,
    /// o número volta à cota da profundidade seguinte. A placa tem largura fixa.
    /// </summary>
    public class PeixesNaTela : MonoBehaviour
    {
        // Em pixels da arte, do design/guia-de-design.md, a partir do canto da placa.
        private const int XDoNumero = 18;
        private const int YDoNumero = 4;

        [SerializeField] private ProfundidadeDaPartida profundidade;
        [SerializeField] private NumeroNaTela numero;

        private int mostrados = -1;

        private void OnEnable() => profundidade.AoMudar += Atualizar;

        private void OnDisable() => profundidade.AoMudar -= Atualizar;

        private void Start() => Atualizar();

        private void Atualizar()
        {
            if (profundidade.Faltam == mostrados)
            {
                return;
            }
            mostrados = profundidade.Faltam;
            numero.Escrever(mostrados);
            numero.Posicionar(XDoNumero, YDoNumero);
        }
    }
}
