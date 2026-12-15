using System;
using DeepDiver.Peixes;
using UnityEngine;

namespace DeepDiver.Cenario
{
    public enum EstadoDaFase
    {
        Jogando,
        Vencida
    }

    /// <summary>
    /// Conta os peixes vivos e decide o fim da fase. Cada fase termina uma vez só.
    /// </summary>
    public class GerenciadorDaFase : MonoBehaviour
    {
        [SerializeField] private Fase fase;

        /// <summary>Dispara quando o último peixe morre, com o jogo já pausado.</summary>
        public event Action AoVencer;

        public EstadoDaFase Estado { get; private set; } = EstadoDaFase.Jogando;
        public int PeixesVivos { get; private set; }

        private void Awake()
        {
            // A vitória pausa o jogo, e o timeScale não volta sozinho ao recarregar a cena.
            Time.timeScale = 1f;
        }

        private void OnEnable()
        {
            fase.AoPeixeNascer += ContarPeixe;
            fase.AoPeixeMorrer += DescontarPeixe;
        }

        private void OnDisable()
        {
            fase.AoPeixeNascer -= ContarPeixe;
            fase.AoPeixeMorrer -= DescontarPeixe;
        }

        private void ContarPeixe(Peixe peixe)
        {
            PeixesVivos++;
        }

        private void DescontarPeixe(Peixe peixe)
        {
            PeixesVivos--;
            if (PeixesVivos == 0 && Estado == EstadoDaFase.Jogando)
            {
                Vencer();
            }
        }

        private void Vencer()
        {
            Estado = EstadoDaFase.Vencida;
            Time.timeScale = 0f;
            Debug.Log("[Fase] Vitória: todos os peixes foram derrotados.");
            AoVencer?.Invoke();
        }
    }
}
