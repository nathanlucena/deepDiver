using UnityEngine;

namespace DeepDiver.Cenario
{
    [CreateAssetMenu(fileName = "ConfigRespiracao", menuName = "DeepDiver/Config da respiração")]
    public class ConfigRespiracao : ScriptableObject
    {
        [Header("Barra")]
        [Tooltip("Oxigênio da barra cheia, sem nenhuma melhoria.")]
        [SerializeField, Min(1f)] private float barraMaxima = 100f;

        [Tooltip("Oxigênio gasto por segundo no primeiro ciclo de profundidades.")]
        [SerializeField, Min(0f)] private float gastoPorSegundo = 3f;

        [Tooltip("Quanto o gasto cresce a cada ciclo, em parte do gasto do primeiro: 0,05 é 5%. A soma é " +
                 "simples: 5%, 10%, 15%. Quantas profundidades há num ciclo vem da ConfigFase.")]
        [SerializeField, Min(0f)] private float aumentoPorCiclo = 0.05f;

        [Tooltip("O gasto por segundo nunca passa disto com o aumento dos ciclos.")]
        [SerializeField, Min(0f)] private float tetoDoGasto = 4.5f;

        [Tooltip("Com a barra vazia, perde 1 coração a cada tantos segundos, até recuperar oxigênio.")]
        [SerializeField, Min(0.1f)] private float intervaloDoDano = 4f;

        [Tooltip("Parte da barra máxima devolvida ao cumprir a cota de um andar.")]
        [SerializeField, Range(0f, 1f)] private float devolucaoPorAndar = 0.2f;

        [Header("Bolhas grandes")]
        [Tooltip("Parte do gasto que as bolhas repõem, se todas forem pegas. Abaixo de 1, a barra cai aos poucos.")]
        [SerializeField, Range(0f, 1f)] private float fatorDeReposicao = 0.85f;

        [Tooltip("Parte da barra máxima que cada bolha repõe.")]
        [SerializeField, Range(0f, 1f)] private float valorDaBolha = 0.2f;

        [Tooltip("Segundos a mais ou a menos, no máximo, no intervalo entre duas bolhas.")]
        [SerializeField, Min(0f)] private float variacaoDoIntervalo = 2.5f;

        [Tooltip("Máximo de bolhas ao mesmo tempo na tela. Com todas na água, a próxima espera uma ser pega ou estourar.")]
        [SerializeField, Min(1)] private int maximoNaTela = 2;

        [Tooltip("Com a barra abaixo desta parte da máxima, a próxima bolha vem de socorro, a barra do HUD " +
                 "fica vermelha e o mergulhador fica azul. O risco da barra é um desenho fixo em 25%.")]
        [SerializeField, Range(0f, 1f)] private float limiteDoSocorro = 0.25f;

        [Tooltip("Segundos, no máximo, até a bolha de socorro aparecer.")]
        [SerializeField, Min(0f)] private float socorroMaximo = 4f;

        [Tooltip("Velocidade com que a bolha sobe, em unidades por segundo.")]
        [SerializeField, Min(0.01f)] private float velocidadeDaBolha = 0.3f;

        [Tooltip("Segundos, no máximo, da bolha na água. Ela estoura antes se chegar perto do piso de cima.")]
        [SerializeField, Min(0.1f)] private float tempoDaBolha = 8f;

        [Tooltip("Segundos que o desenho leva para aparecer. Ela já pode ser pega enquanto isso.")]
        [SerializeField, Min(0.01f)] private float tempoParaSurgirDaBolha = 0.3f;

        public float BarraMaxima => barraMaxima;
        public float IntervaloDoDano => intervaloDoDano;
        public float DevolucaoPorAndar => devolucaoPorAndar;
        public float FatorDeReposicao => fatorDeReposicao;
        public float ValorDaBolha => valorDaBolha;
        public float VariacaoDoIntervalo => variacaoDoIntervalo;
        public int MaximoNaTela => maximoNaTela;
        public float LimiteDoSocorro => limiteDoSocorro;
        public float SocorroMaximo => socorroMaximo;
        public float VelocidadeDaBolha => velocidadeDaBolha;
        public float TempoDaBolha => tempoDaBolha;
        public float TempoParaSurgirDaBolha => tempoParaSurgirDaBolha;

        /// <summary>Oxigênio gasto por segundo no ciclo dado (a partir de 0), sem nenhuma melhoria.</summary>
        public float GastoDoCiclo(int ciclo) => Oxigenio.Gasto(gastoPorSegundo, aumentoPorCiclo, ciclo, tetoDoGasto);

        /// <summary>
        /// Segundos, em média, entre duas bolhas no ciclo dado. Usa a barra e o gasto sem melhorias: uma barra
        /// maior não deixa as bolhas mais raras, e gastar menos também não. A melhoria fica inteira com o jogador.
        /// </summary>
        public float IntervaloDasBolhas(int ciclo)
        {
            return RitmoDasBolhas.Media(valorDaBolha * barraMaxima, GastoDoCiclo(ciclo), fatorDeReposicao);
        }
    }
}
