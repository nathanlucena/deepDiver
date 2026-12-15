using System;
using System.Collections;
using DeepDiver.Combate;
using DeepDiver.Peixes;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.Cenario
{
    public enum EstadoDaFase
    {
        Jogando,
        Vencida,
        Perdida
    }

    /// <summary>
    /// Conta os peixes vivos e decide o fim da fase. Cada fase termina uma vez só.
    /// </summary>
    public class GerenciadorDaFase : MonoBehaviour
    {
        [SerializeField] private Fase fase;
        [SerializeField] private Vida vidaDoMergulhador;

        [Tooltip("Segundos entre a derrota e o recomeço da fase.")]
        [SerializeField, Min(0f)] private float tempoParaRecomecar = 2f;

        /// <summary>Dispara quando o último peixe morre, com o jogo já pausado.</summary>
        public event Action AoVencer;

        /// <summary>Dispara quando o mergulhador morre. A fase recomeça logo depois.</summary>
        public event Action AoPerder;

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
            vidaDoMergulhador.AoMorrer += Perder;
        }

        private void OnDisable()
        {
            fase.AoPeixeNascer -= ContarPeixe;
            fase.AoPeixeMorrer -= DescontarPeixe;
            vidaDoMergulhador.AoMorrer -= Perder;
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

        private void Perder()
        {
            // Se o último peixe e o mergulhador morrerem juntos, vale o que aconteceu primeiro.
            if (Estado != EstadoDaFase.Jogando)
            {
                return;
            }
            Estado = EstadoDaFase.Perdida;
            Debug.Log("[Fase] Derrota: o mergulhador morreu.");
            AoPerder?.Invoke();
            StartCoroutine(Recomecar());
        }

        private IEnumerator Recomecar()
        {
            yield return new WaitForSeconds(tempoParaRecomecar);
            SceneManager.LoadScene(gameObject.scene.name);
        }
    }
}
