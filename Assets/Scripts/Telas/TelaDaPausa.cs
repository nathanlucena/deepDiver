using DeepDiver.Audio;
using DeepDiver.Cenario;
using DeepDiver.Hud;
using DeepDiver.Interface;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace DeepDiver.Telas
{
    /// <summary>
    /// A pausa da fase. Abre pelo botão do HUD ou sozinha, quando o jogo vai para o segundo plano, e só com a
    /// fase andando (Jogando, Descendo ou RumoAoBau). Continuar devolve o jogo; Recomeçar e Menu saem pela cortina
    /// e perdem as pérolas em risco (as pegas desde o último baú), que é o que o aviso mostra. O voltar do Android,
    /// com a pausa aberta, é o Continuar.
    /// </summary>
    public class TelaDaPausa : MonoBehaviour
    {
        [SerializeField] private GerenciadorDaFase gerenciador;
        [SerializeField] private Fase fase;
        [SerializeField] private SaidaDaFase saidaDaFase;
        [SerializeField] private SaidaDeSom som;
        [SerializeField] private PainelDaTela tela;

        [Tooltip("O botão de pausa do HUD.")]
        [SerializeField] private Botao pausa;
        [SerializeField] private Botao continuar;
        [SerializeField] private Botao recomecar;
        [SerializeField] private Botao menu;

        [Header("Aviso das pérolas, em pixels da arte")]
        [Tooltip("Aparece só com pérolas em risco: as pegas desde o último baú.")]
        [SerializeField] private GameObject aviso;
        [SerializeField] private NumeroNaTela numero;
        [SerializeField] private Color corDoNumero = Color.white;
        [SerializeField] private Vector2Int lugarDoNumero = new Vector2Int(28, 79);

        [Tooltip("O fim da frase, depois do número.")]
        [SerializeField] private Image resto;
        [SerializeField] private Sprite restoNoPlural;
        [SerializeField] private Sprite restoNoSingular;
        [SerializeField] private int yDoResto = 78;

        [Tooltip("Pixels entre o último quadro do número e o fim da frase.")]
        [SerializeField, Min(0)] private int espacoAteOResto = 2;

        [Header("O aviso empurra Recomeçar e Menu para baixo, e o painel cresce")]
        [SerializeField] private RectTransform painel;
        [SerializeField] private RectTransform saidas;
        [SerializeField] private Vector2Int alturaSemEComAviso = new Vector2Int(138, 164);
        [SerializeField] private Vector2Int saidasSemEComAviso = new Vector2Int(68, 94);

        private void OnEnable()
        {
            pausa.AoApertar += Pausar;
            continuar.AoApertar += Continuar;
            recomecar.AoApertar += Recomecar;
            menu.AoApertar += IrParaOMenu;
            tela.AoFechar += Soltar;
        }

        private void OnDisable()
        {
            pausa.AoApertar -= Pausar;
            continuar.AoApertar -= Continuar;
            recomecar.AoApertar -= Recomecar;
            menu.AoApertar -= IrParaOMenu;
            tela.AoFechar -= Soltar;
        }

        private void Update()
        {
            AcertarBotao();
            // No Android, o voltar chega como o Esc do teclado.
            if (tela.Aberta && Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame)
            {
                Continuar();
            }
        }

        // O Android avisa as duas coisas: o jogo indo para o segundo plano e a perda do foco (a cortina de
        // notificações, por exemplo). Nas duas o jogador parou de olhar a fase.
        private void OnApplicationPause(bool pausado)
        {
            if (pausado)
            {
                Pausar();
            }
        }

        private void OnApplicationFocus(bool focado)
        {
            if (!focado)
            {
                Pausar();
            }
        }

        // Fora do Jogando, do Descendo e do RumoAoBau o botão fica na tela, mas não aperta.
        private void AcertarBotao()
        {
            bool podePausar = gerenciador.PodePausar;
            if (pausa.enabled != podePausar)
            {
                pausa.enabled = podePausar;
            }
        }

        private void Pausar()
        {
            // Saindo do Continuar, a fase ainda está pausada e o PodePausar recusa: sem isto, o jogo voltaria
            // a andar com o app fora de foco. A tela volta e o jogo continua parado.
            if (tela.Saindo)
            {
                tela.CancelarSaida();
                return;
            }
            if (!gerenciador.Pausar())
            {
                return;
            }
            pausa.Preso = true;
            som.Abafar(true);
            MostrarAviso(fase.Perolas.EmRisco);
            tela.Abrir();
        }

        private void Continuar()
        {
            if (tela.Aberta)
            {
                tela.Fechar();
            }
        }

        // O jogo só volta com a tela já fora do caminho.
        private void Soltar()
        {
            pausa.Preso = false;
            som.Abafar(false);
            gerenciador.Continuar();
            AcertarBotao();
        }

        private void Recomecar()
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

        private void MostrarAviso(int perolas)
        {
            bool comAviso = perolas > 0;
            aviso.SetActive(comAviso);
            painel.SetSizeWithCurrentAnchors(RectTransform.Axis.Vertical,
                (comAviso ? alturaSemEComAviso.y : alturaSemEComAviso.x) * PixelDaArte.Unidades);
            saidas.anchoredPosition = Vector2.down *
                ((comAviso ? saidasSemEComAviso.y : saidasSemEComAviso.x) * PixelDaArte.Unidades);
            if (!comAviso)
            {
                return;
            }
            int largura = numero.Escrever(perolas);
            numero.Pintar(corDoNumero);
            numero.Posicionar(lugarDoNumero.x, lugarDoNumero.y);
            resto.sprite = perolas == 1 ? restoNoSingular : restoNoPlural;
            PixelDaArte.Posicionar(resto, lugarDoNumero.x + largura + espacoAteOResto, yDoResto);
        }
    }
}
