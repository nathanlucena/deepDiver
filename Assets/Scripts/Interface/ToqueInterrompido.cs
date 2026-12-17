using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;
using UnityEngine.InputSystem.UI;

namespace DeepDiver.Interface
{
    /// <summary>
    /// O módulo do Input System avisa do mesmo jeito quando o dedo solta e quando o Android interrompe o
    /// toque (voltar pela borda da tela, por exemplo). Aqui dá para saber qual dos dois foi.
    /// </summary>
    public static class ToqueInterrompido
    {
        public static bool Conferir(PointerEventData toque)
        {
            if (toque is not ExtendedPointerEventData { device: Touchscreen tela, touchId: var id })
            {
                return false;
            }
            foreach (TouchControl dedo in tela.touches)
            {
                if (dedo.touchId.ReadValue() == id)
                {
                    return dedo.phase.ReadValue() == TouchPhase.Canceled;
                }
            }
            return false;
        }
    }
}
