using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Coletaveis
{
    /// <summary>
    /// Algo que um peixe solta: afunda devagar até perto do chão do andar e é pego pelo mergulhador ao encostar.
    /// A camada Coletavel não colide com o Chao, por isso a altura de parada vem de quem o solta.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(Collider2D))]
    public abstract class Coletavel : MonoBehaviour
    {
        private Rigidbody2D corpo;
        private float alturaFinal;
        private bool coletado;

        protected abstract float VelocidadeDeQueda { get; }

        /// <summary>Altura acima do chão do andar em que ele para.</summary>
        protected abstract float AlturaDeRepouso { get; }

        private void Awake()
        {
            corpo = GetComponent<Rigidbody2D>();
            alturaFinal = transform.position.y;
        }

        protected void CairAte(float alturaDoChao) => alturaFinal = alturaDoChao + AlturaDeRepouso;

        private void FixedUpdate()
        {
            Vector2 posicao = corpo.position;
            if (posicao.y > alturaFinal)
            {
                posicao.y = Mathf.Max(alturaFinal, posicao.y - VelocidadeDeQueda * Time.fixedDeltaTime);
                corpo.MovePosition(posicao);
            }
        }

        private void OnTriggerEnter2D(Collider2D outro)
        {
            if (!coletado && outro.TryGetComponent(out Mergulhador _))
            {
                Coletar();
            }
        }

        /// <summary>
        /// Entrega ao jogador sem ele encostar e apaga. Serve para o que fica no andar que sai da tela na
        /// descida: é do jogador, que derrotou o peixe.
        /// </summary>
        public void Recolher()
        {
            if (!coletado && !Coletar())
            {
                Destroy(gameObject);
            }
        }

        /// <summary>Dá ao jogador o que ele vale. Devolve falso se não pode mais ser pego: ele fica onde está.</summary>
        protected abstract bool Entregar();

        private bool Coletar()
        {
            if (!Entregar())
            {
                return false;
            }
            coletado = true;
            Destroy(gameObject);
            return true;
        }
    }
}
