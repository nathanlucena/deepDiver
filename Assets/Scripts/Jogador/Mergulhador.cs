using DeepDiver.Entrada;
using UnityEngine;

namespace DeepDiver.Jogador
{
    public enum EstadoMergulhador
    {
        Parado,
        Nadando
    }

    /// <summary>
    /// Mergulhador que nada sozinho para os lados e responde aos gestos.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D))]
    public class Mergulhador : MonoBehaviour
    {
        [SerializeField] private ConfigMergulhador config;
        [SerializeField] private InputGestos gestos;

        [Tooltip("Filho com os sprites. É espelhado para virar o mergulhador.")]
        [SerializeField] private Transform visual;

        private Rigidbody2D corpo;
        private EstadoMergulhador estado = EstadoMergulhador.Parado;
        private int sentido = 1;

        public EstadoMergulhador Estado => estado;

        /// <summary>1 = virado para a direita, -1 = virado para a esquerda.</summary>
        public int Sentido => sentido;

        private void Awake()
        {
            corpo = GetComponent<Rigidbody2D>();
        }

        private void OnEnable()
        {
            gestos.AoDeslizar += AoDeslizar;
        }

        private void OnDisable()
        {
            gestos.AoDeslizar -= AoDeslizar;
        }

        private void Start()
        {
            Nadar(sentido);
        }

        private void FixedUpdate()
        {
            corpo.linearVelocityX = estado == EstadoMergulhador.Nadando ? sentido * config.VelocidadeNado : 0f;
        }

        private void AoDeslizar(Direcao direcao)
        {
            switch (direcao)
            {
                case Direcao.Esquerda:
                    DeslizarParaOLado(-1);
                    break;
                case Direcao.Direita:
                    DeslizarParaOLado(1);
                    break;
            }
        }

        private void DeslizarParaOLado(int lado)
        {
            if (estado == EstadoMergulhador.Parado)
            {
                Nadar(lado);
            }
            else if (lado != sentido)
            {
                MudarEstado(EstadoMergulhador.Parado);
            }
        }

        private void Nadar(int lado)
        {
            sentido = lado;
            visual.localScale = new Vector3(lado, 1f, 1f);
            MudarEstado(EstadoMergulhador.Nadando);
        }

        private void MudarEstado(EstadoMergulhador novo)
        {
            estado = novo;
        }
    }
}
