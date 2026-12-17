using UnityEngine;

namespace DeepDiver.Tela
{
    /// <summary>
    /// Câmera ortográfica fixa que mostra a área inteira da fase em qualquer proporção
    /// de tela em retrato. Em telas mais altas que a fase (19,5:9, 20:9) quem manda é a
    /// largura, para as paredes nunca ficarem cortadas; sobra espaço em cima e embaixo.
    /// </summary>
    [ExecuteAlways]
    [RequireComponent(typeof(Camera))]
    public class CameraVerticalFixa : MonoBehaviour
    {
        [SerializeField] private ConfiguracaoFase configuracao;

        private Camera cameraAlvo;
        private int larguraAnterior;
        private int alturaAnterior;

        private void Awake()
        {
            cameraAlvo = GetComponent<Camera>();
        }

        private void OnEnable()
        {
            if (cameraAlvo == null)
            {
                cameraAlvo = GetComponent<Camera>();
            }
            Ajustar();
        }

        private void Update()
        {
            // Só recalcula quando a resolução muda (girar a janela, trocar aparelho no simulador).
            if (cameraAlvo == null)
            {
                return;
            }
            if (cameraAlvo.pixelWidth != larguraAnterior || cameraAlvo.pixelHeight != alturaAnterior)
            {
                Ajustar();
            }
        }

        private void OnValidate()
        {
            if (cameraAlvo != null)
            {
                Ajustar();
            }
        }

        public void Ajustar()
        {
            if (configuracao == null || cameraAlvo == null)
            {
                return;
            }

            larguraAnterior = cameraAlvo.pixelWidth;
            alturaAnterior = cameraAlvo.pixelHeight;

            cameraAlvo.orthographic = true;
            cameraAlvo.orthographicSize = CalcularTamanhoOrtografico(
                configuracao.LarguraEmUnidades, configuracao.AlturaEmUnidades, cameraAlvo.aspect);

            Vector2 centro = configuracao.Centro;
            float sobra = cameraAlvo.orthographicSize - configuracao.AlturaEmUnidades * 0.5f;
            centro.y += Mathf.Max(0f, sobra - configuracao.SobraEmbaixo);
            transform.position = new Vector3(centro.x, centro.y, transform.position.z);
        }

        /// <summary>
        /// Metade da altura visível necessária para caber a área largura x altura
        /// numa tela com o aspecto dado (largura / altura).
        /// </summary>
        public static float CalcularTamanhoOrtografico(float largura, float altura, float aspecto)
        {
            if (aspecto <= 0f)
            {
                return altura * 0.5f;
            }
            return Mathf.Max(altura * 0.5f, largura * 0.5f / aspecto);
        }

        private void OnDrawGizmos()
        {
            if (configuracao == null)
            {
                return;
            }
            Gizmos.color = Color.cyan;
            Vector2 centro = configuracao.Centro;
            Gizmos.DrawWireCube(
                new Vector3(centro.x, centro.y, 0f),
                new Vector3(configuracao.LarguraEmUnidades, configuracao.AlturaEmUnidades, 0f));
        }
    }
}
