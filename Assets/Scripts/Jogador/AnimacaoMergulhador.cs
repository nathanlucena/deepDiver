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
        private static readonly int Bracada = Animator.StringToHash("Bracada");

        [SerializeField] private Animator animator;
        [SerializeField] private Arma arma;

        private Mergulhador mergulhador;
        private Vida vida;
        private MovimentoAnimado ultimoImpulso;
        private bool deuBracada;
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

        private void MarcarBracada()
        {
            ultimoImpulso = MovimentoAnimado.Bracada;
            deuBracada = true;
        }

        private void MarcarMergulho() => ultimoImpulso = MovimentoAnimado.Mergulho;
        private void MarcarAcerto() => acertou = true;
        private void MarcarDano() => levouDano = true;

        private void Update()
        {
            MovimentoAnimado movimento = LerMovimento();
            animator.SetInteger(Movimento, (int)movimento);

            // O dano tem prioridade: não deixa o ataque começar junto nem interromper. Um ataque ainda
            // não consumido é esquecido, para a estocada não tocar depois, sem peixe na frente.
            if (movimento == MovimentoAnimado.Morto)
            {
                animator.ResetTrigger(Ataque);
                animator.ResetTrigger(Dano);
            }
            else if (levouDano)
            {
                animator.ResetTrigger(Ataque);
                TocarDano();
            }
            else if (acertou)
            {
                TocarAtaque();
            }
            // Caindo depois de uma braçada, a outra encontra a animação já no fim: recomeça.
            if (deuBracada && movimento == MovimentoAnimado.Bracada
                && animator.GetCurrentAnimatorStateInfo(0).shortNameHash == Bracada)
            {
                animator.Play(Bracada, 0, 0f);
            }
            deuBracada = false;
            levouDano = false;
            acertou = false;
        }

        private void TocarDano()
        {
            bool noDano = animator.GetCurrentAnimatorStateInfo(0).shortNameHash == Dano;
            bool entrando = animator.IsInTransition(0) && animator.GetNextAnimatorStateInfo(0).shortNameHash == Dano;
            if (noDano || entrando)
            {
                // Sem transição do dano para ele mesmo, o gatilho ficaria guardado e tocaria de novo no fim.
                animator.ResetTrigger(Dano);
                animator.Play(Dano, 0, 0f);
            }
            else
            {
                animator.SetTrigger(Dano);
            }
        }

        private void TocarAtaque()
        {
            int atual = animator.GetCurrentAnimatorStateInfo(0).shortNameHash;
            if (atual == Ataque)
            {
                // Sem transição do ataque para ele mesmo, o gatilho ficaria guardado até o fim: recomeça na hora.
                animator.Play(Ataque, 0, 0f);
            }
            else if (atual != Dano)
            {
                animator.SetTrigger(Ataque);
            }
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
