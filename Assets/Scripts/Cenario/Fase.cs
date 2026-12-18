using System;
using DeepDiver.Coletaveis;
using DeepDiver.Peixes;
using UnityEngine;
namespace DeepDiver.Cenario
{
    /// <summary>
    /// Dados dos andares da fase. A lista de alturas é a fonte: o menu
    /// DeepDiver > Cena > Montar andares e paredes pinta os tiles a partir dela.
    /// </summary>
    public class Fase : MonoBehaviour
    {
        [Tooltip("Altura da superfície do chão de cada andar, em unidades, relativa a este objeto. " +
                 "O primeiro é o andar 1 (topo) e o último é o fundo. Use múltiplos de 0,5: o piso tem meia unidade.")]
        [SerializeField] private float[] alturasDosAndares = { 2.5f, -1.5f, -5.5f, -9.5f };

        // Do topo para o fundo. A posição de quem não abre fica vazia.
        private PlataformaAndar[] pisos;

        /// <summary>Dispara quando um peixe entra nesta fase.</summary>
        public event Action<Peixe> AoPeixeNascer;

        /// <summary>Dispara quando um peixe desta fase morre.</summary>
        public event Action<Peixe> AoPeixeMorrer;

        /// <summary>Pérolas pegas desde que a fase começou.</summary>
        public PerolasDaFase Perolas { get; } = new PerolasDaFase();

        public int QuantidadeDeAndares => alturasDosAndares.Length;

        /// <summary>
        /// Piso do andar, para abrir. Nulo no fundo, que não se atravessa. Vale a partir do Start.
        /// </summary>
        public PlataformaAndar PisoDoAndar(int andar)
        {
            pisos ??= ListarPisos();
            return pisos[andar - 1];
        }

        /// <summary>Do chão do andar até o piso de cima. Infinito no andar 1, que não tem piso em cima.</summary>
        public float EspacoLivre(int andar)
        {
            return andar == 1 ? float.PositiveInfinity : PisoDoAndar(andar - 1).Base - AlturaDoAndar(andar);
        }

        private PlataformaAndar[] ListarPisos()
        {
            var lista = new PlataformaAndar[QuantidadeDeAndares];
            foreach (PlataformaAndar piso in GetComponentsInChildren<PlataformaAndar>())
            {
                lista[AndarNaAltura(piso.Topo) - 1] = piso;
            }
            return lista;
        }

        /// <summary>O peixe chama ao ser posto num andar.</summary>
        public void AvisarNascimento(Peixe peixe)
        {
            AoPeixeNascer?.Invoke(peixe);
        }

        /// <summary>O peixe chama ao morrer.</summary>
        public void AvisarMorte(Peixe peixe)
        {
            AoPeixeMorrer?.Invoke(peixe);
        }

        /// <summary>Altura do chão no mundo. O andar 1 é o do topo.</summary>
        public float AlturaDoAndar(int andar)
        {
            return transform.position.y + alturasDosAndares[andar - 1];
        }

        /// <summary>Andar cujo chão está mais perto da altura dada, no mundo.</summary>
        public int AndarNaAltura(float alturaDosPes)
        {
            int maisPerto = 1;
            for (int andar = 2; andar <= QuantidadeDeAndares; andar++)
            {
                if (Mathf.Abs(AlturaDoAndar(andar) - alturaDosPes) < Mathf.Abs(AlturaDoAndar(maisPerto) - alturaDosPes))
                {
                    maisPerto = andar;
                }
            }
            return maisPerto;
        }

        private void OnDrawGizmosSelected()
        {
            Gizmos.color = Color.yellow;
            for (int andar = 1; andar <= QuantidadeDeAndares; andar++)
            {
                var centro = new Vector3(transform.position.x, AlturaDoAndar(andar), 0f);
                Gizmos.DrawLine(centro + Vector3.left * 5f, centro + Vector3.right * 5f);
            }
        }
    }
}
