using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Peixes
{
    /// <summary>
    /// Patrulha como o passivo e, com o mergulhador no mesmo andar e mais ou menos na mesma altura,
    /// nada na direção dele. Se o mergulhador sai dessa faixa, volta à patrulha.
    /// O dano fica no componente DanoAoEncostar. Perseguindo, o desenho abre a boca.
    /// </summary>
    public class PeixeAgressivo : Peixe
    {
        // Distância em que ele já está em cima do mergulhador. Sem ela, viraria a cada passo.
        private const float FolgaDeAlinhamento = 0.1f;

        // Só para o desenho da faixa de altura no Editor.
        private const float LarguraDoGizmo = 6f;

        private static readonly int EstadoNadando = Animator.StringToHash("Nadando");
        private static readonly int EstadoPerseguindo = Animator.StringToHash("Perseguindo");

        [SerializeField] private Animator animador;

        [Tooltip("Segundos com a boca ainda aberta depois que o mergulhador sai da faixa de altura, para ela não piscar " +
                 "no limite. É só o desenho: o nado muda na hora.")]
        [SerializeField, Min(0f)] private float tempoDeBocaAberta = 0.25f;

        private float fimDaBocaAberta;

        public override float VelocidadeMaxima => Mathf.Max(Config.Velocidade, Config.VelocidadePerseguicao);

        protected override float Nadar()
        {
            bool temAlvo = Mergulhador.AndarAtual == Andar && Mergulhador.Estado != EstadoMergulhador.Morto;
            bool persegue = temAlvo && NaAlturaDoMergulhador();
            if (persegue)
            {
                fimDaBocaAberta = Time.time + tempoDeBocaAberta;
            }
            // Morto ou em outro andar, a boca fecha na hora: só o limite da faixa de altura oscila.
            AbrirBoca(persegue || (temAlvo && Time.time < fimDaBocaAberta));
            if (!persegue)
            {
                return base.Nadar();
            }

            float distancia = Mergulhador.transform.position.x - Corpo.position.x;
            if (Mathf.Abs(distancia) <= FolgaDeAlinhamento)
            {
                return 0f;
            }

            int lado = distancia > 0f ? 1 : -1;
            if (lado != Sentido)
            {
                Virar(lado);
            }
            return TemParede(lado) ? 0f : lado * Config.VelocidadePerseguicao;
        }

        protected override void AoRetirar()
        {
            // A descida o retira com o jogo parado: o desenho troca já, sem esperar o Animator andar.
            AbrirBoca(false);
            animador.Update(0f);
        }

        // Os dois ciclos têm os mesmos quadros por segundo e a mesma fase: o outro continua do ponto em que este está.
        // O estado vem do Animator, e não de um campo, para não discordar dele quando o peixe é desligado e religado.
        private void AbrirBoca(bool aberta)
        {
            AnimatorStateInfo atual = animador.GetCurrentAnimatorStateInfo(0);
            if (aberta != (atual.shortNameHash == EstadoPerseguindo))
            {
                animador.Play(aberta ? EstadoPerseguindo : EstadoNadando, 0, Mathf.Repeat(atual.normalizedTime, 1f));
            }
        }

        /// <summary>Quanto o centro do mergulhador pode estar acima ou abaixo do centro do peixe, em unidades.</summary>
        private float ToleranciaDeAltura => Config.FatorDaAlturaNaPerseguicao * Mergulhador.Limites.size.y;

        // Compara os centros: o do peixe é o do corpo, e o do mergulhador, o do colisor.
        private bool NaAlturaDoMergulhador()
        {
            return Mathf.Abs(Mergulhador.Limites.center.y - Corpo.position.y) < ToleranciaDeAltura;
        }

        // A faixa só existe com o jogo rodando: a altura vem do mergulhador da fase. Amarela, ele persegue
        // quando o centro do mergulhador está dentro; cinza, está fora.
        private void OnDrawGizmosSelected()
        {
            if (!Application.isPlaying || Mergulhador == null)
            {
                return;
            }
            float tolerancia = ToleranciaDeAltura;
            Gizmos.color = NaAlturaDoMergulhador() ? Color.yellow : Color.gray;
            Gizmos.DrawWireCube(Corpo.position, new Vector3(LarguraDoGizmo, 2f * tolerancia, 0f));
            Gizmos.DrawWireSphere(Mergulhador.Limites.center, 0.1f);
        }
    }
}
