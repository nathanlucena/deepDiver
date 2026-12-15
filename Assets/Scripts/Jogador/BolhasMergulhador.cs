using UnityEngine;

namespace DeepDiver.Jogador
{
    /// <summary>
    /// Bolhas do mergulhador: poucas enquanto ele nada e uma rajada na braçada. O ritmo, a subida e
    /// o tempo de vida ficam no Particle System.
    /// </summary>
    [RequireComponent(typeof(Mergulhador))]
    public class BolhasMergulhador : MonoBehaviour
    {
        [SerializeField] private ParticleSystem bolhas;

        [Tooltip("Quantas bolhas saem de uma vez na braçada.")]
        [SerializeField, Min(0)] private int bolhasNaBracada = 7;

        private Mergulhador mergulhador;

        private void Awake()
        {
            mergulhador = GetComponent<Mergulhador>();
        }

        private void OnEnable()
        {
            mergulhador.AoDarBracada += SoltarRajada;
        }

        private void OnDisable()
        {
            mergulhador.AoDarBracada -= SoltarRajada;
        }

        private void Update()
        {
            ParticleSystem.EmissionModule emissao = bolhas.emission;
            emissao.enabled = mergulhador.Estado == EstadoMergulhador.Nadando;
        }

        private void SoltarRajada()
        {
            bolhas.Emit(bolhasNaBracada);
        }
    }
}
