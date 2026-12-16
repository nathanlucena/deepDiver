using System;
using System.Collections.Generic;
using DeepDiver.Jogador;
using DeepDiver.Peixes;
using UnityEngine;
using Random = UnityEngine.Random;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Cria os peixes da ConfigFase no início da fase. Cada andar é dividido em vagas do
    /// tamanho do maior peixe mais a folga, e cada peixe ocupa uma vaga sorteada: assim
    /// nenhum nasce com a cauda na parede, em cima de outro ou encostado no mergulhador.
    /// A altura também é sorteada, longe das dos outros peixes do andar.
    /// </summary>
    public class PosicionadorDePeixes : MonoBehaviour
    {
        // Altura em que a distância entre as paredes é medida, acima do chão do andar.
        private const float AlturaDaMedida = 0.5f;
        private const float AlcanceDaMedida = 100f;

        [SerializeField] private ConfigFase config;
        [SerializeField] private Fase fase;
        [SerializeField] private Mergulhador mergulhador;
        [SerializeField] private LayerMask camadaParede;

        private void Start()
        {
            float tamanhoDaVaga = Maior(tipo => tipo.Largura) + config.FolgaEntrePeixes;
            float folgaDaParede = Maior(tipo => tipo.FolgaDaParede);
            var vagasPorAndar = new Dictionary<int, List<float>>();
            var alturasPorAndar = new Dictionary<int, List<float>>();

            foreach (ConfigFase.GrupoDePeixes grupo in config.Peixes)
            {
                if (grupo.tipo == null || grupo.andar < 1 || grupo.andar > fase.QuantidadeDeAndares)
                {
                    Debug.LogWarning($"[Fase] Grupo ignorado na {config.name}: andar {grupo.andar} " +
                                     "não existe ou o tipo de peixe está vazio.", config);
                    continue;
                }
                if (!vagasPorAndar.TryGetValue(grupo.andar, out List<float> vagas))
                {
                    vagas = ListarVagas(grupo.andar, tamanhoDaVaga, folgaDaParede);
                    vagasPorAndar.Add(grupo.andar, vagas);
                    alturasPorAndar.Add(grupo.andar, new List<float>());
                }
                Criar(grupo, vagas, alturasPorAndar[grupo.andar]);
            }
        }

        private void Criar(ConfigFase.GrupoDePeixes grupo, List<float> vagas, List<float> alturas)
        {
            int cabem = Mathf.Min(grupo.quantidade, vagas.Count);
            for (int i = 0; i < cabem; i++)
            {
                int sorteada = Random.Range(0, vagas.Count);
                float x = vagas[sorteada];
                vagas.RemoveAt(sorteada);

                float altura = grupo.tipo.SortearAltura(fase, grupo.andar, alturas, config.DiferencaDeAltura);
                alturas.Add(altura);

                Peixe peixe = Instantiate(grupo.tipo, transform);
                peixe.Nascer(fase, mergulhador, grupo.andar, x, altura, Random.value < 0.5f ? -1 : 1);
            }

            if (cabem < grupo.quantidade)
            {
                Debug.LogWarning($"[Fase] A {config.name} pede {grupo.quantidade} {grupo.tipo.name} no andar " +
                                 $"{grupo.andar}, mas só couberam {cabem}.", config);
            }
        }

        private List<float> ListarVagas(int andar, float tamanho, float folgaDaParede)
        {
            var vagas = new List<float>();
            var origem = new Vector2(fase.transform.position.x, fase.AlturaDoAndar(andar) + AlturaDaMedida);
            RaycastHit2D esquerda = Physics2D.Raycast(origem, Vector2.left, AlcanceDaMedida, camadaParede);
            RaycastHit2D direita = Physics2D.Raycast(origem, Vector2.right, AlcanceDaMedida, camadaParede);
            if (!esquerda || !direita)
            {
                Debug.LogWarning($"[Fase] O andar {andar} não tem parede dos dois lados. Nenhum peixe nasce nele.", this);
                return vagas;
            }

            float inicio = esquerda.point.x + folgaDaParede;
            float espaco = direita.point.x - folgaDaParede - inicio;
            int quantidade = Mathf.FloorToInt(espaco / tamanho + 0.001f);
            float sobra = espaco - quantidade * tamanho;
            Vector3 posicaoDoMergulhador = mergulhador.transform.position;
            bool andarDoMergulhador = fase.AndarNaAltura(posicaoDoMergulhador.y) == andar;
            for (int i = 0; i < quantidade; i++)
            {
                float x = inicio + sobra * 0.5f + (i + 0.5f) * tamanho;
                if (!andarDoMergulhador || Mathf.Abs(x - posicaoDoMergulhador.x) >= config.DistanciaDoMergulhador)
                {
                    vagas.Add(x);
                }
            }
            return vagas;
        }

        private float Maior(Func<Peixe, float> medida)
        {
            float maior = 0f;
            foreach (ConfigFase.GrupoDePeixes grupo in config.Peixes)
            {
                if (grupo.tipo != null)
                {
                    maior = Mathf.Max(maior, medida(grupo.tipo));
                }
            }
            return maior;
        }
    }
}
