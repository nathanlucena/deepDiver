using UnityEngine;

namespace DeepDiver.Coletaveis
{
    /// <summary>Pérola que o peixe solta. Pega, ela entra na contagem da fase.</summary>
    public class Perola : Coletavel
    {
        [SerializeField] private ConfigPerola config;

        private PerolasDaFase perolas;

        protected override float VelocidadeDeQueda => config.VelocidadeDeQueda;
        protected override float AlturaDeRepouso => config.AlturaDeRepouso;

        /// <summary>Diz em que chão ela vai parar e quem a conta. Chame logo depois de instanciar.</summary>
        public void Soltar(float alturaDoChao, PerolasDaFase contagem)
        {
            perolas = contagem;
            CairAte(alturaDoChao);
        }

        protected override bool Entregar()
        {
            if (perolas == null || !perolas.Coletar(config.Valor))
            {
                return false;
            }
            Debug.Log($"[Fase] Pérola coletada. Nesta fase: {perolas.Quantidade}");
            return true;
        }
    }
}
