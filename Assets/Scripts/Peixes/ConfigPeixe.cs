using System;
using UnityEngine;

namespace DeepDiver.Peixes
{
    [CreateAssetMenu(fileName = "ConfigPeixe", menuName = "DeepDiver/Config de peixe")]
    public class ConfigPeixe : ScriptableObject
    {
        [Tooltip("Velocidade do nado pelo andar, em unidades por segundo.")]
        [SerializeField, Min(0f)] private float velocidade = 1.5f;

        [Tooltip("Velocidade ao perseguir o mergulhador. Só o peixe agressivo usa.")]
        [SerializeField, Min(0f)] private float velocidadePerseguicao = 2f;

        [Tooltip("Só o agressivo usa. Persegue só com o centro do mergulhador até esta parte da altura dele acima " +
                 "ou abaixo do próprio centro: 0,5 = metade da altura, para cima e para baixo. A altura é lida do " +
                 "colisor do mergulhador durante o jogo.")]
        [SerializeField, Min(0f)] private float fatorDaAlturaNaPerseguicao = 0.5f;

        [Tooltip("Do centro até a ponta de cima ou de baixo do desenho, em unidades, no maior quadro (inclui a derrota). " +
                 "Mantém o desenho fora dos pisos.")]
        [SerializeField, Min(0f)] private float meiaAlturaDoDesenho = 0.6875f;

        [Tooltip("Quanto ele sobe e desce em volta da altura sorteada, em unidades.")]
        [SerializeField, Min(0f)] private float ondulacao = 0.125f;

        [Tooltip("Segundos de uma ondulação completa.")]
        [SerializeField, Min(0.5f)] private float tempoDaOndulacao = 2.5f;

        [Tooltip("Espaço que ele usa no andar 1, do chão para cima, em unidades. Esse andar não tem piso em cima: " +
                 "acima disso um pulo do chão não alcança o peixe. O limite da água fica a 5.")]
        [SerializeField, Min(1f)] private float espacoNoAndarDoTopo = 3.9f;

        [Tooltip("Alturas do centro, acima do chão, que ele nunca usa, já contando a ondulação: de X até Y. " +
                 "Com os dois iguais, usa todas.")]
        [SerializeField] private Vector2 faixaEvitada;

        [Tooltip("Distância entre o colisor e a parede em que ele vira, em unidades. Precisa cobrir a cauda, que passa do colisor.")]
        [SerializeField, Min(0.05f)] private float folgaDaParede = 0.45f;

        /// <summary>Dispara quando um valor muda no Inspector, inclusive com o jogo rodando.</summary>
        public event Action AoMudar;

        public float Velocidade => velocidade;
        public float VelocidadePerseguicao => velocidadePerseguicao;
        public float FatorDaAlturaNaPerseguicao => fatorDaAlturaNaPerseguicao;
        public float MeiaAlturaDoDesenho => meiaAlturaDoDesenho;
        public float Ondulacao => ondulacao;
        public float TempoDaOndulacao => tempoDaOndulacao;
        public float EspacoNoAndarDoTopo => espacoNoAndarDoTopo;
        public Vector2 FaixaEvitada => faixaEvitada;
        public float FolgaDaParede => folgaDaParede;

        private void OnValidate()
        {
            AoMudar?.Invoke();
        }
    }
}
