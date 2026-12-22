using UnityEngine;

namespace DeepDiver.Combate
{
    /// <summary>
    /// Causa 1 de dano de peixe em quem encosta neste colisor. Confere a cada passo de física, e não só
    /// no começo do contato: quem continua encostado leva outro dano quando a invulnerabilidade acaba.
    /// Serve também numa parte do inimigo que só dá dano, como o bico do peixe-espada: um filho com o
    /// próprio colisor e sem Vida, que a faca encontra mas não fere.
    /// </summary>
    [RequireComponent(typeof(BoxCollider2D))]
    public class DanoAoEncostar : MonoBehaviour
    {
        [SerializeField] private LayerMask alvos;

        private readonly Collider2D[] encostados = new Collider2D[4];
        private BoxCollider2D colisor;
        private ContactFilter2D filtro;

        private void Awake()
        {
            colisor = GetComponent<BoxCollider2D>();
            filtro = new ContactFilter2D { useTriggers = false };
            filtro.SetLayerMask(alvos);
        }

        private void FixedUpdate()
        {
            // O OnTriggerStay2D não serve: ele para de ser chamado quando os corpos dormem. Os limites são os do
            // colisor na física, já com o offset e o espelho do Visual, se ele for filho dele.
            Bounds limites = colisor.bounds;
            int total = Physics2D.OverlapBox(limites.center, limites.size, 0f, filtro, encostados);
            for (int i = 0; i < total; i++)
            {
                if (encostados[i].TryGetComponent(out Vida vida))
                {
                    vida.ReceberDano(OrigemDoDano.Peixe);
                }
            }
        }
    }
}
