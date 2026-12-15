using DeepDiver.Combate;
using UnityEngine;

namespace DeepDiver.Jogador
{
    /// <summary>O que o corpo mostra. O número é o valor do parâmetro Movimento do Animator.</summary>
    public enum MovimentoAnimado
    {
        Parado = 0,
        Nadando = 1,
        Bracada = 2,
        Mergulho = 3,
        Morto = 4
    }

    /// <summary>
    /// Escuta o mergulhador, a vida e a arma e comanda o Animator. Só cuida do visual: nenhuma
    /// regra do jogo depende dele.
    /// </summary>
    [RequireComponent(typeof(Mergulhador), typeof(Vida))]
    public class AnimacaoMergulhador : MonoBehaviour
    {
        private static readonly int Movimento = Animator.StringToHash("Movimento");
        private static readonly int Ataque = Animator.StringToHash("Ataque");
        private static readonly int Dano = Animator.StringToHash("Dano");

        [SerializeField] private Animator animator;
        [SerializeField] private Arma arma;

        private Mergulhador mergulhador;
        private Vida vida;
        private MovimentoAnimado ultimoImpulso;
        private bool acertou;
        private bool levouDano;

        private void Awake()
        {
            mergulhador = GetComponent<Mergulhador>();
            vida = GetComponent<Vida>();
        }

        private void OnEnable()
        {
            mergulhador.AoDarBracada += MarcarBracada;
            mergulhador.AoMergulhar += MarcarMergulho;
            arma.AoAcertar += MarcarAcerto;
            vida.AoReceberDano += MarcarDano;
        }

        private void OnDisable()
        {
            mergulhador.AoDarBracada -= MarcarBracada;
            mergulhador.AoMergulhar -= MarcarMergulho;
            arma.AoAcertar -= MarcarAcerto;
            vida.AoReceberDano -= MarcarDano;
        }

        private void MarcarBracada() => ultimoImpulso = MovimentoAnimado.Bracada;
        private void MarcarMergulho() => ultimoImpulso = MovimentoAnimado.Mergulho;
        private void MarcarAcerto() => acertou = true;
        private void MarcarDano() => levouDano = true;

        private void Update()
        {
            MovimentoAnimado movimento = LerMovimento();
            animator.SetInteger(Movimento, (int)movimento);

            // O dano tem prioridade: não deixa o ataque começar junto nem interromper.
            if (movimento != MovimentoAnimado.Morto)
            {
                if (levouDano)
                {
                    animator.SetTrigger(Dano);
                }
                else if (acertou && animator.GetCurrentAnimatorStateInfo(0).shortNameHash != Dano)
                {
                    animator.SetTrigger(Ataque);
                }
            }
            levouDano = false;
            acertou = false;
        }

        // A braçada e o mergulho valem até ele voltar a se apoiar num chão.
        private MovimentoAnimado LerMovimento()
        {
            if (mergulhador.Estado == EstadoMergulhador.Morto)
            {
                return MovimentoAnimado.Morto;
            }
            if (mergulhador.Apoiado)
            {
                ultimoImpulso = MovimentoAnimado.Parado;
            }
            if (ultimoImpulso != MovimentoAnimado.Parado)
            {
                return ultimoImpulso;
            }
            return mergulhador.Estado == EstadoMergulhador.Nadando ? MovimentoAnimado.Nadando : MovimentoAnimado.Parado;
        }
    }
}
