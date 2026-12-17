using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Chão de um andar que pode ser aberto para um corpo passar. Fechado, é sólido por cima e por
    /// baixo. Quem abre decide a hora de fechar, porque só ele sabe para que lado o corpo vai sair.
    /// O chão do fundo não tem este componente.
    /// </summary>
    [RequireComponent(typeof(CompositeCollider2D))]
    public class PlataformaAndar : MonoBehaviour
    {
        private Collider2D chao;

        /// <summary>Altura da superfície, no mundo.</summary>
        public float Topo => chao.bounds.max.y;

        /// <summary>Altura da face de baixo, no mundo.</summary>
        public float Base => chao.bounds.min.y;

        private void Awake()
        {
            chao = GetComponent<CompositeCollider2D>();
        }

        /// <summary>Deixa só o colisor dado atravessar, nos dois sentidos.</summary>
        public void AbrirPara(Collider2D quem) => Physics2D.IgnoreCollision(quem, chao, true);

        /// <summary>Volta a ser sólido. Só feche com o corpo fora do chão, senão ele é empurrado.</summary>
        public void FecharPara(Collider2D quem) => Physics2D.IgnoreCollision(quem, chao, false);

        /// <summary>1 = o corpo está todo acima do chão, -1 = todo abaixo, 0 = ainda no meio.</summary>
        public int LadoDe(Collider2D quem)
        {
            if (quem.bounds.min.y >= Topo)
            {
                return 1;
            }
            return quem.bounds.max.y <= Base ? -1 : 0;
        }
    }
}
