using DeepDiver.Audio;
using DeepDiver.Hud;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace DeepDiver.Interface
{
    /// <summary>
    /// Controle deslizante de um volume, de 5 em 5%. Segue só o primeiro dedo que encostar nele e guarda a
    /// escolha quando esse dedo solta. Fica no trilho. Medidas em pixels da arte, do design/menu/pecas/menu.json.
    /// </summary>
    [RequireComponent(typeof(Image))]
    public class ControleDeVolume : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler,
        IInitializePotentialDragHandler
    {
        private enum Som
        {
            Efeitos,
            Ambiente
        }

        private const int Passo = 5;

        // Em 0 e em 100%, o centro do punho fica a esta distância da ponta do trilho.
        private const int SobraDoCurso = 4;

        [SerializeField] private SaidaDeSom saida;
        [SerializeField] private Som som;

        [Tooltip("Toca ao soltar, para o jogador ouvir o volume novo. Pode ficar vazio.")]
        [SerializeField] private AudioClip amostra;

        [Header("Peças")]
        [SerializeField] private Image cheia;
        [SerializeField] private Image punho;
        [SerializeField] private Image icone;
        [SerializeField] private Image porcento;
        [SerializeField] private NumeroNaTela numero;

        [Header("Aparência")]
        [SerializeField] private Sprite punhoNormal;
        [SerializeField] private Sprite punhoArrastado;
        [SerializeField] private Sprite iconeNormal;
        [SerializeField] private Sprite iconeMudo;
        [SerializeField] private Color corNormal = Color.white;
        [SerializeField] private Color corArrastando = Color.white;

        [Tooltip("Onde o número termina e a altura dele, a partir do canto de cima do trilho.")]
        [SerializeField] private Vector2Int fimDoNumero;

        private int? dedo;

        private VolumeEscolhido Volume => som == Som.Efeitos ? saida.VolumeDosEfeitos : saida.VolumeDoAmbiente;

        // No Start a SaidaDeSom já leu os volumes, e ainda não houve quadro desenhado.
        private void Start() => Mostrar();

        private void OnDisable()
        {
            if (dedo.HasValue)
            {
                Soltar();
            }
        }

        // Sem a tolerância do arraste, o punho segue o dedo desde o primeiro movimento.
        public void OnInitializePotentialDrag(PointerEventData toque) => toque.useDragThreshold = false;

        public void OnPointerDown(PointerEventData toque)
        {
            if (dedo == null && toque.button == PointerEventData.InputButton.Left)
            {
                dedo = toque.pointerId;
                Puxar(toque);
            }
        }

        public void OnDrag(PointerEventData toque)
        {
            if (dedo == toque.pointerId)
            {
                Puxar(toque);
            }
        }

        public void OnPointerUp(PointerEventData toque)
        {
            if (dedo != toque.pointerId || toque.button != PointerEventData.InputButton.Left)
            {
                return;
            }
            bool interrompido = ToqueInterrompido.Conferir(toque);
            if (!interrompido)
            {
                // O dedo pode andar e soltar no mesmo quadro, sem um OnDrag antes.
                Puxar(toque);
            }
            Soltar();
            if (amostra != null && !interrompido)
            {
                saida.Tocar(amostra);
            }
        }

        private void Soltar()
        {
            dedo = null;
            Volume.Guardar();
            Mostrar();
        }

        private void Puxar(PointerEventData toque)
        {
            var trilho = (RectTransform)transform;
            RectTransformUtility.ScreenPointToLocalPointInRectangle(trilho, toque.position, toque.pressEventCamera,
                out Vector2 ponto);
            float x = (ponto.x - trilho.rect.xMin) / PixelDaArte.Unidades - SobraDoCurso;
            int passos = Mathf.FloorToInt(x / Curso * 100f / Passo + 0.5f);
            Volume.Mudar(passos * Passo);
            Mostrar();
        }

        private int Curso => Largura - 2 * SobraDoCurso;
        private int Largura => Mathf.RoundToInt(((RectTransform)transform).rect.width / PixelDaArte.Unidades);
        private int Altura => Mathf.RoundToInt(((RectTransform)transform).rect.height / PixelDaArte.Unidades);

        private void Mostrar() => Mostrar(Volume.Porcentagem);

        /// <summary>O montador do menu também chama, para a cena mostrar o volume fora do jogo.</summary>
        public void Mostrar(int porcentagem)
        {
            bool arrastando = dedo.HasValue;
            int meio = SobraDoCurso + Mathf.FloorToInt(Curso * porcentagem / 100f + 0.5f);

            cheia.enabled = porcentagem > 0;
            cheia.rectTransform.sizeDelta = new Vector2(meio - 1, Altura - 2) * PixelDaArte.Unidades;

            punho.sprite = arrastando ? punhoArrastado : punhoNormal;
            Vector2 tamanho = punho.sprite.rect.size;
            PixelDaArte.Posicionar(punho, meio - (int)tamanho.x / 2, (Altura - (int)tamanho.y) / 2);

            icone.sprite = porcentagem > 0 ? iconeNormal : iconeMudo;

            Color cor = arrastando ? corArrastando : corNormal;
            porcento.color = cor;
            numero.Pintar(cor);
            int inicioDoPorcento = fimDoNumero.x - (int)porcento.sprite.rect.width;
            PixelDaArte.Posicionar(porcento, inicioDoPorcento, fimDoNumero.y);
            numero.Posicionar(inicioDoPorcento - numero.Escrever(porcentagem), fimDoNumero.y);
        }
    }
}
