using System.Collections;
using DeepDiver.Cenario;
using DeepDiver.Coletaveis;
using DeepDiver.Interface;
using UnityEngine;

namespace DeepDiver.Telas
{
    /// <summary>
    /// Tela do fim da fase, de vitória ou de derrota. Mostra as pérolas que a partida guardou nos baús e o total
    /// guardado, que já as inclui (as em risco, na derrota, se perderam), e oferece jogar de novo (do andar 1,
    /// sem a abertura) ou voltar ao menu, os dois pela cortina.
    /// </summary>
    public class TelaDoFim : MonoBehaviour
    {
        private enum Fim
        {
            Vitoria,
            Derrota
        }

        [Tooltip("Vitória abre quando o mergulhador chega ao baú; derrota, quando ele morre.")]
        [SerializeField] private Fim fim;

        [Tooltip("Segundos entre o fim e a tela, no relógio de verdade: na vitória o jogo já está parado. " +
                 "Na derrota, a Topete termina de morrer antes.")]
        [SerializeField, Min(0f)] private float espera;

        [SerializeField] private GerenciadorDaFase gerenciador;
        [SerializeField] private Fase fase;
        [SerializeField] private SaidaDaFase saidaDaFase;
        [SerializeField] private PainelDaTela tela;

        [Tooltip("O botão de cima: Jogar de novo ou Recomeçar.")]
        [SerializeField] private Botao principal;
        [SerializeField] private Botao menu;

        [Header("Pérolas")]
        [Tooltip("As guardadas nos baús da partida, com o + na frente quando passam de zero.")]
        [SerializeField] private LinhaDePerolas daFase;
        [SerializeField] private LinhaDePerolas guardadas;

        private void OnEnable()
        {
            if (fim == Fim.Vitoria)
            {
                gerenciador.AoVencer += Terminar;
            }
            else
            {
                gerenciador.AoPerder += Terminar;
            }
            principal.AoApertar += JogarDeNovo;
            menu.AoApertar += IrParaOMenu;
        }

        private void OnDisable()
        {
            gerenciador.AoVencer -= Terminar;
            gerenciador.AoPerder -= Terminar;
            principal.AoApertar -= JogarDeNovo;
            menu.AoApertar -= IrParaOMenu;
        }

        private void Terminar() => StartCoroutine(Mostrar());

        // Os baús já guardaram as pérolas da partida: o total inclui as que eles guardaram.
        private IEnumerator Mostrar()
        {
            if (espera > 0f)
            {
                // Na vitória o timeScale é 0: o WaitForSeconds nunca terminaria.
                yield return new WaitForSecondsRealtime(espera);
            }
            MostrarPerolas(fase.Perolas.GuardadasNaPartida, CarteiraDePerolas.Total);
            tela.Abrir();
        }

        private void MostrarPerolas(int perolasDaFase, int total)
        {
            daFase.Mostrar(perolasDaFase);
            guardadas.Mostrar(total);
        }

        private void JogarDeNovo()
        {
            if (tela.Aberta)
            {
                tela.Escolher();
                saidaDaFase.Recomecar();
            }
        }

        private void IrParaOMenu()
        {
            if (tela.Aberta)
            {
                tela.Escolher();
                saidaDaFase.IrParaOMenu();
            }
        }
    }
}
