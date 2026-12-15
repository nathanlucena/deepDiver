using System.Collections;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Chão de um andar que se atravessa vindo de baixo (Platform Effector 2D) e que pode
    /// ser desligado por um instante para um corpo descer. O chão do fundo não tem este componente.
    /// </summary>
    [RequireComponent(typeof(CompositeCollider2D), typeof(PlatformEffector2D))]
    public class PlataformaAndar : MonoBehaviour
    {
        private static readonly WaitForFixedUpdate EsperarPasso = new WaitForFixedUpdate();

        private Collider2D chao;

        private void Awake()
        {
            chao = GetComponent<CompositeCollider2D>();
        }

        /// <summary>
        /// Desliga o chão só para o colisor dado. Religa depois dos segundos pedidos, ou mais
        /// tarde se ele ainda estiver no meio do chão, para não ser empurrado de volta.
        /// </summary>
        public void DesligarPara(Collider2D quem, float segundos)
        {
            StartCoroutine(Desligar(quem, segundos));
        }

        private IEnumerator Desligar(Collider2D quem, float segundos)
        {
            Physics2D.IgnoreCollision(quem, chao, true);
            float religarEm = Time.fixedTime + segundos;
            do
            {
                yield return EsperarPasso;
            }
            while (quem != null && (Time.fixedTime < religarEm || quem.bounds.Intersects(chao.bounds)));

            if (quem != null)
            {
                Physics2D.IgnoreCollision(quem, chao, false);
            }
        }
    }
}
