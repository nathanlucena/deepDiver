using DeepDiver.Combate;
using UnityEngine;

namespace DeepDiver.Cartas
{
    /// <summary>
    /// A Bolha Escudo (DIVE-79), no mergulhador: pronta, ela barra o próximo golpe (peixe, choque, baiacu, tubarão),
    /// estoura e volta depois da recarga do nível. A falta de ar passa. O desenho é a bolha em volta do corpo,
    /// parada em laço, e o estouro, uma vez. Tudo no tempo do jogo: na pausa e na escolha das cartas, ela espera.
    /// </summary>
    public class BolhaEscudo : MonoBehaviour
    {
        private enum Etapa
        {
            Desligada,
            Pronta,
            Estourando,
            Recarregando
        }

        [SerializeField] private Vida vida;
        [SerializeField] private SpriteRenderer desenho;

        [Tooltip("Os quadros da folha escudo-da-bolha.")]
        [SerializeField] private Sprite[] parada = new Sprite[2];
        [SerializeField] private Sprite[] estouro = new Sprite[3];
        [SerializeField, Min(0.1f)] private float paradaPorSegundo = 3f;
        [SerializeField, Min(0.1f)] private float estouroPorSegundo = 12f;

        private Etapa etapa;
        private float recarga;
        private float desde;
        private float prontaEm;

        /// <summary>Pronta para barrar o próximo golpe.</summary>
        public bool Pronta => etapa == Etapa.Pronta;

        private void Awake() => desenho.enabled = false;

        private void OnDisable()
        {
            if (vida.Bloqueio == Bloquear)
            {
                vida.Bloqueio = null;
            }
        }

        /// <summary>Liga o escudo, ou troca a recarga de um ligado. Na primeira vez, ele já vem pronto.</summary>
        public void Ligar(float segundosDeRecarga)
        {
            recarga = segundosDeRecarga;
            if (etapa == Etapa.Desligada)
            {
                vida.Bloqueio = Bloquear;
                Mudar(Etapa.Pronta);
            }
        }

        private bool Bloquear()
        {
            if (etapa != Etapa.Pronta)
            {
                return false;
            }
            prontaEm = Time.time + recarga;
            Mudar(Etapa.Estourando);
            Debug.Log($"[Cartas] A Bolha Escudo barrou um golpe. Volta em {recarga} s.");
            return true;
        }

        private void Mudar(Etapa nova)
        {
            etapa = nova;
            desde = Time.time;
            desenho.enabled = nova == Etapa.Pronta || nova == Etapa.Estourando;
        }

        private void Update()
        {
            if (vida.EstaMorto)
            {
                desenho.enabled = false;
                return;
            }
            float passou = Time.time - desde;
            switch (etapa)
            {
                case Etapa.Pronta:
                    desenho.sprite = parada[Mathf.FloorToInt(passou * paradaPorSegundo) % parada.Length];
                    break;
                case Etapa.Estourando:
                    int quadro = Mathf.FloorToInt(passou * estouroPorSegundo);
                    if (quadro >= estouro.Length)
                    {
                        Mudar(Etapa.Recarregando);
                    }
                    else
                    {
                        desenho.sprite = estouro[quadro];
                    }
                    break;
                case Etapa.Recarregando:
                    if (Time.time >= prontaEm)
                    {
                        Mudar(Etapa.Pronta);
                    }
                    break;
            }
        }
    }
}
