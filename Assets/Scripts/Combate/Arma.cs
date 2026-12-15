using System.Collections.Generic;
using UnityEngine;

namespace DeepDiver.Combate
{
    /// <summary>
    /// Golpe curto na frente de quem a segura. Fica num filho do mergulhador, na camada Ataque:
    /// para trocar de arma, troque a ConfigArma ou este objeto.
    /// </summary>
    public class Arma : MonoBehaviour
    {
        [SerializeField] private ConfigArma config;

        [Tooltip("Corpo de quem segura a arma. O golpe sai da posição dele.")]
        [SerializeField] private Rigidbody2D portador;

        [Header("Depuração")]
        [Tooltip("Mostra a área do golpe enquanto ele está ativo.")]
        [SerializeField] private bool mostrarGolpe = true;
        [SerializeField] private SpriteRenderer desenhoDoGolpe;

        private readonly Collider2D[] alcancados = new Collider2D[16];
        private readonly List<Vida> golpeados = new List<Vida>(16);
        private ContactFilter2D alvos;
        private int sentidoDoGolpe = 1;
        private float ativaAte = float.NegativeInfinity;
        private float proximoAtaque = float.NegativeInfinity;

        public bool Ativa => Time.fixedTime < ativaAte;

        private void Awake()
        {
            desenhoDoGolpe.enabled = false;
            // Quem leva o golpe sai da matriz de colisão da camada deste objeto (Ataque).
            alvos = new ContactFilter2D { useTriggers = true };
            alvos.SetLayerMask(Physics2D.GetLayerCollisionMask(gameObject.layer));
        }

        private void FixedUpdate()
        {
            if (Ativa)
            {
                Golpear();
            }
            else if (desenhoDoGolpe.enabled)
            {
                desenhoDoGolpe.enabled = false;
            }
        }

        /// <summary>
        /// Ataca para o lado dado (1 = direita, -1 = esquerda). Chame no FixedUpdate.
        /// Devolve falso se o intervalo desde o último ataque ainda não passou.
        /// </summary>
        public bool Atacar(int sentido)
        {
            if (Time.fixedTime < proximoAtaque)
            {
                return false;
            }
            // Meio passo a menos: o arredondamento do tempo não soma nem tira um passo de física.
            float folga = Time.fixedDeltaTime * 0.5f;
            proximoAtaque = Time.fixedTime + config.Intervalo - folga;
            ativaAte = Time.fixedTime + config.Duracao - folga;
            sentidoDoGolpe = sentido;
            golpeados.Clear();
            MostrarGolpe(sentido);
            return true;
        }

        // Consulta a área a cada passo, em vez de usar um colisor Trigger: assim quem já estava
        // dentro também é atingido, e o golpe não entra nas checagens de parede do mergulhador.
        private void Golpear()
        {
            Vector2 centro = portador.position + config.CentroDoGolpe(sentidoDoGolpe);
            int total = Physics2D.OverlapBox(centro, config.TamanhoDoGolpe, 0f, alvos, alcancados);
            for (int i = 0; i < total; i++)
            {
                // Cada golpe tira vida de cada alvo uma vez só.
                if (alcancados[i].TryGetComponent(out Vida vida) && !golpeados.Contains(vida) && vida.ReceberDano())
                {
                    golpeados.Add(vida);
                }
            }
        }

        private void MostrarGolpe(int sentido)
        {
            desenhoDoGolpe.enabled = mostrarGolpe;
            desenhoDoGolpe.transform.localPosition = config.CentroDoGolpe(sentido);
            desenhoDoGolpe.transform.localScale = config.TamanhoDoGolpe;
        }

        private void OnDrawGizmosSelected()
        {
            if (config == null)
            {
                return;
            }
            Gizmos.color = Color.red;
            Gizmos.DrawWireCube(transform.position + (Vector3)config.CentroDoGolpe(1), config.TamanhoDoGolpe);
        }
    }
}
