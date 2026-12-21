using DeepDiver.Coletaveis;
using DeepDiver.Combate;
using DeepDiver.Peixes;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Solta o que o peixe derrotado dá além da pérola de sempre, que é do próprio Peixe: a segunda pérola e o
    /// coração, com chances que crescem com o combo.
    /// </summary>
    // Depois do Combo (-10), para o peixe que acabou de morrer já estar somado, e antes da ProfundidadeDaPartida:
    // quando a cota pede o baú ou a descida, os drops do último peixe já estão na água.
    [DefaultExecutionOrder(-5)]
    [RequireComponent(typeof(Combo))]
    public class DropsDaFase : MonoBehaviour
    {
        [SerializeField] private ConfigDrops config;
        [SerializeField] private ConfigCombo configDoCombo;
        [SerializeField] private Fase fase;
        [SerializeField] private Vida vidaDoMergulhador;
        [SerializeField] private Perola perola;
        [SerializeField] private Coracao coracao;

        private Combo combo;

        /// <summary>Soma na chance de pérola dupla, até o teto da config: 0,6 é mais 60 pontos. 0 é sem melhoria.</summary>
        public float BonusDaDupla { get; set; }

        private void Awake()
        {
            combo = GetComponent<Combo>();
        }

        private void OnEnable() => fase.AoPeixeMorrer += Soltar;

        private void OnDisable() => fase.AoPeixeMorrer -= Soltar;

        private void Soltar(Peixe peixe)
        {
            DropsDoPeixe drops = SorteioDeDrops.Sortear(config.DoNivel(configDoCombo.Nivel(combo.Valor)), BonusDaDupla,
                config.TetoDaDupla, vidaDoMergulhador.EstaCheia, Random.value, Random.value);

            // A pérola de sempre sai no meio. O peixe nada longe o bastante da parede para os lados caberem.
            float chao = fase.AlturaDoAndar(peixe.Andar);
            Vector3 meio = peixe.transform.position;
            Vector3 lado = Vector3.right * config.DistanciaEntreDrops;
            if (drops.PerolaDupla)
            {
                Instantiate(perola, meio + lado, Quaternion.identity).Soltar(chao, fase.Perolas);
            }
            if (drops.PerolaDoCoracao)
            {
                Instantiate(perola, meio - lado, Quaternion.identity).Soltar(chao, fase.Perolas);
            }
            if (drops.Coracao)
            {
                Instantiate(coracao, meio - lado, Quaternion.identity).Soltar(chao, vidaDoMergulhador, fase.Perolas);
            }
        }
    }
}
