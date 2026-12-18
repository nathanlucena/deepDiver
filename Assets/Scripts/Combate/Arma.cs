using System;
using UnityEngine;

namespace DeepDiver.Combate
{
    /// <summary>
    /// Arma sempre ativa na frente de quem a segura: atinge todo alvo que entrar na área, sem
    /// precisar de comando. Fica num filho do mergulhador, na camada Ataque: para trocar de arma,
    /// troque a ConfigArma ou este objeto. Para guardá-la, desligue o componente.
    /// </summary>
    public class Arma : MonoBehaviour
    {
        [SerializeField] private ConfigArma config;

        [Tooltip("Corpo de quem segura a arma. A área do golpe acompanha a posição dele.")]
        [SerializeField] private Rigidbody2D portador;

        [Header("Depuração")]
        [Tooltip("Mostra a área do golpe, que é maior que o desenho da faca.")]
        [SerializeField] private bool mostrarGolpe;
        [SerializeField] private SpriteRenderer desenhoDoGolpe;

        /// <summary>Dispara quando o golpe tira vida de alguém, uma vez por passo mesmo com vários alvos.</summary>
        public event Action AoAcertar;

        private readonly Collider2D[] alcancados = new Collider2D[16];
        private ContactFilter2D alvos;
        private int sentido = 1;

        private void Awake()
        {
            // Quem leva o golpe sai da matriz de colisão da camada deste objeto (Ataque).
            alvos = new ContactFilter2D { useTriggers = true };
            alvos.SetLayerMask(Physics2D.GetLayerCollisionMask(gameObject.layer));
        }

        private void OnDisable()
        {
            desenhoDoGolpe.enabled = false;
        }

        private void Update()
        {
            desenhoDoGolpe.enabled = mostrarGolpe;
            desenhoDoGolpe.transform.localPosition = config.CentroDoGolpe(sentido);
            desenhoDoGolpe.transform.localScale = config.TamanhoDoGolpe;
        }

        // Consulta a área a cada passo, em vez de usar um colisor Trigger: assim quem já estava
        // dentro também é atingido, e a arma não entra nas checagens de parede do mergulhador.
        private void FixedUpdate()
        {
            Vector2 centro = portador.position + config.CentroDoGolpe(sentido);
            int total = Physics2D.OverlapBox(centro, config.TamanhoDoGolpe, 0f, alvos, alcancados);
            bool acertou = false;
            for (int i = 0; i < total; i++)
            {
                // Quem tem mais de 1 de vida só leva outro golpe no fim da invulnerabilidade.
                if (alcancados[i].TryGetComponent(out Vida vida))
                {
                    acertou |= vida.ReceberDano(config.Dano);
                }
            }
            if (acertou)
            {
                AoAcertar?.Invoke();
            }
        }

        /// <summary>Passa a arma para o lado dado: 1 = direita, -1 = esquerda.</summary>
        public void Virar(int lado)
        {
            sentido = lado;
        }

        private void OnDrawGizmosSelected()
        {
            if (config == null)
            {
                return;
            }
            Gizmos.color = Color.red;
            Gizmos.DrawWireCube(transform.position + (Vector3)config.CentroDoGolpe(sentido), config.TamanhoDoGolpe);
        }
    }
}
