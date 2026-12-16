using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Bolhas que sobem de onde um peixe vai nascer. É só visual. O ritmo, a velocidade e o tempo de
    /// vida ficam no Particle System; perto do piso de cima, as bolhas somem antes para não passar dele.
    /// </summary>
    [RequireComponent(typeof(ParticleSystem))]
    public class AvisoDePeixe : MonoBehaviour
    {
        [Tooltip("Quantas bolhas saem de uma vez no começo do aviso.")]
        [SerializeField, Min(0)] private int bolhasNoInicio = 4;

        private ParticleSystem bolhas;
        private ParticleSystem.MinMaxCurve vidaNormal;
        private float velocidadeMaxima;
        private float topoDaBolha;

        private void Awake()
        {
            bolhas = GetComponent<ParticleSystem>();
            ParticleSystem.MainModule principal = bolhas.main;
            vidaNormal = principal.startLifetime;
            velocidadeMaxima = bolhas.velocityOverLifetime.y.constantMax;
            // A bolha nasce na altura da forma de emissão, e o desenho passa meia bolha do centro.
            topoDaBolha = bolhas.shape.position.y + principal.startSize.constantMax * 0.5f;
        }

        /// <param name="espacoAcima">Do lugar até o piso de cima, em unidades. Pode ser infinito.</param>
        public void Comecar(Vector2 lugar, float espacoAcima)
        {
            // As bolhas são simuladas no mundo: as do lugar anterior terminam de subir onde estão.
            transform.position = lugar;
            float vidaMaxima = Mathf.Max(0f, espacoAcima - topoDaBolha) / velocidadeMaxima;
            ParticleSystem.MainModule principal = bolhas.main;
            principal.startLifetime = new ParticleSystem.MinMaxCurve(
                Mathf.Min(vidaNormal.constantMin, vidaMaxima), Mathf.Min(vidaNormal.constantMax, vidaMaxima));
            bolhas.Play();
            bolhas.Emit(bolhasNoInicio);
        }

        public void Parar()
        {
            bolhas.Stop(true, ParticleSystemStopBehavior.StopEmitting);
        }
    }
}
