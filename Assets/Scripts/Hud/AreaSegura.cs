using UnityEngine;
// O Screen do UnityEngine.Device devolve a área segura do aparelho escolhido no Device Simulator.
using Screen = UnityEngine.Device.Screen;

namespace DeepDiver.Hud
{
    /// <summary>
    /// Ajusta este painel à área segura da tela, para o recorte da câmera não cobrir o que está nele.
    /// O painel precisa ser filho direto do Canvas, que cobre a tela inteira.
    /// </summary>
    [RequireComponent(typeof(RectTransform))]
    public class AreaSegura : MonoBehaviour
    {
        private Rect areaAnterior;
        private Vector2 telaAnterior;

        private void OnEnable() => Conferir();

        private void Update() => Conferir();

        private void Conferir()
        {
            Rect area = Screen.safeArea;
            var tela = new Vector2(Screen.width, Screen.height);
            if (area == areaAnterior && tela == telaAnterior)
            {
                return;
            }
            areaAnterior = area;
            telaAnterior = tela;
            Ajustar(area, tela);
        }

        /// <summary>Os dois em pixels da tela, com a origem embaixo à esquerda.</summary>
        public void Ajustar(Rect area, Vector2 tela)
        {
            if (tela.x <= 0f || tela.y <= 0f)
            {
                return;
            }
            var painel = (RectTransform)transform;
            painel.anchorMin = area.min / tela;
            painel.anchorMax = area.max / tela;
            painel.offsetMin = Vector2.zero;
            painel.offsetMax = Vector2.zero;
        }
    }
}
