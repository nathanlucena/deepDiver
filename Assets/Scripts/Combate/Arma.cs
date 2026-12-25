using System;
using UnityEngine;

namespace DeepDiver.Combate
{
    /// <summary>
    /// Arma sempre ativa na frente de quem a segura: atinge todo alvo que entrar na área, sem
    /// precisar de comando. Depois de um golpe que tira vida, recarrega e não atinge ninguém até
    /// terminar; o desenho da arma mostra a carga, da mão até a ponta. Fica num filho do mergulhador,
    /// na camada Ataque: para trocar de arma, troque a ConfigArma ou este objeto. Para guardá-la,
    /// desligue o componente.
    /// </summary>
    public class Arma : MonoBehaviour
    {
        [SerializeField] private ConfigArma config;

        [Tooltip("Corpo de quem segura a arma. A área do golpe acompanha a posição dele.")]
        [SerializeField] private Rigidbody2D portador;

        [Tooltip("Desenho da arma na mão de quem a segura (o DesenhoDaFaca). Mostra a recarga. Vazio, a recarga " +
                 "vale do mesmo jeito, mas não aparece.")]
        [SerializeField] private SpriteRenderer desenhoDaArma;

        [Header("Depuração")]
        [Tooltip("Mostra a área do golpe, que é maior que o desenho da arma.")]
        [SerializeField] private bool mostrarGolpe;
        [SerializeField] private SpriteRenderer desenhoDoGolpe;

        /// <summary>Dispara quando o golpe tira vida de alguém, uma vez por passo mesmo com vários alvos.</summary>
        public event Action AoAcertar;

        private readonly Collider2D[] alcancados = new Collider2D[16];
        private readonly Recarga recarga = new Recarga();
        private ContactFilter2D alvos;
        private PreenchimentoDaArma preenchimento;
        private int sentido = 1;
        private float multiplicadorDaRecarga = 1f;

        /// <summary>
        /// Multiplica o tempo de recarga da ConfigArma: abaixo de 1 recarrega mais rápido. Para cartas e armas
        /// da loja. Vale a partir do próximo golpe.
        /// </summary>
        public float MultiplicadorDaRecarga
        {
            get => multiplicadorDaRecarga;
            set => multiplicadorDaRecarga = Mathf.Max(0f, value);
        }

        /// <summary>Segundos de recarga depois de cada golpe, já com o multiplicador.</summary>
        public float TempoDeRecarga => config.TempoDeRecarga * multiplicadorDaRecarga;

        /// <summary>Verdadeiro quando a arma pode golpear de novo.</summary>
        public bool Pronta => recarga.Pronta(Time.time);

        private void Awake()
        {
            // Quem leva o golpe sai da matriz de colisão da camada deste objeto (Ataque).
            alvos = new ContactFilter2D { useTriggers = true };
            alvos.SetLayerMask(Physics2D.GetLayerCollisionMask(gameObject.layer));
            Desenhar();
        }

        private void Desenhar()
        {
            preenchimento?.Desfazer();
            preenchimento = null;
            if (desenhoDaArma == null || config.Desenho == null)
            {
                Debug.LogWarning("[Arma] Sem o Desenho Da Arma ou sem o desenho na ConfigArma: a arma não muda na mão " +
                                 "e a recarga não aparece.", this);
                return;
            }
            desenhoDaArma.sprite = config.Desenho;
            preenchimento = new PreenchimentoDaArma(desenhoDaArma, config.CorDescarregada, config.InicioDaCarga);
        }

        private void OnDestroy() => preenchimento?.Desfazer();

        private void OnDisable()
        {
            desenhoDoGolpe.enabled = false;
            preenchimento?.Mostrar(1f, true);
        }

        private void Update()
        {
            desenhoDoGolpe.enabled = mostrarGolpe;
            desenhoDoGolpe.transform.localPosition = config.CentroDoGolpe(sentido);
            desenhoDoGolpe.transform.localScale = config.TamanhoDoGolpe;
        }

        // Depois da Vida, que pisca o desenho no Update. A arma só aparece cheia quando o último passo
        // da física já a encontrou pronta: assim ela nunca parece cheia antes de poder golpear.
        private void LateUpdate()
        {
            preenchimento?.Mostrar(recarga.Progresso(Time.time), recarga.Pronta(Time.fixedTime));
        }

        // Consulta a área a cada passo, em vez de usar um colisor Trigger: assim quem já estava
        // dentro também é atingido, e a arma não entra nas checagens de parede do mergulhador.
        // Recarregando, não consulta: quem entra na área nesse tempo não leva dano.
        private void FixedUpdate()
        {
            if (!recarga.Pronta(Time.time))
            {
                return;
            }
            Vector2 centro = portador.position + config.CentroDoGolpe(sentido);
            int total = Physics2D.OverlapBox(centro, config.TamanhoDoGolpe, 0f, alvos, alcancados);
            bool acertou = false;
            for (int i = 0; i < total; i++)
            {
                // Quem tem mais de 1 de vida só leva outro golpe no fim da invulnerabilidade.
                if (alcancados[i].TryGetComponent(out Vida vida))
                {
                    acertou |= vida.ReceberDano(OrigemDoDano.Arma, config.Dano);
                }
            }
            // Vários alvos no mesmo passo são um golpe só: todos levam dano e a recarga começa uma vez.
            if (acertou)
            {
                recarga.Comecar(Time.time, TempoDeRecarga);
                AoAcertar?.Invoke();
            }
        }

        /// <summary>Troca a arma: golpe, dano, recarga e o desenho na mão. Uma recarga em andamento termina como estava.</summary>
        public void Trocar(ConfigArma nova)
        {
            config = nova;
            Desenhar();
        }

        /// <summary>Passa a arma para o lado dado: 1 = direita, -1 = esquerda.</summary>
        public void Virar(int lado)
        {
            sentido = lado;
        }

        private void OnDrawGizmosSelected()
        {
            if (config == null)
            {
                return;
            }
            Gizmos.color = Color.red;
            Gizmos.DrawWireCube(transform.position + (Vector3)config.CentroDoGolpe(sentido), config.TamanhoDoGolpe);
        }
    }
}
