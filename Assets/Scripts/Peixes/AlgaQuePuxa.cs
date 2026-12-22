using System.Collections.Generic;
using DeepDiver.Cenario;
using DeepDiver.Jogador;
using UnityEngine;

namespace DeepDiver.Peixes
{
    /// <summary>
    /// Alga presa ao piso (DIVE-99). Não nada. Quando o mergulhador entra na área acima dela, ela dá o bote: puxa
    /// ele para o piso e o segura pelo TempoPreso da config, sem tirar vida. Depois de soltar, fica o TempoDeRecarga
    /// sem pegar ninguém. Um golpe no corpo (o colisor da raiz) a mata, como qualquer peixe.
    /// A raiz fica no piso: o desenho e o colisor do corpo ficam acima dela.
    /// </summary>
    public class AlgaQuePuxa : Peixe
    {
        private static readonly int Puxando = Animator.StringToHash("Puxando");

        [SerializeField] private ConfigAlgaQuePuxa configDaAlga;
        [SerializeField] private Animator animador;

        private bool segurando;
        private float livreEm;

        public override float VelocidadeMaxima => 0f;

        public override float SortearAltura(Fase fase, int andar, IReadOnlyList<float> ocupadas, float distancia)
        {
            return 0f;
        }

        protected override float LimitarAltura(Fase fase, int andar, float altura) => 0f;

        protected override float Nadar() => 0f;

        protected override void FixedUpdate()
        {
            base.FixedUpdate();
            if (segurando)
            {
                if (!Mergulhador.Preso)
                {
                    segurando = false;
                    livreEm = Time.time + configDaAlga.TempoDeRecarga;
                    animador.SetBool(Puxando, false);
                }
                return;
            }
            if (Time.time >= livreEm && MergulhadorNoAlcance()
                && Mergulhador.Prender(configDaAlga.TempoPreso, Corpo.position.x))
            {
                segurando = true;
                animador.SetBool(Puxando, true);
            }
        }

        // Área do piso para cima, centrada na alga. Ela é mais baixa que o andar, então só pega quem está nele:
        // não usa o AndarAtual, que na queda ainda é o andar de onde ele saiu.
        private bool MergulhadorNoAlcance()
        {
            Bounds corpo = Mergulhador.Limites;
            Vector2 pe = Corpo.position;
            float meia = configDaAlga.LarguraDoAlcance * 0.5f;
            return corpo.max.x > pe.x - meia && corpo.min.x < pe.x + meia
                   && corpo.min.y < pe.y + configDaAlga.AlturaDoAlcance && corpo.max.y > pe.y;
        }

        private void OnDrawGizmosSelected()
        {
            if (configDaAlga == null)
            {
                return;
            }
            Gizmos.color = segurando ? Color.red : Color.magenta;
            Vector3 centro = transform.position + new Vector3(0f, configDaAlga.AlturaDoAlcance * 0.5f, 0f);
            Gizmos.DrawWireCube(centro, new Vector3(configDaAlga.LarguraDoAlcance, configDaAlga.AlturaDoAlcance, 0f));
        }
    }
}
