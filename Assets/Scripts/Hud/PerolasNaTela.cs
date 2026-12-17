using DeepDiver.Cenario;
using UnityEngine;

namespace DeepDiver.Hud
{
    /// <summary>
    /// Mostra na barra do topo as pérolas pegas nesta fase. A placa fica presa à direita e cresce para a
    /// esquerda com o número.
    /// </summary>
    public class PerolasNaTela : MonoBehaviour
    {
        // Em pixels da arte, do design/hud/base.py, a partir do canto da placa.
        private const int XDoNumero = 19;
        private const int YDoNumero = 4;
        private const int LarguraSemNumero = 22;

        [SerializeField] private Fase fase;
        [SerializeField] private NumeroNaTela numero;

        private void OnEnable() => fase.Perolas.AoColetar += Atualizar;

        private void OnDisable() => fase.Perolas.AoColetar -= Atualizar;

        private void Start() => Atualizar();

        private void Atualizar()
        {
            int largura = LarguraSemNumero + numero.Escrever(fase.Perolas.Quantidade);
            numero.Posicionar(XDoNumero, YDoNumero);
            ((RectTransform)transform).SetSizeWithCurrentAnchors(
                RectTransform.Axis.Horizontal, largura * PixelDaArte.Unidades);
        }
    }
}
