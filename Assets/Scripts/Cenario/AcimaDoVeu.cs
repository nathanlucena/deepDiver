using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Põe desenhos por cima do véu da visão (DIVE-80), somando à ordem deles. Com "sempre", fica por cima desde o
    /// começo (o mergulhador, que avisa a falta de ar no próprio corpo, e o aviso de peixe); sem, quem é dono liga e
    /// desliga, como a enguia com os raios do choque. Os inimigos escurecem junto com o mapa: a alga, que precisa
    /// ser desenhada por cima do mergulhador, sobe com "escurecer". Aceita partículas, que também são Renderer.
    /// </summary>
    public class AcimaDoVeu : MonoBehaviour
    {
        /// <summary>A ordem do véu escuro; o turvo fica logo acima. Tudo no jogo fica de 15 para baixo.</summary>
        public const int OrdemDoVeu = 16;

        /// <summary>Somado à ordem de quem sobe: 5 vira 25, 15 vira 35, sempre acima do véu.</summary>
        public const int Subida = 20;

        [SerializeField] private Renderer[] desenhos;
        [SerializeField] private bool sempre;

        [Tooltip("Escurece os sprites o mesmo tanto que os véus escurecem o mapa. Muda só o RGB, não a opacidade.")]
        [SerializeField] private bool escurecer;

        private bool acima;

        private void Awake()
        {
            if (sempre)
            {
                Ligar(true);
            }
        }

        private void LateUpdate()
        {
            if (!escurecer)
            {
                return;
            }
            float brilho = acima ? VeuDaVisao.Claridade : 1f;
            foreach (Renderer desenho in desenhos)
            {
                if (desenho is SpriteRenderer sprite)
                {
                    sprite.color = new Color(brilho, brilho, brilho, sprite.color.a);
                }
            }
        }

        /// <summary>Sobe ou volta os desenhos. Chamar de novo com o mesmo valor não muda nada.</summary>
        public void Ligar(bool subir)
        {
            if (subir == acima)
            {
                return;
            }
            acima = subir;
            foreach (Renderer desenho in desenhos)
            {
                if (desenho != null)
                {
                    desenho.sortingOrder += subir ? Subida : -Subida;
                }
            }
        }
    }
}
