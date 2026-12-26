using DeepDiver.Combate;
using UnityEngine;

namespace DeepDiver.Coletaveis
{
    /// <summary>
    /// Coração que o peixe solta às vezes. Cura o mergulhador. Se a vida encheu com ele já na água, ele vale uma
    /// pérola, como o que nem chega a aparecer com a vida cheia. O balanço é só do desenho.
    /// </summary>
    public class Coracao : Coletavel
    {
        private const float PixelsPorUnidade = 16f;

        [SerializeField] private ConfigDrops config;

        [Tooltip("Quanto vale a pérola que ele vira com a vida cheia.")]
        [SerializeField] private ConfigPerola configDaPerola;

        [Tooltip("Filho com o desenho, que balança. O colisor não balança.")]
        [SerializeField] private Transform visual;

        private Vida vida;
        private PerolasDaFase perolas;

        protected override float VelocidadeDeQueda => config.VelocidadeDoCoracao;
        protected override float AlturaDeRepouso => config.AlturaDoCoracao;

        /// <summary>Diz em que chão ele vai parar e quem ele cura. Chame logo depois de instanciar.</summary>
        public void Soltar(float alturaDoChao, Vida deQuem, PerolasDaFase contagem)
        {
            vida = deQuem;
            perolas = contagem;
            CairAte(alturaDoChao);
        }

        // De pixel em pixel do jogo (16 por unidade), sem girar nem mudar a escala.
        private void Update()
        {
            float onda = Mathf.Sin(Time.time / config.TempoDoBalanco * 2f * Mathf.PI);
            float altura = Mathf.Round(onda * config.BalancoEmPixels) / PixelsPorUnidade;
            visual.localPosition = new Vector3(0f, altura, 0f);
        }

        protected override bool Entregar()
        {
            if (vida == null || vida.EstaMorto)
            {
                return false;
            }
            if (vida.Curar(config.CuraDoCoracao))
            {
                Debug.Log($"[Fase] Coração pego. Vida: {vida.Atual} de {vida.Maxima}.");
                return true;
            }
            return perolas.Coletar(configDaPerola.Valor);
        }
    }
}
