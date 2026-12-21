using UnityEngine;

namespace DeepDiver.Combate
{
    /// <summary>
    /// Causa 1 de dano de peixe em quem encosta neste colisor. Confere a cada passo de física, e não só
    /// no começo do contato: quem continua encostado leva outro dano quando a invulnerabilidade acaba.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(BoxCollider2D))]
    public class DanoAoEncostar : MonoBehaviour
    {
        [SerializeField] private LayerMask alvos;

        private readonly Collider2D[] encostados = new Collider2D[4];
        private Rigidbody2D corpo;
        private BoxCollider2D colisor;
        private ContactFilter2D filtro;

        private void Awake()
        {
            corpo = GetComponent<Rigidbody2D>();
            colisor = GetComponent<BoxCollider2D>();
            filtro = new ContactFilter2D { useTriggers = false };
            filtro.SetLayerMask(alvos);
        }

        private void FixedUpdate()
        {
            // O OnTriggerStay2D não serve: ele para de ser chamado quando os corpos dormem.
            int total = Physics2D.OverlapBox(corpo.position, colisor.size, 0f, filtro, encostados);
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
