using System.Collections;
using System.Collections.Generic;
using DeepDiver.Coletaveis;
using DeepDiver.Jogador;
using DeepDiver.Peixes;
using DeepDiver.Tela;
using UnityEngine;
using UnityEngine.Tilemaps;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Descida infinita. A cada cota cumprida, com o mergulhador de pé num chão, o jogo para e a câmera desce um
    /// andar no relógio de verdade: o andar do topo sai por cima, sumindo, e um andar novo entra pelo fundo,
    /// montado com as peças do andar 4 (chão, algas, coral e o fundo vivo). A tela continua com 4 andares.
    /// Quem está no mundo (mergulhador, peixes, pérolas, corações, bolhas de oxigênio, navio) não se mexe: a câmera é que desce, e o andar de
    /// cada um passa a ser a posição de cima. Só o mergulhador do andar do topo é levado para baixo, junto com
    /// a câmera, até o novo andar do topo. As paredes são iguais em toda a altura: elas descem um andar no fim,
    /// com a cor de cada linha trocada pela de baixo, e ninguém vê a troca. Os andares que saem são apagados.
    /// </summary>
    public class DescidaDosAndares : MonoBehaviour
    {
        private enum Estado
        {
            Parada,
            Descendo
        }

        private struct Enfeite
        {
            public Vector3Int celula;
            public TileBase tile;
            public Color cor;
            public Matrix4x4 matriz;
        }

        // Um andar do cenário: o chão (com o colisor) e as peças do fundo vivo.
        private class Andar
        {
            public Tilemap chao;
            public Transform fundo;
        }

        [SerializeField] private GerenciadorDaFase gerenciador;
        [SerializeField] private ProfundidadeDaPartida profundidade;
        [SerializeField] private ConfigFase config;
        [SerializeField] private Fase fase;
        [SerializeField] private PosicionadorDePeixes peixes;
        [SerializeField] private Mergulhador mergulhador;
        [SerializeField] private CameraVerticalFixa cameraDaFase;

        [Header("Cenário")]
        [Tooltip("O chão de cada andar, do topo para o fundo (Grade/Chao_Andar_1 a 4). O do fundo é o molde dos novos.")]
        [SerializeField] private Tilemap[] chaos;

        [Tooltip("Algas e corais dos andares (Grade/Enfeites).")]
        [SerializeField] private Tilemap enfeites;

        [Tooltip("As paredes (Paredes/Parede_Esquerda e Parede_Direita).")]
        [SerializeField] private Tilemap[] paredes;

        [Tooltip("O fundo vivo (Fase/Fundo). Cada peça vai com o andar em cujo espaço ela está.")]
        [SerializeField] private Transform fundo;

        [Tooltip("O que fica no mesmo lugar da tela e desce com a câmera: a rocha embaixo da fase (Fundo/Base) e " +
                 "o limite de cima da água (Superficie).")]
        [SerializeField] private Transform[] presosATela;

        [Tooltip("O tom do topo (Fundo/Acima), preso à tela e atrás dos cenários. Ele cobre o que o andar 1 tem a " +
                 "mais que os outros, onde o cenário de 4 unidades que sobe para o topo não chega. Vai também em " +
                 "Presos A Tela.")]
        [SerializeField] private SpriteRenderer topo;

        [Tooltip("A água do alto de cada cenário, do andar 1 ao 4. O último vale para os andares novos. Na descida, " +
                 "o tom do topo passa para a cor do cenário que sobe para o andar 1.")]
        [SerializeField] private Color[] aguaDosCenarios = System.Array.Empty<Color>();

        private readonly List<Andar> andares = new List<Andar>();
        private readonly List<Enfeite> moldeDosEnfeites = new List<Enfeite>();
        private readonly List<Peixe> retirados = new List<Peixe>();
        private readonly List<BolhaDeOxigenio> bolhasRetiradas = new List<BolhaDeOxigenio>();
        private readonly List<SpriteRenderer> sumindo = new List<SpriteRenderer>();
        private readonly List<Color> coresDeQuemSome = new List<Color>();
        private readonly List<Enfeite> enfeitesQueSomem = new List<Enfeite>();
        private Tilemap moldeDoChao;
        private Tilemap chaoSaindo;
        private Transform moldeDoFundo;
        private Vector3[] lugaresPresos;
        private Estado estado = Estado.Parada;
        private int pendentes;

        private void OnEnable() => profundidade.AoCumprirCota += PedirDescida;

        private void OnDisable() => profundidade.AoCumprirCota -= PedirDescida;

        private void Start()
        {
            lugaresPresos = new Vector3[presosATela.Length];
            for (int i = 0; i < presosATela.Length; i++)
            {
                lugaresPresos[i] = presosATela[i].position;
            }
            if (topo == null || aguaDosCenarios.Length == 0)
            {
                Debug.LogWarning("[Fase] A descida está sem o tom do topo: rode DeepDiver > Cena > Ligar " +
                                 "profundidade e descida.", this);
            }
            SepararOFundo();
            GuardarMoldes();
            foreach (Tilemap parede in paredes)
            {
                EstenderParaBaixo(parede);
            }
        }

        // Com a descida pedida, ou o baú na tela, não nasce peixe: eles esperam a descida e o baú.
        private void FixedUpdate() => AcertarPeixes();

        // A descida começa aqui, e não no FixedUpdate: no meio do passo de física, os FixedUpdate que ainda
        // faltavam (dano, arma) rodariam já no Descendo, e uma morte ou uma cota ali se perderia. No Update os
        // passos do quadro já rodaram, e o próximo só vem com o jogo de volta ao Jogando. A pausa espera junto.
        private void Update()
        {
            if (estado == Estado.Parada && pendentes > 0 && gerenciador.Estado == EstadoDaFase.Jogando
                && !gerenciador.Pausada && mergulhador.PodeDescer)
            {
                StartCoroutine(Descer());
            }
        }

        private void AcertarPeixes()
        {
            peixes.Suspenso = pendentes > 0 || estado == Estado.Descendo
                              || gerenciador.Estado == EstadoDaFase.RumoAoBau;
        }

        // Na hora da cota, ainda dentro do passo de física: nenhum peixe nasce entre o pedido e a descida.
        private void PedirDescida(int cumprida)
        {
            pendentes++;
            AcertarPeixes();
        }

        // Cada peça do fundo vai para o grupo do andar dela, para o andar inteiro sair e entrar de uma vez.
        private void SepararOFundo()
        {
            var pecas = new List<Transform>();
            foreach (Transform peca in fundo)
            {
                if (System.Array.IndexOf(presosATela, peca) < 0)
                {
                    pecas.Add(peca);
                }
            }
            for (int andar = 1; andar <= fase.QuantidadeDeAndares; andar++)
            {
                var grupo = new GameObject($"Andar_{andar}").transform;
                grupo.SetParent(fundo, false);
                andares.Add(new Andar { chao = chaos[andar - 1], fundo = grupo });
            }
            foreach (Transform peca in pecas)
            {
                float altura = peca.TryGetComponent(out SpriteRenderer desenho) ? desenho.bounds.center.y : peca.position.y;
                peca.SetParent(andares[fase.AndarDoEspaco(altura) - 1].fundo, true);
            }
        }

        // O andar do fundo, como está no começo, é o molde de todo andar novo.
        private void GuardarMoldes()
        {
            Andar ultimo = andares[andares.Count - 1];
            moldeDoChao = Instantiate(ultimo.chao, ultimo.chao.transform.parent);
            moldeDoChao.gameObject.SetActive(false);
            moldeDoChao.name = "Molde_Chao";
            moldeDoFundo = Instantiate(ultimo.fundo, fundo);
            moldeDoFundo.gameObject.SetActive(false);
            moldeDoFundo.name = "Molde_Andar";

            foreach (Vector3Int celula in enfeites.cellBounds.allPositionsWithin)
            {
                if (enfeites.HasTile(celula)
                    && fase.AndarDoEspaco(enfeites.GetCellCenterWorld(celula).y) == fase.QuantidadeDeAndares)
                {
                    moldeDosEnfeites.Add(LerEnfeite(celula));
                }
            }
        }

        // A parede termina no chão do fundo. Durante a descida aparece um andar a mais embaixo dela.
        private void EstenderParaBaixo(Tilemap parede)
        {
            int linhas = LinhasPorAndar(parede);
            BoundsInt limites = parede.cellBounds;
            for (int x = limites.xMin; x < limites.xMax; x++)
            {
                var deBaixo = new Vector3Int(x, limites.yMin, 0);
                if (!parede.HasTile(deBaixo))
                {
                    continue;
                }
                for (int y = limites.yMin - linhas; y < limites.yMin; y++)
                {
                    var celula = new Vector3Int(x, y, 0);
                    parede.SetTile(celula, parede.GetTile(deBaixo));
                    parede.SetColor(celula, parede.GetColor(deBaixo));
                }
            }
        }

        private IEnumerator Descer()
        {
            if (!gerenciador.ComecarDescida())
            {
                yield break;
            }
            pendentes--;
            estado = Estado.Descendo;
            float distancia = fase.DistanciaEntreAndares;
            float inicio = cameraDaFase.Descida;
            float inicioNoPixel = cameraDaFase.DescidaNoPixel;

            // Tudo o que depende do andar de cada um é decidido antes de o andar 1 mudar.
            Andar saindo = andares[0];
            PrepararSaida(saindo);
            retirados.Clear();
            peixes.SubirUmAndar(retirados);
            foreach (Peixe peixe in retirados)
            {
                SomarQuemSome(peixe.transform);
            }
            RetirarBolhasDoTopo();
            RecolherColetaveisDoTopo();
            bool levado = !mergulhador.SubirComOAndar();

            andares[andares.Count - 1].chao.gameObject.AddComponent<PlataformaAndar>();
            Andar novo = CriarAndar(fase.Descidas + 1);
            andares.RemoveAt(0);
            andares.Add(novo);
            fase.SubirUmAndar();
            Color topoAntes = topo != null ? topo.color : default;
            Color topoDepois = AguaDoAndar(fase.Descidas + 1, topoAntes);

            float levadoAteAgora = 0f;
            for (float tempo = 0f; tempo < config.DuracaoDaDescida;)
            {
                yield return null;
                if (!gerenciador.Pausada)
                {
                    tempo += Time.unscaledDeltaTime;
                }
                float parte = Mathf.Clamp01(tempo / config.DuracaoDaDescida);
                cameraDaFase.Descida = inicio + distancia * Mathf.SmoothStep(0f, 1f, parte);
                float naTela = cameraDaFase.DescidaNoPixel;
                for (int i = 0; i < presosATela.Length; i++)
                {
                    presosATela[i].position = lugaresPresos[i] + Vector3.down * naTela;
                }
                if (levado)
                {
                    float alvo = inicioNoPixel - naTela;
                    mergulhador.Levar(alvo - levadoAteAgora);
                    levadoAteAgora = alvo;
                }
                Sumir(1f - parte);
                if (topo != null)
                {
                    topo.color = Color.Lerp(topoAntes, topoDepois, parte);
                }
            }

            TerminarSaida(saindo);
            foreach (Tilemap parede in paredes)
            {
                DescerParede(parede, distancia);
            }
            if (levado)
            {
                mergulhador.Soltar();
            }
            estado = Estado.Parada;
            // Se ele morreu no meio, a fase já está Perdida e o TerminarDescida não a devolve ao Jogando: a
            // descida só termina de montar o cenário. O Proteger não vale para quem já morreu.
            gerenciador.TerminarDescida();
            // Levado, ele pousa onde estiver: pode ser em cima de um peixe. O tempo do jogo, parado na
            // descida, só começa a contar a proteção daqui em diante.
            if (levado)
            {
                mergulhador.Proteger(config.ProtecaoDepoisDaDescida);
            }
            Debug.Log($"[Fase] Desceu para a profundidade {profundidade.Profundidade}.");
        }

        // O andar que sai some aos poucos e para de segurar quem quer que seja.
        private void PrepararSaida(Andar saindo)
        {
            if (saindo.chao.TryGetComponent(out PlataformaAndar piso))
            {
                piso.enabled = false;
            }
            foreach (Collider2D colisor in saindo.chao.GetComponents<Collider2D>())
            {
                colisor.enabled = false;
            }
            chaoSaindo = saindo.chao;
            // Os raios de luz acertam a própria cor a cada quadro: parados, eles deixam o sumiço acontecer.
            foreach (MonoBehaviour peca in saindo.fundo.GetComponentsInChildren<MonoBehaviour>())
            {
                peca.enabled = false;
            }
            sumindo.Clear();
            coresDeQuemSome.Clear();
            SomarQuemSome(saindo.fundo);

            enfeitesQueSomem.Clear();
            foreach (Vector3Int celula in enfeites.cellBounds.allPositionsWithin)
            {
                if (enfeites.HasTile(celula) && fase.AndarDoEspaco(enfeites.GetCellCenterWorld(celula).y) == 1)
                {
                    enfeitesQueSomem.Add(LerEnfeite(celula));
                }
            }
        }

        private void SomarQuemSome(Transform raiz)
        {
            foreach (SpriteRenderer desenho in raiz.GetComponentsInChildren<SpriteRenderer>())
            {
                sumindo.Add(desenho);
                coresDeQuemSome.Add(desenho.color);
            }
        }

        // A bolha do andar que sai some com ele, sem repor oxigênio: como o peixe, ela não foi pega. As outras
        // ficam onde estão no mundo e continuam subindo no andar delas. A que já venceu ou foi pega não entra na
        // lista, mesmo que a busca ainda a encontre: ela vai ser apagada, e a descida não pode contar com ela.
        private void RetirarBolhasDoTopo()
        {
            foreach (BolhaDeOxigenio bolha in FindObjectsByType<BolhaDeOxigenio>())
            {
                if (!bolha.Acabou && fase.AndarDoEspaco(bolha.transform.position.y) == 1)
                {
                    bolha.Retirar();
                    bolhasRetiradas.Add(bolha);
                    SomarQuemSome(bolha.transform);
                }
            }
        }

        // A pérola ou o coração que ficou no andar que sai é do jogador: ele derrotou o peixe que o soltou.
        private void RecolherColetaveisDoTopo()
        {
            foreach (Coletavel coletavel in FindObjectsByType<Coletavel>())
            {
                if (fase.AndarDoEspaco(coletavel.transform.position.y) == 1)
                {
                    coletavel.Recolher();
                }
            }
        }

        // Pula quem já não existe: um erro aqui pararia a descida no meio, com o jogo parado para sempre.
        private void Sumir(float opacidade)
        {
            for (int i = 0; i < sumindo.Count; i++)
            {
                if (sumindo[i] == null)
                {
                    continue;
                }
                Color cor = coresDeQuemSome[i];
                cor.a *= opacidade;
                sumindo[i].color = cor;
            }
            foreach (Enfeite enfeite in enfeitesQueSomem)
            {
                Color cor = enfeite.cor;
                cor.a *= opacidade;
                enfeites.SetColor(enfeite.celula, cor);
            }
            if (chaoSaindo != null)
            {
                chaoSaindo.color = new Color(1f, 1f, 1f, opacidade);
            }
        }

        private void TerminarSaida(Andar saindo)
        {
            Destroy(saindo.chao.gameObject);
            chaoSaindo = null;
            Destroy(saindo.fundo.gameObject);
            foreach (Peixe peixe in retirados)
            {
                if (peixe != null)
                {
                    Destroy(peixe.gameObject);
                }
            }
            retirados.Clear();
            foreach (BolhaDeOxigenio bolha in bolhasRetiradas)
            {
                if (bolha != null)
                {
                    Destroy(bolha.gameObject);
                }
            }
            bolhasRetiradas.Clear();
            foreach (Enfeite enfeite in enfeitesQueSomem)
            {
                enfeites.SetTile(enfeite.celula, null);
            }
            enfeitesQueSomem.Clear();
            enfeites.CompressBounds();
            sumindo.Clear();
            coresDeQuemSome.Clear();
        }

        // O andar novo fica embaixo do fundo atual, já com todas as peças do molde.
        private Andar CriarAndar(int descidas)
        {
            float altura = -fase.DistanciaEntreAndares * descidas;
            int numero = descidas + fase.QuantidadeDeAndares;

            Tilemap chao = Instantiate(moldeDoChao, moldeDoChao.transform.parent);
            chao.transform.localPosition = moldeDoChao.transform.localPosition + Vector3.up * altura;
            chao.name = $"Chao_Andar_{numero}";
            chao.gameObject.SetActive(true);

            Transform pecas = Instantiate(moldeDoFundo, fundo);
            pecas.localPosition = moldeDoFundo.localPosition + Vector3.up * altura;
            pecas.name = $"Andar_{numero}";
            pecas.gameObject.SetActive(true);

            var abaixo = new Vector3Int(0, LinhasPorAndar(enfeites) * descidas, 0);
            foreach (Enfeite enfeite in moldeDosEnfeites)
            {
                Vector3Int celula = enfeite.celula - abaixo;
                enfeites.SetTile(celula, enfeite.tile);
                enfeites.SetTransformMatrix(celula, enfeite.matriz);
                enfeites.SetColor(celula, enfeite.cor);
            }
            return new Andar { chao = chao, fundo = pecas };
        }

        // A parede desce um andar no mundo, e cada linha fica com a cor da que estava um andar abaixo dela: na
        // tela, nada muda. As linhas de baixo já têm a cor mais escura.
        private void DescerParede(Tilemap parede, float distancia)
        {
            int linhas = LinhasPorAndar(parede);
            BoundsInt limites = parede.cellBounds;
            for (int y = limites.yMax - 1; y >= limites.yMin + linhas; y--)
            {
                for (int x = limites.xMin; x < limites.xMax; x++)
                {
                    var celula = new Vector3Int(x, y, 0);
                    if (parede.HasTile(celula))
                    {
                        parede.SetColor(celula, parede.GetColor(new Vector3Int(x, y - linhas, 0)));
                    }
                }
            }
            parede.transform.localPosition += Vector3.down * distancia;
        }

        // A água do alto do cenário do andar de número dado (o primeiro é 1). Os novos repetem o último.
        private Color AguaDoAndar(int numero, Color semCor)
        {
            if (aguaDosCenarios.Length == 0)
            {
                return semCor;
            }
            return aguaDosCenarios[Mathf.Clamp(numero, 1, aguaDosCenarios.Length) - 1];
        }

        private int LinhasPorAndar(Tilemap mapa)
        {
            return Mathf.RoundToInt(fase.DistanciaEntreAndares / mapa.layoutGrid.cellSize.y);
        }

        private Enfeite LerEnfeite(Vector3Int celula)
        {
            return new Enfeite
            {
                celula = celula,
                tile = enfeites.GetTile(celula),
                cor = enfeites.GetColor(celula),
                matriz = enfeites.GetTransformMatrix(celula)
            };
        }
    }
}
