using System;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
// O Screen do UnityEngine.Device devolve o dpi do aparelho escolhido no Device Simulator.
using Screen = UnityEngine.Device.Screen;

namespace DeepDiver.Entrada
{
    /// <summary>
    /// Transforma o dedo (ou o mouse) em gestos: toque, ou deslize em uma das 4 direções.
    /// No teclado, as setas imitam os deslizes e o espaço imita o toque, pelos mesmos eventos.
    /// </summary>
    public class InputGestos : MonoBehaviour
    {
        [SerializeField] private ConfigGestos config;

        [Tooltip("Escreve no Console cada gesto lido.")]
        [SerializeField] private bool logDeTeste = true;

        public event Action AoTocar;
        public event Action<Direcao> AoDeslizar;

        private Controles controles;
        private Pointer ponteiro;
        private double toqueDeAntes;
        private Vector2 inicio;
        private Vector2 fim;
        private bool comecou;
        private bool terminou;
        private bool sobreUi;

        private void Awake()
        {
            controles = new Controles();
        }

        private void OnEnable()
        {
            controles.Jogo.PressaoToque.performed += AoPressionar;
            controles.Jogo.PressaoToque.canceled += AoSoltar;
            // Uma ação por seta: a ação Direcao soma as quatro teclas num vetor só, e apertar
            // uma seta com a oposta já pressionada daria zero em vez de um gesto novo.
            controles.Jogo.DeslizeEsquerda.performed += AoApertarEsquerda;
            controles.Jogo.DeslizeDireita.performed += AoApertarDireita;
            controles.Jogo.DeslizeCima.performed += AoApertarCima;
            controles.Jogo.DeslizeBaixo.performed += AoApertarBaixo;
            controles.Jogo.Acao.performed += AoApertarEspaco;
            controles.Jogo.Enable();
            // O instante em que o toque começou identifica cada um, mesmo se o número do dedo se repetir.
            toqueDeAntes = Touchscreen.current?.primaryTouch.startTime.ReadValue() ?? 0d;
        }

        private void OnDisable()
        {
            controles.Jogo.PressaoToque.performed -= AoPressionar;
            controles.Jogo.PressaoToque.canceled -= AoSoltar;
            controles.Jogo.DeslizeEsquerda.performed -= AoApertarEsquerda;
            controles.Jogo.DeslizeDireita.performed -= AoApertarDireita;
            controles.Jogo.DeslizeCima.performed -= AoApertarCima;
            controles.Jogo.DeslizeBaixo.performed -= AoApertarBaixo;
            controles.Jogo.Acao.performed -= AoApertarEspaco;
            controles.Jogo.Disable();
            Esquecer();
        }

        private void OnDestroy()
        {
            controles.Dispose();
        }

        private void AoApertarEsquerda(InputAction.CallbackContext _) => Deslizar(Direcao.Esquerda);
        private void AoApertarDireita(InputAction.CallbackContext _) => Deslizar(Direcao.Direita);
        private void AoApertarCima(InputAction.CallbackContext _) => Deslizar(Direcao.Cima);
        private void AoApertarBaixo(InputAction.CallbackContext _) => Deslizar(Direcao.Baixo);
        private void AoApertarEspaco(InputAction.CallbackContext _) => Tocar();

        private void AoPressionar(InputAction.CallbackContext contexto)
        {
            // Lê a posição do mesmo aparelho que foi pressionado, no instante do evento.
            // A ação PosicaoToque pode ainda estar com o valor do outro aparelho (mouse ou toque).
            ponteiro = contexto.control.device as Pointer;
            if (ponteiro == null)
            {
                return;
            }
            // O dedo que encosta com o jogo parado não vale, mesmo se soltar depois de o jogo andar.
            // Nem o que já estava na tela antes de a fase abrir (no menu, por exemplo).
            if (JogoPausado || ponteiro is Touchscreen tela && tela.primaryTouch.startTime.ReadValue() == toqueDeAntes)
            {
                ponteiro = null;
                return;
            }
            inicio = ponteiro.position.ReadValue();
            comecou = true;
        }

        private void AoSoltar(InputAction.CallbackContext contexto)
        {
            if (ponteiro == null)
            {
                return;
            }
            // O sistema interrompeu o toque (voltar pela borda da tela, por exemplo): não é gesto.
            if (ponteiro is Touchscreen tela
                && tela.primaryTouch.phase.ReadValue() == UnityEngine.InputSystem.TouchPhase.Canceled)
            {
                ponteiro = null;
                comecou = false;
                return;
            }
            fim = ponteiro.position.ReadValue();
            terminou = true;
        }

        private void Update()
        {
            // O dedo que estava na tela quando o jogo parou (na pausa, por exemplo) não vale mais, mesmo se
            // soltar depois de o jogo voltar.
            if (JogoPausado)
            {
                Esquecer();
                return;
            }
            if (comecou)
            {
                comecou = false;
                sobreUi = EstaSobreUi();
            }
            if (!terminou)
            {
                return;
            }
            terminou = false;
            ponteiro = null;
            if (sobreUi)
            {
                return;
            }

            if (LerDeslize(fim - inicio, config.DistanciaMinimaEmPixels(Screen.dpi), out Direcao direcao))
            {
                Deslizar(direcao);
            }
            else
            {
                Tocar();
            }
        }

        private void Esquecer()
        {
            ponteiro = null;
            comecou = false;
            terminou = false;
        }

        /// <summary>
        /// Diz se o deslocamento do dedo é um deslize e em que direção (a do maior eixo).
        /// </summary>
        public static bool LerDeslize(Vector2 deslocamento, float distanciaMinima, out Direcao direcao)
        {
            if (Mathf.Abs(deslocamento.x) > Mathf.Abs(deslocamento.y))
            {
                direcao = deslocamento.x > 0f ? Direcao.Direita : Direcao.Esquerda;
            }
            else
            {
                direcao = deslocamento.y > 0f ? Direcao.Cima : Direcao.Baixo;
            }
            return deslocamento.magnitude >= distanciaMinima;
        }

        private bool EstaSobreUi()
        {
            if (EventSystem.current == null)
            {
                return false;
            }
            int id = ponteiro is Touchscreen tela
                ? tela.primaryTouch.touchId.ReadValue()
                : PointerInputModule.kMouseLeftId;
            return EventSystem.current.IsPointerOverGameObject(id);
        }

        // Com o jogo pausado (fim de fase, por exemplo) os gestos não valem.
        private static bool JogoPausado => Time.timeScale == 0f;

        private void Tocar()
        {
            if (JogoPausado)
            {
                return;
            }
            if (logDeTeste)
            {
                Debug.Log("[Gestos] Toque");
            }
            AoTocar?.Invoke();
        }

        private void Deslizar(Direcao direcao)
        {
            if (JogoPausado)
            {
                return;
            }
            if (logDeTeste)
            {
                Debug.Log($"[Gestos] Deslize: {direcao}");
            }
            AoDeslizar?.Invoke(direcao);
        }
    }
}
