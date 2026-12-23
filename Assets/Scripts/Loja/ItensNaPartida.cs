using DeepDiver.Cenario;
using DeepDiver.Combate;
using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Loja
{
    /// <summary>
    /// Veste o mergulhador com o que ele comprou, uma vez, no começo da partida (DIVE-85): roupa (vida),
    /// respirador (oxigênio), máscara (turvo), lanterna (escuridão), pés de pato (nado) e a arma em uso. São os
    /// valores de partida: as cartas do baú somam ou multiplicam por cima deles. Compra feita depois só vale na
    /// partida seguinte.
    /// </summary>
    // O Start vem antes do dos outros: o HUD, o véu e os peixes já começam com os valores certos.
    [DefaultExecutionOrder(-50)]
    public class ItensNaPartida : MonoBehaviour
    {
        [SerializeField] private ConfigLoja loja;
        [SerializeField] private Mergulhador mergulhador;
        [SerializeField] private Vida vidaDoMergulhador;
        [SerializeField] private Arma arma;
        [SerializeField] private Respiracao respiracao;
        [SerializeField] private VeuDaVisao visao;

        private void Start()
        {
            vidaDoMergulhador.DefinirBase(Mathf.RoundToInt(Valor(ItemDaLoja.Roupa)));
            respiracao.DefinirMaxima(Valor(ItemDaLoja.Respirador));
            visao.RedutorDoTurvo = Valor(ItemDaLoja.Mascara);
            visao.RedutorDaEscuridao = Valor(ItemDaLoja.Lanterna);
            mergulhador.VelocidadeNado = Valor(ItemDaLoja.PesDePato);
            ConfigLoja.ArmaDaLoja emUso = ComprasDaLoja.ArmaEmUso(loja);
            arma.Trocar(emUso.Config);
            Debug.Log($"[Loja] Na partida: vida {vidaDoMergulhador.Maxima}, oxigênio {respiracao.Maxima:0}, turvo " +
                      $"-{visao.RedutorDoTurvo:P0}, escuridão -{visao.RedutorDaEscuridao:P0}, nado " +
                      $"{mergulhador.VelocidadeNado:0.00}, {emUso.Nome}.");
        }

        private float Valor(ItemDaLoja tipo) => ComprasDaLoja.Valor(loja, tipo);
    }
}
