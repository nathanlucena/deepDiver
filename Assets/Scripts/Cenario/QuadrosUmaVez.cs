using System;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Toca os quadros uma vez e para no último, ou some. Pode mudar de lugar a cada quadro. Se o objeto
    /// também tem um QuadrosEmLaco, ele é desligado para dar lugar a esta animação. Segue o tempo do jogo.
    /// </summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class QuadrosUmaVez : MonoBehaviour
    {
        [SerializeField] private Sprite[] quadros;

        [SerializeField, Min(0.1f)] private float quadrosPorSegundo = 10f;

        [Tooltip("Posição local em cada quadro. Vazia, o objeto fica parado.")]
        [SerializeField] private Vector2[] posicoes;

        [Tooltip("Começa sozinha quando o objeto liga.")]
        [SerializeField] private bool tocarAoLigar;

        [Tooltip("Esconde o desenho depois do último quadro.")]
        [SerializeField] private bool sumirNoFim;

        private SpriteRenderer desenho;
        private float ritmo;
        private float inicio;
        private int atual;

        /// <summary>Dispara quando o último quadro termina.</summary>
        public event Action AoTerminar;

        public bool Tocando { get; private set; }

        /// <summary>O quadro na tela, a partir de 0.</summary>
        public int Quadro => atual;

        private void Awake()
        {
            desenho = GetComponent<SpriteRenderer>();
        }

        private void OnEnable()
        {
            if (tocarAoLigar)
            {
                Tocar();
            }
        }

        private void OnDisable()
        {
            Tocando = false;
        }

        /// <summary>Toca do começo, mesmo que já esteja tocando.</summary>
        [ContextMenu("Tocar (só no Play)")]
        public void Tocar() => Tocar(quadros.Length / quadrosPorSegundo);

        /// <summary>Toca do começo, com todos os quadros cabendo nesse tempo.</summary>
        public void Tocar(float segundos)
        {
            if (!Application.isPlaying)
            {
                Debug.LogWarning("[DeepDiver] A animação só toca no Play.", this);
                return;
            }
            if (TryGetComponent(out QuadrosEmLaco laco))
            {
                laco.enabled = false;
            }
            Tocando = true;
            ritmo = quadros.Length / Mathf.Max(segundos, 0.01f);
            inicio = Time.time;
            desenho.enabled = true;
            Mostrar(0);
        }

        private void Update()
        {
            if (!Tocando)
            {
                return;
            }
            int quadro = (int)((Time.time - inicio) * ritmo);
            if (quadro >= quadros.Length)
            {
                Terminar();
            }
            else if (quadro != atual)
            {
                Mostrar(quadro);
            }
        }

        private void Mostrar(int quadro)
        {
            atual = quadro;
            desenho.sprite = quadros[quadro];
            if (posicoes.Length > 0)
            {
                transform.localPosition = posicoes[quadro];
            }
        }

        private void Terminar()
        {
            Tocando = false;
            // Se a tela travou por um instante, o último quadro pode não ter aparecido.
            Mostrar(quadros.Length - 1);
            desenho.enabled = !sumirNoFim;
            AoTerminar?.Invoke();
        }
    }
}
