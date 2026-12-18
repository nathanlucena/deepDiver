using DeepDiver.Cenario;
using DeepDiver.Coletaveis;
using DeepDiver.Interface;
using UnityEngine;

namespace DeepDiver.Telas
{
    /// <summary>
    /// Tela do fim da fase. Mostra as pérolas da fase e o total guardado, que já as inclui, e oferece jogar de novo
    /// (do andar 1, sem a abertura) ou voltar ao menu, os dois pela cortina. Abre quando o mergulhador chega ao baú.
    /// </summary>
    public class TelaDoFim : MonoBehaviour
    {
        [SerializeField] private GerenciadorDaFase gerenciador;
        [SerializeField] private Fase fase;
        [SerializeField] private SaidaDaFase saidaDaFase;
        [SerializeField] private PainelDaTela tela;

        [Tooltip("O botão de cima: Jogar de novo.")]
        [SerializeField] private Botao principal;
        [SerializeField] private Botao menu;

        [Header("Pérolas")]
        [Tooltip("As da fase, com o + na frente quando passam de zero.")]
        [SerializeField] private LinhaDePerolas daFase;
        [SerializeField] private LinhaDePerolas guardadas;

        private void OnEnable()
        {
            gerenciador.AoVencer += Mostrar;
            principal.AoApertar += JogarDeNovo;
            menu.AoApertar += IrParaOMenu;
        }

        private void OnDisable()
        {
            gerenciador.AoVencer -= Mostrar;
            principal.AoApertar -= JogarDeNovo;
            menu.AoApertar -= IrParaOMenu;
        }

        // O fim da fase já guardou as pérolas dela: o total inclui as desta fase.
        private void Mostrar()
        {
            MostrarPerolas(fase.Perolas.Quantidade, CarteiraDePerolas.Total);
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
