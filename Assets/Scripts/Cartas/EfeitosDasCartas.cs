using DeepDiver.Cenario;
using DeepDiver.Combate;
using UnityEngine;

namespace DeepDiver.Cartas
{
    /// <summary>
    /// Aplica cada carta escolhida, pelo nível novo dela: Coração de Coral (vida máxima e cura), Maré Rápida
    /// (recarga da faca), Guelras (gasto de oxigênio) e Ostra da Sorte (chance da pérola dupla), do DIVE-78, e
    /// Concha Ímã e Bolha Escudo, do DIVE-79. Cada nível vale o total, e não soma ao anterior.
    /// </summary>
    public class EfeitosDasCartas : MonoBehaviour
    {
        [SerializeField] private CartasDaPartida cartas;
        [SerializeField] private Vida vidaDoMergulhador;
        [SerializeField] private Arma arma;
        [SerializeField] private Respiracao respiracao;
        [SerializeField] private DropsDaFase drops;
        [SerializeField] private ConchaIma ima;
        [SerializeField] private BolhaEscudo escudo;

        private ConfigCartas Config => cartas.Config;

        private void OnEnable() => cartas.AoEscolher += Aplicar;

        private void OnDisable() => cartas.AoEscolher -= Aplicar;

        private void Aplicar(TipoDeCarta tipo, int nivel)
        {
            switch (tipo)
            {
                case TipoDeCarta.CoracaoDeCoral:
                    // Primeiro cresce a máxima, depois cura: com 3 de 3, o Coral I deixa 4 de 4. No teto, só cura.
                    vidaDoMergulhador.DefinirMaximaAMais(Config.VidaAMais(nivel), Config.TetoDeVida);
                    vidaDoMergulhador.Curar(Config.CuraAoEscolher);
                    break;
                case TipoDeCarta.MareRapida:
                    arma.MultiplicadorDaRecarga = 1f - Config.RecargaAMenos(nivel);
                    break;
                case TipoDeCarta.Guelras:
                    respiracao.MultiplicarGasto(1f / (1f + Config.OxigenioAMais(nivel)));
                    break;
                case TipoDeCarta.OstraDaSorte:
                    // O teto de 75% fica na ConfigDrops, no sorteio da dupla.
                    drops.BonusDaDupla = Config.DuplaAMais(nivel);
                    break;
                case TipoDeCarta.ConchaIma:
                    ima.Ligar(Config.RaioDoIma(nivel), Config.VelocidadeDoIma);
                    break;
                case TipoDeCarta.BolhaEscudo:
                    escudo.Ligar(Config.RecargaDoEscudo(nivel));
                    break;
                default:
                    return;
            }
            Debug.Log($"[Cartas] {tipo} {nivel} aplicada.");
        }
    }
}
