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
    /// montado com o chão do andar 4, o fundo do número dele e as algas e os corais de um dos andares da cena, em
    /// rodízio. A tela continua com 4 andares.
    /// O fundo é um desenho só, contínuo de um andar ao outro (DIVE-110): o do andar que sai não some, sobe com o
    /// mundo e aparece, sem chão, acima do andar do topo, até sair da tela.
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

        // Andares de fundo que ficam acima do andar do topo. Com 3 (12 unidades), nenhuma tela até 9:24 vê onde acabam.
        private const int FundosAcima = 3;

        // Um andar do cenário: o chão (com o colisor) e o fundo vivo.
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

        [Tooltip("O fundo vivo (Fase/Fundo), pai dos fundos dos andares.")]
        [SerializeField] private Transform fundo;

        [Tooltip("O fundo de cada andar da cena, do topo para o fundo (Fundo/Fundo_Andar_01 a 04).")]
        [SerializeField] private Transform[] fundosDaCena = System.Array.Empty<Transform>();

        [Tooltip("Os prefabs do fundo, um por andar, a partir do andar 1. A origem de cada um é o chão do andar.")]
        [SerializeField] private GameObject[] moldesDoFundo = System.Array.Empty<GameObject>();

        [Tooltip("Depois do último molde, a sequência recomeça deste andar, espelhada numa volta sim, outra não.")]
        [SerializeField, Min(1)] private int andarDoRecomeco = 5;

        [Tooltip("O que fica no mesmo lugar da tela e desce com a câmera: a rocha embaixo da fase (Fundo/Base) e " +
                 "o limite de cima da água (Superficie).")]
        [SerializeField] private Transform[] presosATela;

        private readonly List<Andar> andares = new List<Andar>();
        private readonly Queue<Transform> fundosQueSairam = new Queue<Transform>();
        private readonly List<List<Enfeite>> moldesDosEnfeites = new List<List<Enfeite>>();
        private readonly List<Peixe> retirados = new List<Peixe>();
        private readonly List<BolhaDeOxigenio> bolhasRetiradas = new List<BolhaDeOxigenio>();
        private readonly List<SpriteRenderer> sumindo = new List<SpriteRenderer>();
        private readonly List<Color> coresDeQuemSome = new List<Color>();
        private readonly List<Enfeite> enfeitesQueSomem = new List<Enfeite>();
        private Tilemap moldeDoChao;
        private Tilemap chaoSaindo;
        private Color corDosEnfeitesDoFundo = Color.white;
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
            for (int i = 0; i < fase.QuantidadeDeAndares; i++)
            {
                andares.Add(new Andar { chao = chaos[i], fundo = i < fundosDaCena.Length ? fundosDaCena[i] : null });
            }
            if (fundosDaCena.Length < fase.QuantidadeDeAndares || moldesDoFundo.Length < fase.QuantidadeDeAndares)
            {
                Debug.LogWarning("[Fase] A descida está sem o fundo dos andares: rode DeepDiver > Cena > Montar fundo " +
                                 "e depois Ligar profundidade e descida.", this);
            }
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

        // O chão do andar do fundo, como está no começo, é o molde de todo andar novo. As algas e os corais dos
        // andares da cena entram em rodízio, com a cor do andar do fundo, que é a mais escura.
        private void GuardarMoldes()
        {
            Andar ultimo = andares[andares.Count - 1];
            moldeDoChao = Instantiate(ultimo.chao, ultimo.chao.transform.parent);
            moldeDoChao.gameObject.SetActive(false);
            moldeDoChao.name = "Molde_Chao";

            for (int i = 0; i < fase.QuantidadeDeAndares; i++)
            {
                moldesDosEnfeites.Add(new List<Enfeite>());
            }
            foreach (Vector3Int celula in enfeites.cellBounds.allPositionsWithin)
            {
                if (!enfeites.HasTile(celula))
                {
                    continue;
                }
                int andar = fase.AndarDoEspaco(enfeites.GetCellCenterWorld(celula).y);
                Enfeite enfeite = LerEnfeite(celula);
                moldesDosEnfeites[andar - 1].Add(enfeite);
                if (andar == fase.QuantidadeDeAndares)
                {
                    corDosEnfeitesDoFundo = enfeite.cor;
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

        // O andar que sai some aos poucos e para de segurar quem quer que seja. O fundo dele fica.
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
            sumindo.Clear();
            coresDeQuemSome.Clear();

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
            ApagarFundoForaDaTela(saindo.fundo);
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

        // O fundo que saiu fica acima do andar do topo. O mais antigo já passou da tela.
        private void ApagarFundoForaDaTela(Transform saiu)
        {
            if (saiu != null)
            {
                fundosQueSairam.Enqueue(saiu);
            }
            while (fundosQueSairam.Count > FundosAcima)
            {
                Destroy(fundosQueSairam.Dequeue().gameObject);
            }
        }

        /// <summary>
        /// Qual molde vale para o andar de número dado (o primeiro é 1). Depois do último, a sequência recomeça do
        /// andarDoRecomeco, para nunca voltar à água clara do começo, e uma volta sim, outra não, vem espelhada.
        /// </summary>
        public static int MoldeDoAndar(int numero, int moldes, int recomeco, out bool espelhado)
        {
            espelhado = false;
            if (numero <= moldes)
            {
                return numero;
            }
            int volta = moldes - recomeco + 1;
            int passou = numero - moldes - 1;
            espelhado = passou / volta % 2 == 0;
            return recomeco + passou % volta;
        }

        private Transform CriarFundo(int numero, float altura)
        {
            if (moldesDoFundo.Length == 0)
            {
                return null;
            }
            int molde = MoldeDoAndar(numero, moldesDoFundo.Length, Mathf.Min(andarDoRecomeco, moldesDoFundo.Length),
                out bool espelhado);
            Transform novo = Instantiate(moldesDoFundo[molde - 1], fundo).transform;
            novo.localPosition = new Vector3(0f, altura - fundo.position.y, 0f);
            novo.localScale = new Vector3(espelhado ? -1f : 1f, 1f, 1f);
            novo.name = $"Fundo_Andar_{numero:00}";
            return novo;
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

            // Um andar abaixo do último: a Fase ainda não subiu.
            Transform pecas = CriarFundo(numero,
                fase.AlturaDoAndar(fase.QuantidadeDeAndares) - fase.DistanciaEntreAndares);

            PorEnfeites(numero);
            return new Andar { chao = chao, fundo = pecas };
        }

        // As arrumações dos andares da cena se repetem na ordem, espelhadas numa volta sim, outra não.
        private void PorEnfeites(int numero)
        {
            int voltas = (numero - 1) / moldesDosEnfeites.Count;
            bool espelhado = voltas % 2 == 1;
            int abaixo = LinhasPorAndar(enfeites) * moldesDosEnfeites.Count * voltas;
            foreach (Enfeite enfeite in moldesDosEnfeites[(numero - 1) % moldesDosEnfeites.Count])
            {
                Vector3Int celula = enfeite.celula + Vector3Int.down * abaixo;
                Matrix4x4 matriz = enfeite.matriz;
                if (espelhado)
                {
                    Espelhar(ref celula, ref matriz);
                }
                enfeites.SetTile(celula, enfeite.tile);
                enfeites.SetTransformMatrix(celula, matriz);
                enfeites.SetColor(celula, corDosEnfeitesDoFundo);
            }
        }

        // Vira a peça para o outro lado do meio da fase. O tile fica na célula, e o resto da distância, no deslocamento.
        private void Espelhar(ref Vector3Int celula, ref Matrix4x4 matriz)
        {
            float coluna = enfeites.layoutGrid.cellSize.x;
            float ancora = enfeites.tileAnchor.x * coluna;
            float meio = enfeites.transform.InverseTransformPoint(fase.transform.position).x;
            Vector3 deslocamento = matriz.GetPosition();
            float x = 2f * meio - (celula.x * coluna + ancora + deslocamento.x);
            celula.x = Mathf.FloorToInt(x / coluna);
            deslocamento.x = x - celula.x * coluna - ancora;
            matriz = Matrix4x4.TRS(deslocamento, Quaternion.identity, new Vector3(-1f, 1f, 1f));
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
