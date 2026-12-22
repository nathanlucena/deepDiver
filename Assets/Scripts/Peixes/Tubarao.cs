using System.Collections.Generic;
using DeepDiver.Cenario;
using DeepDiver.Combate;
using UnityEngine;

namespace DeepDiver.Peixes
{
    /// <summary>
    /// Tubarão que atravessa (DIVE-105). Entra pela borda (VemDeFora): o sorteio só dá o andar e a metade, de cima ou
    /// de baixo. Ao nascer, escolhe um lado, mostra o rosto na borda por TempoDeAviso e atravessa o andar de parede a
    /// parede em TempoDaPassagem, naquela altura. Na passagem, tira 1 coração do mergulhador se encostar, uma vez só,
    /// e tira do jogo os peixes do mesmo andar que encostam nele, sem contar para a cota, as pérolas ou o combo
    /// (Peixe.SerLevado: com a animação de derrota, sem pérola). A Vida fica sempre Imune: o golpe não faz nada. Do outro lado, sai do jogo do mesmo jeito.
    /// </summary>
    public class Tubarao : Peixe
    {
        [SerializeField] private ConfigTubarao configDoTubarao;

        [Tooltip("Filho com o rosto de aviso, fora do Visual. A âncora fica na borda de trás do desenho.")]
        [SerializeField] private SpriteRenderer rosto;

        [Tooltip("Camadas que ele fere ao encostar: a do mergulhador.")]
        [SerializeField] private LayerMask alvos;

        [Tooltip("Camadas dos peixes que ele tira do jogo ao passar.")]
        [SerializeField] private LayerMask presas;

        private readonly Collider2D[] encostados = new Collider2D[8];
        private readonly List<Peixe> pegos = new List<Peixe>();
        private ContactFilter2D filtroAlvos;
        private ContactFilter2D filtroPresas;
        private BoxCollider2D colisorDoCorpo;
        private Vida vida;
        private SpriteRenderer desenho;
        private float inicioDaPassagem;
        private float velocidade;
        private float chegada;
        private bool passando;
        private bool acertou;

        public override bool VemDeFora => true;

        public override float VelocidadeMaxima => velocidade;

        protected override void Awake()
        {
            base.Awake();
            vida = GetComponent<Vida>();
            colisorDoCorpo = GetComponent<BoxCollider2D>();
            desenho = transform.Find("Visual").GetComponent<SpriteRenderer>();
            filtroAlvos = new ContactFilter2D { useTriggers = false };
            filtroAlvos.SetLayerMask(alvos);
            // Os peixes têm colisor Trigger.
            filtroPresas = new ContactFilter2D { useTriggers = true };
            filtroPresas.SetLayerMask(presas);
        }

        /// <summary>O centro da metade de cima ou da de baixo do andar, sorteada.</summary>
        public override float SortearAltura(Fase fase, int andar, IReadOnlyList<float> ocupadas, float distancia)
        {
            return configDoTubarao.AlturaDoAndar * (Random.value < 0.5f ? 0.25f : 0.75f);
        }

        protected override float LimitarAltura(Fase fase, int andar, float altura) => altura;

        protected override float Nadar() => passando ? Sentido * velocidade : 0f;

        private void Start()
        {
            vida.Imune = true;
            if (!SorteioDeLugar.MedirParedes(Fase, Andar, CamadaParede, out Vector2 faces))
            {
                Sair();
                return;
            }
            int lado = Random.value < 0.5f ? 1 : -1;
            float meio = Alcance.x * 0.5f + configDoTubarao.FolgaForaDaTela;
            float saida = lado > 0 ? faces.x - meio : faces.y + meio;
            chegada = lado > 0 ? faces.y + meio : faces.x - meio;
            velocidade = Mathf.Abs(chegada - saida) / configDoTubarao.TempoDaPassagem;
            Vector3 lugar = new Vector3(saida, transform.position.y, 0f);
            transform.position = lugar;
            Corpo.position = lugar;
            Virar(lado);
            // Fora da parede, mas perto da borda da tela: só aparece quando começa a passar.
            desenho.enabled = false;

            // O rosto espia da parede de onde ele vem, olhando para dentro.
            rosto.transform.position = new Vector3(lado > 0 ? faces.x : faces.y, lugar.y, 0f);
            rosto.transform.localScale = new Vector3(lado, 1f, 1f);
            rosto.gameObject.SetActive(true);
            inicioDaPassagem = Time.time + configDoTubarao.TempoDeAviso;
        }

        protected override void FixedUpdate()
        {
            base.FixedUpdate();
            if (!passando)
            {
                if (Time.time >= inicioDaPassagem)
                {
                    passando = true;
                    rosto.gameObject.SetActive(false);
                    desenho.enabled = true;
                }
                return;
            }
            Bounds limites = colisorDoCorpo.bounds;
            Ferir(limites);
            Limpar(limites);
            if ((chegada - Corpo.position.x) * Sentido <= 0f)
            {
                Sair();
            }
        }

        protected override void AoRetirar()
        {
            rosto.gameObject.SetActive(false);
        }

        private void Ferir(Bounds limites)
        {
            if (acertou)
            {
                return;
            }
            int total = Physics2D.OverlapBox(limites.center, limites.size, 0f, filtroAlvos, encostados);
            for (int i = 0; i < total && !acertou; i++)
            {
                if (encostados[i].TryGetComponent(out Vida alvo))
                {
                    // Uma vez por passagem: se ele estava invulnerável, tenta de novo enquanto encosta.
                    acertou = alvo.ReceberDano(OrigemDoDano.Peixe);
                }
            }
        }

        private void Limpar(Bounds limites)
        {
            int total = Physics2D.OverlapBox(limites.center, limites.size, 0f, filtroPresas, encostados);
            pegos.Clear();
            for (int i = 0; i < total; i++)
            {
                // A parte que só dá dano, como o bico do espada, também leva o dono.
                Peixe peixe = encostados[i].GetComponentInParent<Peixe>();
                if (peixe != null && peixe != this && peixe.enabled && peixe.Andar == Andar && !pegos.Contains(peixe))
                {
                    pegos.Add(peixe);
                }
            }
            foreach (Peixe peixe in pegos)
            {
                peixe.SerLevado();
            }
        }
    }
}
