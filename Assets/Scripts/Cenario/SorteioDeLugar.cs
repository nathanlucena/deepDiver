using System.Collections.Generic;
using DeepDiver.Jogador;
using DeepDiver.Peixes;
using UnityEngine;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Sorteia onde um peixe nasce e diz se o lugar é seguro: longe do mergulhador, fora do caminho
    /// dele entre dois andares e sem encostar em outro peixe.
    /// </summary>
    public class SorteioDeLugar
    {
        // Altura em que a distância entre as paredes é medida, acima do chão do andar.
        private const float AlturaDaMedida = 0.5f;
        private const float AlcanceDaMedida = 100f;

        // Posições sorteadas em cada andar antes de passar para o próximo.
        private const int TentativasPorAndar = 12;

        // Cobre o que os dois andam entre a checagem e o primeiro passo de física do peixe.
        private const float Margem = 0.1f;

        private readonly ConfigFase config;
        private readonly Fase fase;
        private readonly Mergulhador mergulhador;
        private readonly IReadOnlyList<Peixe> vivos;

        // Faces de dentro das paredes de cada andar: x = esquerda, y = direita. Iguais se faltar parede.
        private readonly Vector2[] paredes;
        private readonly float maiorSubida;
        private readonly List<float> alturasOcupadas = new List<float>();

        /// <param name="vivos">Lista dos peixes na água. É lida a cada sorteio, não copiada.</param>
        public SorteioDeLugar(ConfigFase config, Fase fase, Mergulhador mergulhador, LayerMask camadaParede,
            IReadOnlyList<Peixe> vivos)
        {
            this.config = config;
            this.fase = fase;
            this.mergulhador = mergulhador;
            this.vivos = vivos;
            paredes = new Vector2[fase.QuantidadeDeAndares];
            for (int andar = 1; andar <= paredes.Length; andar++)
            {
                MedirParedes(fase, andar, camadaParede, out paredes[andar - 1]);
                if (andar > 1)
                {
                    maiorSubida = Mathf.Max(maiorSubida, fase.AlturaDoAndar(andar - 1) - fase.AlturaDoAndar(andar));
                }
            }
        }

        /// <summary>Falso se o andar não existe ou não tem parede dos dois lados.</summary>
        public bool AndarServe(int andar)
        {
            return andar >= 1 && andar <= paredes.Length && paredes[andar - 1].y > paredes[andar - 1].x;
        }

        /// <summary>
        /// Procura um lugar para o tipo, em ordem sorteada de andar. Embaralha a lista de andares.
        /// </summary>
        /// <param name="espera">Segundos até o peixe aparecer. O lugar precisa continuar bom até lá.</param>
        /// <param name="longe">
        /// Em vez do primeiro lugar seguro, fica com o que o mergulhador mais demora a alcançar. Serve para
        /// quem nada atrás das bolhas não trocar o lugar sem parar.
        /// </param>
        public bool Sortear(Peixe tipo, int[] andares, float espera, bool longe, out LugarDeNascimento lugar)
        {
            lugar = default;
            float maiorDemora = float.NegativeInfinity;
            for (int i = 0; i < andares.Length; i++)
            {
                int outro = Random.Range(i, andares.Length);
                (andares[i], andares[outro]) = (andares[outro], andares[i]);
                int andar = andares[i];
                if (ListarAlturas(andar) >= config.MaximoPorAndar && !tipo.VemDeFora)
                {
                    continue;
                }

                float altura = tipo.SortearAltura(fase, andar, alturasOcupadas, config.DiferencaDeAltura);
                float y = fase.AlturaDoAndar(andar) + altura;
                if (tipo.VemDeFora)
                {
                    // Ele mesmo vai para a borda: daqui só valem o andar e a altura.
                    lugar = new LugarDeNascimento(tipo, andar, altura, new Vector2(0f, y));
                    return true;
                }
                float folga = tipo.Tamanho.x * 0.5f + tipo.FolgaDaParede;
                for (int j = 0; j < TentativasPorAndar; j++)
                {
                    float x = Random.Range(paredes[andar - 1].x + folga, paredes[andar - 1].y - folga);
                    var candidato = new LugarDeNascimento(tipo, andar, altura, new Vector2(x, y));
                    if (!EhSeguro(candidato, espera))
                    {
                        continue;
                    }
                    float demora = longe ? DemoraAteAlcancar(candidato) : 0f;
                    if (demora > maiorDemora)
                    {
                        maiorDemora = demora;
                        lugar = candidato;
                    }
                    if (!longe)
                    {
                        return true;
                    }
                }
            }
            return lugar.Tipo != null;
        }

        /// <param name="espera">
        /// Segundos até o peixe aparecer. Conta com o mergulhador seguindo no mesmo sentido e com os
        /// outros peixes indo para qualquer lado.
        /// </param>
        public bool EhSeguro(in LugarDeNascimento lugar, float espera)
        {
            return LongeDoMergulhador(lugar, espera) && LongeDosPeixes(lugar, espera);
        }

        private bool LongeDoMergulhador(in LugarDeNascimento lugar, float espera)
        {
            Bounds corpo = mergulhador.Limites;
            if (Mathf.Abs(lugar.Posicao.y - corpo.center.y) >= AlcanceVertical(lugar.Tipo, !mergulhador.Apoiado))
            {
                return true;
            }

            float agora = corpo.center.x;
            float depois = agora;
            if (mergulhador.Estado == EstadoMergulhador.Nadando)
            {
                Vector2 limites = paredes[lugar.Andar - 1];
                depois = Mathf.Clamp(agora + mergulhador.Sentido * mergulhador.VelocidadeNado * espera,
                    limites.x + corpo.extents.x, limites.y - corpo.extents.x);
            }
            float alcance = AlcanceHorizontal(lugar.Tipo);
            return lugar.Posicao.x <= Mathf.Min(agora, depois) - alcance
                   || lugar.Posicao.x >= Mathf.Max(agora, depois) + alcance;
        }

        // Segundos, no mínimo, para o lugar deixar de ser seguro com o mergulhador indo direto para ele.
        private float DemoraAteAlcancar(in LugarDeNascimento lugar)
        {
            Vector2 distancia = lugar.Posicao - (Vector2)mergulhador.Limites.center;
            float vertical = Mathf.Abs(distancia.y) - AlcanceVertical(lugar.Tipo, true);
            float horizontal = Mathf.Abs(distancia.x) - AlcanceHorizontal(lugar.Tipo);
            return Mathf.Max(vertical / mergulhador.VelocidadeVertical, horizontal / mergulhador.VelocidadeNado);
        }

        // De centro a centro. Entre dois andares, o caminho inteiro até o próximo chão fica livre.
        private float AlcanceVertical(Peixe tipo, bool entreAndares)
        {
            float alcance = mergulhador.VelocidadeVertical * config.TempoParaReagir;
            if (entreAndares)
            {
                alcance = Mathf.Max(alcance, maiorSubida);
            }
            return alcance + mergulhador.Limites.extents.y + tipo.Alcance.y * 0.5f + tipo.Ondulacao + Margem;
        }

        private float AlcanceHorizontal(Peixe tipo)
        {
            return (mergulhador.VelocidadeNado + tipo.VelocidadeMaxima) * config.TempoParaReagir
                   + mergulhador.Limites.extents.x + tipo.Alcance.x * 0.5f + Margem;
        }

        private bool LongeDosPeixes(in LugarDeNascimento lugar, float espera)
        {
            // Com as partes que só dão dano: um bico não pode nascer dentro de outro peixe.
            Vector2 tamanho = lugar.Tipo.Alcance;
            for (int i = 0; i < vivos.Count; i++)
            {
                Peixe outro = vivos[i];
                if (outro.Andar != lugar.Andar)
                {
                    continue;
                }
                Vector2 soma = (tamanho + outro.Alcance) * 0.5f;
                float vertical = soma.y + lugar.Tipo.Ondulacao + outro.Ondulacao + config.FolgaEntrePeixes;
                float horizontal = soma.x + outro.VelocidadeMaxima * espera + config.FolgaEntrePeixes;
                if (Mathf.Abs(outro.AlturaDeNado - lugar.Altura) < vertical
                    && Mathf.Abs(outro.transform.position.x - lugar.Posicao.x) < horizontal)
                {
                    return false;
                }
            }
            return true;
        }

        // Enche a lista de alturas ocupadas e devolve quantos peixes o andar tem.
        private int ListarAlturas(int andar)
        {
            alturasOcupadas.Clear();
            for (int i = 0; i < vivos.Count; i++)
            {
                if (vivos[i].Andar == andar)
                {
                    alturasOcupadas.Add(vivos[i].AlturaDeNado);
                }
            }
            return alturasOcupadas.Count;
        }

        /// <summary>
        /// Faces de dentro das paredes do andar, onde elas estão agora: x = esquerda, y = direita. Devolve falso,
        /// com as duas iguais, se faltar parede.
        /// </summary>
        public static bool MedirParedes(Fase fase, int andar, LayerMask camadaParede, out Vector2 faces)
        {
            var origem = new Vector2(fase.transform.position.x, fase.AlturaDoAndar(andar) + AlturaDaMedida);
            RaycastHit2D esquerda = Physics2D.Raycast(origem, Vector2.left, AlcanceDaMedida, camadaParede);
            RaycastHit2D direita = Physics2D.Raycast(origem, Vector2.right, AlcanceDaMedida, camadaParede);
            bool achou = esquerda && direita;
            faces = achou ? new Vector2(esquerda.point.x, direita.point.x) : Vector2.zero;
            return achou;
        }
    }
}
