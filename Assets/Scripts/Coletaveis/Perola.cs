using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Coletaveis
{
    /// <summary>
    /// Pérola que afunda devagar até perto do chão do andar e é coletada pelo mergulhador.
    /// A camada Coletavel não colide com o Chao, por isso a altura de parada vem de quem a solta.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(Collider2D))]
    public class Perola : MonoBehaviour
    {
        [SerializeField] private ConfigPerola config;

        private Rigidbody2D corpo;
        private PerolasDaFase perolas;
        private float alturaFinal;
        private bool coletada;

        private void Awake()
        {
            corpo = GetComponent<Rigidbody2D>();
            alturaFinal = transform.position.y;
        }

        /// <summary>Diz em que chão ela vai parar e quem a conta. Chame logo depois de instanciar.</summary>
        public void Soltar(float alturaDoChao, PerolasDaFase contagem)
        {
            perolas = contagem;
            alturaFinal = alturaDoChao + config.AlturaDeRepouso;
        }

        private void FixedUpdate()
        {
            Vector2 posicao = corpo.position;
            if (posicao.y > alturaFinal)
            {
                posicao.y = Mathf.Max(alturaFinal, posicao.y - config.VelocidadeDeQueda * Time.fixedDeltaTime);
                corpo.MovePosition(posicao);
            }
        }

        private void OnTriggerEnter2D(Collider2D outro)
        {
            if (!coletada && outro.TryGetComponent(out Mergulhador _))
            {
                Coletar();
            }
        }

        /// <summary>
        /// Conta a pérola para o jogador sem ele encostar nela e a apaga. Serve para a que fica no andar que sai
        /// da tela na descida: ela é do jogador, que derrotou o peixe.
        /// </summary>
        public void Recolher()
        {
            if (!coletada && !Coletar())
            {
                Destroy(gameObject);
            }
        }

        private bool Coletar()
        {
            if (perolas == null || !perolas.Coletar(config.Valor))
            {
                return false;
            }
            coletada = true;
            Debug.Log($"[Fase] Pérola coletada. Nesta fase: {perolas.Quantidade}");
            Destroy(gameObject);
            return true;
        }
    }
}
