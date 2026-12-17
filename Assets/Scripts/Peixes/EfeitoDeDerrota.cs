using UnityEngine;

namespace DeepDiver.Peixes
{
    /// <summary>
    /// Imagem do peixe que acabou de morrer: toca a animação de dano, sobe um pouco e some. É só
    /// visual, sem colisor, e não conta como peixe. Usa o tempo real porque a vitória pausa o jogo
    /// no mesmo instante em que o último peixe morre.
    /// </summary>
    [RequireComponent(typeof(SpriteRenderer), typeof(Animator))]
    public class EfeitoDeDerrota : MonoBehaviour
    {
        private static readonly int Dano = Animator.StringToHash("Dano");

        [Tooltip("Segundos até sumir.")]
        [SerializeField, Min(0.1f)] private float duracao = 0.5f;

        [Tooltip("Quanto ele sobe até sumir, em unidades. Perto do piso de cima, sobe menos.")]
        [SerializeField, Min(0f)] private float subida = 0.5f;

        private SpriteRenderer desenho;
        private Vector3 origem;
        private float tempo;

        private void Awake()
        {
            desenho = GetComponent<SpriteRenderer>();
            origem = transform.position;
            var animator = GetComponent<Animator>();
            animator.updateMode = AnimatorUpdateMode.UnscaledTime;
            animator.Play(Dano);
        }

        /// <summary>Chame logo depois de instanciar.</summary>
        /// <param name="lado">Lado em que o peixe estava virado: 1 = direita, -1 = esquerda.</param>
        /// <param name="espacoAcima">Quanto o desenho pode subir sem passar do limite do andar.</param>
        public void Iniciar(int lado, float espacoAcima)
        {
            transform.localScale = new Vector3(lado, 1f, 1f);
            subida = Mathf.Clamp(espacoAcima, 0f, subida);
        }

        private void Update()
        {
            tempo += Time.unscaledDeltaTime;
            if (tempo >= duracao)
            {
                Destroy(gameObject);
                return;
            }
            float parte = tempo / duracao;
            transform.position = origem + new Vector3(0f, subida * parte, 0f);
            // Inteiro na primeira metade e sumindo aos poucos na segunda.
            desenho.color = new Color(1f, 1f, 1f, Mathf.Clamp01(2f - 2f * parte));
        }
    }
}
