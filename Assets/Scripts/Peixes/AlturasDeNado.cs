using System.Collections.Generic;
using UnityEngine;

namespace DeepDiver.Peixes
{
    /// <summary>
    /// Alturas em que o centro de um peixe pode ficar num andar, medidas do chão. Já descontam o
    /// tamanho do desenho, a ondulação e a faixa que o tipo evita.
    /// </summary>
    public class AlturasDeNado
    {
        // Cada tentativa de sorteio aceita peixes mais próximos, até caber.
        private const int Tentativas = 12;
        private const float ReducaoPorTentativa = 0.75f;

        private readonly List<Vector2> livres = new List<Vector2>();

        /// <param name="espaco">Do chão até o piso de cima, em unidades.</param>
        public AlturasDeNado(ConfigPeixe config, float espaco)
        {
            float margem = config.MeiaAlturaDoDesenho + config.Ondulacao;
            var inteira = new Vector2(margem, Mathf.Max(margem, espaco - margem));
            livres.Add(inteira);
            Vector2 evitada = config.FaixaEvitada;
            if (evitada.y > evitada.x)
            {
                Tirar(livres, evitada.x - config.Ondulacao, evitada.y + config.Ondulacao);
            }
            if (livres.Count == 0)
            {
                // A faixa evitada cobre o andar inteiro: não há como respeitá-la.
                livres.Add(inteira);
            }
        }

        /// <summary>
        /// Sorteia uma altura longe das ocupadas. Se não houver lugar com a distância pedida, aceita menos.
        /// </summary>
        public float Sortear(IReadOnlyList<float> ocupadas, float distancia)
        {
            var sobra = new List<Vector2>();
            for (int i = 0; i < Tentativas; i++)
            {
                sobra.Clear();
                sobra.AddRange(livres);
                foreach (float ocupada in ocupadas)
                {
                    Tirar(sobra, ocupada - distancia, ocupada + distancia);
                }
                if (sobra.Count > 0)
                {
                    return SortearEm(sobra);
                }
                distancia *= ReducaoPorTentativa;
            }
            return SortearEm(livres);
        }

        /// <summary>A altura permitida mais próxima. Serve para quando a config muda com o jogo rodando.</summary>
        public float Limitar(float altura)
        {
            float melhor = livres[0].x;
            foreach (Vector2 trecho in livres)
            {
                float candidata = Mathf.Clamp(altura, trecho.x, trecho.y);
                if (Mathf.Abs(candidata - altura) < Mathf.Abs(melhor - altura))
                {
                    melhor = candidata;
                }
            }
            return melhor;
        }

        // Todo ponto tem a mesma chance, seja qual for o trecho.
        private static float SortearEm(List<Vector2> trechos)
        {
            float total = 0f;
            foreach (Vector2 trecho in trechos)
            {
                total += trecho.y - trecho.x;
            }
            float sorteado = Random.value * total;
            foreach (Vector2 trecho in trechos)
            {
                float tamanho = trecho.y - trecho.x;
                if (sorteado <= tamanho)
                {
                    return trecho.x + sorteado;
                }
                sorteado -= tamanho;
            }
            return trechos[trechos.Count - 1].y;
        }

        // Tira o intervalo de cada trecho. Pode dividir um trecho em dois.
        private static void Tirar(List<Vector2> trechos, float de, float ate)
        {
            for (int i = trechos.Count - 1; i >= 0; i--)
            {
                Vector2 trecho = trechos[i];
                if (ate <= trecho.x || de >= trecho.y)
                {
                    continue;
                }
                trechos.RemoveAt(i);
                if (ate < trecho.y)
                {
                    trechos.Insert(i, new Vector2(ate, trecho.y));
                }
                if (de > trecho.x)
                {
                    trechos.Insert(i, new Vector2(trecho.x, de));
                }
            }
        }
    }
}
