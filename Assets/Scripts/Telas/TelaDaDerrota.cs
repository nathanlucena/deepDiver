using System.Collections;
using DeepDiver.Cenario;
using DeepDiver.Hud;
using DeepDiver.Interface;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Telas
{
    /// <summary>
    /// Tela da derrota (DIVE-88): o andar alcançado, o recorde, com o selo quando ele é novo, e as pérolas da partida,
    /// as guardadas nos baús e as perdidas, pegas depois do último baú. Recomeçar, Loja e Menu saem pela cortina.
    /// Medidas em pixels da arte, do canto de cima à esquerda do painel.
    /// </summary>
    public class TelaDaDerrota : MonoBehaviour
    {
        [SerializeField] private GerenciadorDaFase gerenciador;
        [SerializeField] private Fase fase;
        [SerializeField] private ProfundidadeDaPartida profundidade;
        [SerializeField] private SaidaDaFase saidaDaFase;
        [SerializeField] private PainelDaTela tela;

        [Tooltip("Segundos entre a morte e a tela, no relógio de verdade: a Topete termina de morrer antes.")]
        [SerializeField, Min(0f)] private float espera = 1.2f;

        [SerializeField] private Botao recomecar;
        [SerializeField] private Botao loja;
        [SerializeField] private Botao menu;

        [Header("Andar e recorde")]
        [SerializeField] private RotuloComNumero andar;
        [SerializeField] private RotuloComNumero recorde;

        [Tooltip("Aparece só quando a partida passou do recorde anterior.")]
        [SerializeField] private GameObject selo;

        [Header("Pérolas")]
        [SerializeField] private LinhaDePerolas guardadas;
        [SerializeField] private LinhaDePerolas perdidas;

        /// <summary>Um rótulo e um número, centrados juntos no painel.</summary>
        [System.Serializable]
        private class RotuloComNumero
        {
            [SerializeField] private Image rotulo;
            [SerializeField] private NumeroNaTela numero;
            [SerializeField] private Color cor = Color.white;
            [SerializeField] private int larguraDoPainel = 148;
            [SerializeField] private int yDoRotulo;
            [SerializeField] private int yDoNumero;
            [SerializeField, Min(0)] private int entre;

            public void Mostrar(int valor)
            {
                int inicioDoNumero = (int)rotulo.sprite.rect.width + entre;
                int x = (larguraDoPainel - inicioDoNumero - numero.Escrever(valor)) / 2;
                numero.Pintar(cor);
                PixelDaArte.Posicionar(rotulo, x, yDoRotulo);
                numero.Posicionar(x + inicioDoNumero, yDoNumero);
            }
        }

        private void OnEnable()
        {
            gerenciador.AoPerder += Terminar;
            recomecar.AoApertar += Recomecar;
            loja.AoApertar += IrParaALoja;
            menu.AoApertar += IrParaOMenu;
        }

        private void OnDisable()
        {
            gerenciador.AoPerder -= Terminar;
            recomecar.AoApertar -= Recomecar;
            loja.AoApertar -= IrParaALoja;
            menu.AoApertar -= IrParaOMenu;
        }

        // O recorde fica guardado já na morte, e não depois da espera.
        private void Terminar() =>
            StartCoroutine(Mostrar(profundidade.Profundidade, RecordeDeProfundidade.Registrar(profundidade.Profundidade)));

        private IEnumerator Mostrar(int alcancado, bool recordeNovo)
        {
            yield return new WaitForSecondsRealtime(espera);
            andar.Mostrar(alcancado);
            recorde.Mostrar(RecordeDeProfundidade.Atual);
            selo.SetActive(recordeNovo);
            guardadas.Mostrar(fase.Perolas.GuardadasNaPartida);
            perdidas.Mostrar(fase.Perolas.EmRisco);
            tela.Abrir();
        }

        private void Recomecar()
        {
            if (tela.Aberta)
            {
                tela.Escolher();
                saidaDaFase.Recomecar();
            }
        }

        private void IrParaALoja()
        {
            if (tela.Aberta)
            {
                tela.Escolher();
                saidaDaFase.IrParaALoja();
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
