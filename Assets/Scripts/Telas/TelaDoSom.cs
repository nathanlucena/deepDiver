using DeepDiver.Interface;
using UnityEngine;
using UnityEngine.InputSystem;

namespace DeepDiver.Telas
{
    /// <summary>
    /// O painel de som da praia (DIVE-87): os volumes dos efeitos e do ambiente, que cada ControleDeVolume guarda
    /// sozinho. O bloco do menu some enquanto ele está aberto. O voltar do Android é o botão de voltar.
    /// </summary>
    public class TelaDoSom : MonoBehaviour
    {
        [SerializeField] private PainelDaTela tela;

        [Tooltip("O bloco do menu, escondido enquanto o painel está aberto.")]
        [SerializeField] private CanvasGroup menu;
        [SerializeField] private Botao voltar;

        /// <summary>Fechada de todo, com o menu de volta.</summary>
        public bool Fechada => tela.Fechada;

        private void OnEnable()
        {
            voltar.AoApertar += Fechar;
            tela.AoFechar += Soltar;
        }

        private void OnDisable()
        {
            voltar.AoApertar -= Fechar;
            tela.AoFechar -= Soltar;
        }

        public void Abrir()
        {
            if (tela.Fechada)
            {
                menu.alpha = 0f;
                menu.blocksRaycasts = false;
                tela.Abrir();
            }
        }

        private void Update()
        {
            // No Android, o voltar chega como o Esc do teclado.
            if (tela.Aberta && Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame)
            {
                Fechar();
            }
        }

        private void Fechar()
        {
            if (tela.Aberta)
            {
                // Volta por baixo do véu, que ainda segura o dedo.
                menu.alpha = 1f;
                tela.Fechar();
            }
        }

        private void Soltar() => menu.blocksRaycasts = true;
    }
}
