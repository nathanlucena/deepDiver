using DeepDiver.Combate;
using UnityEngine;

namespace DeepDiver.Jogador
{
    /// <summary>
    /// Bolhas do mergulhador: poucas enquanto ele nada e uma rajada na braçada e a cada dano. O
    /// ritmo, a subida, o tempo de vida e o limite de bolhas ficam no Particle System.
    /// </summary>
    [RequireComponent(typeof(Mergulhador), typeof(Vida))]
    public class BolhasMergulhador : MonoBehaviour
    {
        [SerializeField] private ParticleSystem bolhas;

        [Tooltip("Quantas bolhas saem de uma vez na braçada.")]
        [SerializeField, Min(0)] private int bolhasNaBracada = 7;

        [Tooltip("Quantas bolhas saem de uma vez a cada dano. Zero desliga.")]
        [SerializeField, Min(0)] private int bolhasNoDano = 5;

        private Mergulhador mergulhador;
        private Vida vida;

        private void Awake()
        {
            mergulhador = GetComponent<Mergulhador>();
            vida = GetComponent<Vida>();
        }

        private void OnEnable()
        {
            mergulhador.AoDarBracada += SoltarNaBracada;
            vida.AoReceberDano += SoltarNoDano;
        }

        private void OnDisable()
        {
            mergulhador.AoDarBracada -= SoltarNaBracada;
            vida.AoReceberDano -= SoltarNoDano;
        }

        private void Update()
        {
            ParticleSystem.EmissionModule emissao = bolhas.emission;
            emissao.enabled = mergulhador.Estado == EstadoMergulhador.Nadando;
        }

        private void SoltarNaBracada() => bolhas.Emit(bolhasNaBracada);
        private void SoltarNoDano() => bolhas.Emit(bolhasNoDano);
    }
}
