using DeepDiver.Cenario;
using DeepDiver.Coletaveis;
using DeepDiver.Interface;
using UnityEngine;

namespace DeepDiver.Telas
{
    /// <summary>
    /// Tela da vitória, que a descida infinita não abre. Mostra as pérolas que a partida guardou nos baús e o total
    /// guardado, que já as inclui, e oferece jogar de novo (do andar 1, sem a abertura) ou voltar ao menu, os dois
    /// pela cortina. A derrota é a TelaDaDerrota.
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
        [Tooltip("As guardadas nos baús da partida, com o + na frente quando passam de zero.")]
        [SerializeField] private LinhaDePerolas daFase;
        [SerializeField] private LinhaDePerolas guardadas;

        private void OnEnable()
        {
            gerenciador.AoVencer += Terminar;
            principal.AoApertar += JogarDeNovo;
            menu.AoApertar += IrParaOMenu;
        }

        private void OnDisable()
        {
            gerenciador.AoVencer -= Terminar;
            principal.AoApertar -= JogarDeNovo;
            menu.AoApertar -= IrParaOMenu;
        }

        // Os baús já guardaram as pérolas da partida: o total inclui as que eles guardaram.
        private void Terminar()
        {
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
