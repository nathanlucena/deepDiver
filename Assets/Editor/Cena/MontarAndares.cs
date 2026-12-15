using System.Collections.Generic;
using DeepDiver.Cenario;
using DeepDiver.Tela;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Tilemaps;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Pinta as paredes e o chão de cada andar em Tilemaps, a partir da lista de alturas
    /// do componente Fase (DIVE-8), e põe as algas e os corais num Tilemap sem colisão (DIVE-30).
    /// Pode rodar de novo depois de mudar as alturas.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarAndares.MontarNaFaseTeste
    /// </summary>
    public static class MontarAndares
    {
        private const string PastaTiles = "Assets/Tiles";
        private const float PixelDaArte = 1f / 16f;

        // A concha sai em cerca de 1 a cada 6 tiles: o sorteio do Rule Tile favorece as posições do
        // meio da lista, e a segunda de seis fica perto dessa conta.
        private const int PosicaoDaConcha = 1;
        private const int VariacoesDaAreia = 6;
        private const float EscalaDoSorteio = 0.4f;

        // Colunas de rocha além da parede visível. Em 16:9 a câmera mostra um pouco mais
        // que a largura da fase, e essa sobra evita a fresta entre a parede e a borda da tela.
        public const int ColunasDeSobra = 2;

        // Cor que multiplica a arte para ela escurecer com a profundidade: do branco (arte pura) ao
        // azul-marinho, um valor por andar. Do quarto andar em diante vale o último.
        private static readonly Color AzulMarinho = new Color32(16, 30, 70, 255);
        private static readonly float[] Escurecimento = { 0f, 0.12f, 0.26f, 0.40f };

        private const float QuadrosPorSegundoDaAlga = 1.5f;

        private enum Enfeite
        {
            Alga,
            Coral
        }

        // Andar e coluna de cada enfeite. Coluna positiva conta a partir da parede esquerda e
        // negativa a partir da direita, e a 1 é a que encosta na parede.
        private static readonly (Enfeite tipo, int andar, int coluna)[] Enfeites =
        {
            (Enfeite.Alga, 1, 1), (Enfeite.Coral, 1, -1),
            (Enfeite.Coral, 2, 2), (Enfeite.Alga, 2, -1),
            (Enfeite.Alga, 3, 2), (Enfeite.Alga, 3, 3), (Enfeite.Coral, 3, -2),
            (Enfeite.Coral, 4, 4), (Enfeite.Alga, 4, -1),
        };

        [MenuItem("DeepDiver/Cena/Montar andares e paredes")]
        public static void MontarNaFaseTeste()
        {
            if (!AbrirFaseTeste(out Scene cena, out GameObject raiz, out ConfiguracaoFase configuracao))
            {
                return;
            }
            Montar(raiz, configuracao);
            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Andares e paredes montados.");
        }

        /// <summary>Abre a Fase_Teste, se preciso. Devolve falso se o usuário cancelou ou se falta algo.</summary>
        public static bool AbrirFaseTeste(out Scene cena, out GameObject raiz, out ConfiguracaoFase configuracao)
        {
            raiz = null;
            configuracao = null;
            cena = SceneManager.GetActiveScene();
            if (cena.path != CriarFaseTeste.CaminhoCena)
            {
                if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
                {
                    return false;
                }
                cena = EditorSceneManager.OpenScene(CriarFaseTeste.CaminhoCena, OpenSceneMode.Single);
            }

            raiz = GameObject.Find("Fase");
            configuracao = AssetDatabase.LoadAssetAtPath<ConfiguracaoFase>(CriarFaseTeste.CaminhoConfiguracao);
            if (raiz == null || configuracao == null)
            {
                Debug.LogError("[DeepDiver] Faltou o objeto Fase ou a ConfiguracaoFaseTeste. Nada foi alterado.");
                return false;
            }
            return true;
        }

        public static void Montar(GameObject raiz, ConfiguracaoFase configuracao)
        {
            if (!raiz.TryGetComponent(out Fase fase))
            {
                fase = raiz.AddComponent<Fase>();
            }

            TileBase tileChao = ObterAreia();
            TileBase tileParede = ObterRocha();

            int colunas = Mathf.RoundToInt(configuracao.LarguraEmUnidades);
            int linhas = Mathf.RoundToInt(configuracao.AlturaEmUnidades);
            Transform grade = ObterGrade(raiz.transform, colunas, linhas);

            Tilemap paredes = ObterTilemap(grade, "Paredes", "Parede");
            Pintar(paredes, tileParede, -ColunasDeSobra, 0, 1 + ColunasDeSobra, linhas);
            Pintar(paredes, tileParede, colunas - 1, 0, 1 + ColunasDeSobra, linhas);
            AtualizarColisor(paredes);

            ApagarAndaresSobrando(grade, fase.QuantidadeDeAndares);

            var linhasDosChaos = new int[fase.QuantidadeDeAndares];

            // Um Tilemap por andar: cada chão precisa do próprio colisor.
            float base0 = grade.position.y;
            for (int andar = 1; andar <= fase.QuantidadeDeAndares; andar++)
            {
                Tilemap chao = ObterTilemap(grade, $"Chao_Andar_{andar}", "Chao");
                int linha = Mathf.RoundToInt(fase.AlturaDoAndar(andar) - base0) - 1;
                linhasDosChaos[andar - 1] = linha;
                Pintar(chao, tileChao, 1, linha, colunas - 2, 1);
                AtualizarColisor(chao);
                if (andar < fase.QuantidadeDeAndares)
                {
                    TornarSentidoUnico(chao.gameObject);
                }
                else
                {
                    TornarSolido(chao.gameObject);
                }
            }

            Tilemap enfeites = ObterTilemapDeEnfeites(grade);
            enfeites.animationFrameRate = QuadrosPorSegundoDaAlga;
            PorEnfeites(enfeites, linhasDosChaos, colunas);
            AcabarVisual(grade, linhasDosChaos);
        }

        private static void PorEnfeites(Tilemap mapa, int[] linhasDosChaos, int colunas)
        {
            TileBase alga = ObterAlga();
            TileBase coral = ObterCoral();
            foreach ((Enfeite tipo, int andar, int coluna) in Enfeites)
            {
                int x = coluna > 0 ? coluna : colunas - 1 + coluna;
                if (andar <= linhasDosChaos.Length && x >= 1 && x <= colunas - 2)
                {
                    mapa.SetTile(new Vector3Int(x, linhasDosChaos[andar - 1] + 1, 0), tipo == Enfeite.Alga ? alga : coral);
                }
            }
        }

        // Fica por último porque a borda de um terreno depende dos vizinhos dos outros Tilemaps.
        private static void AcabarVisual(Transform grade, int[] linhasDosChaos)
        {
            foreach (Tilemap mapa in grade.GetComponentsInChildren<Tilemap>())
            {
                mapa.RefreshAllTiles();
                foreach (Vector3Int celula in mapa.cellBounds.allPositionsWithin)
                {
                    if (mapa.HasTile(celula))
                    {
                        mapa.SetColor(celula, TintaDaLinha(celula.y, linhasDosChaos));
                    }
                }
            }
        }

        // Um andar vai da linha do chão dele até a linha logo abaixo do chão de cima.
        private static Color TintaDaLinha(int linha, int[] linhasDosChaos)
        {
            int andar = 0;
            while (andar < linhasDosChaos.Length - 1 && linha < linhasDosChaos[andar])
            {
                andar++;
            }
            return Color.Lerp(Color.white, AzulMarinho, Escurecimento[Mathf.Min(andar, Escurecimento.Length - 1)]);
        }

        // Sobram quando a lista de alturas fica menor do que na montagem anterior.
        private static void ApagarAndaresSobrando(Transform grade, int quantidade)
        {
            for (int andar = quantidade + 1; grade.Find($"Chao_Andar_{andar}") is Transform sobra; andar++)
            {
                Object.DestroyImmediate(sobra.gameObject);
            }
        }

        // O fundo não se atravessa. Ele pode ter sido um andar do meio na montagem anterior.
        private static void TornarSolido(GameObject chao)
        {
            chao.GetComponent<CompositeCollider2D>().usedByEffector = false;
            // A PlataformaAndar sai primeiro porque exige o efetor.
            if (chao.TryGetComponent(out PlataformaAndar plataforma))
            {
                Object.DestroyImmediate(plataforma);
            }
            if (chao.TryGetComponent(out PlatformEffector2D efetor))
            {
                Object.DestroyImmediate(efetor);
            }
        }

        // Todos os andares, menos o fundo: atravessa vindo de baixo e fica em pé por cima.
        private static void TornarSentidoUnico(GameObject chao)
        {
            if (!chao.TryGetComponent(out PlatformEffector2D efetor))
            {
                efetor = chao.AddComponent<PlatformEffector2D>();
            }
            efetor.useOneWay = true;
            efetor.surfaceArc = 170f;
            efetor.useSideFriction = false;
            efetor.useSideBounce = false;
            // Ligada, a máscara do efetor passa por cima da matriz de colisão 2D do projeto, e o
            // chão encostaria até nas camadas que não colidem com ele (Ataque e Coletavel).
            efetor.useColliderMask = false;
            // Sem o Used By Effector o efetor não faz nada.
            chao.GetComponent<CompositeCollider2D>().usedByEffector = true;

            if (!chao.TryGetComponent(out PlataformaAndar _))
            {
                chao.AddComponent<PlataformaAndar>();
            }
        }

        private static Transform ObterGrade(Transform raiz, int colunas, int linhas)
        {
            Transform grade = raiz.Find("Grade");
            if (grade == null)
            {
                grade = new GameObject("Grade", typeof(Grid)).transform;
                grade.SetParent(raiz, false);
            }
            // Com número ímpar de colunas a célula 0 não fica centrada: desloca a grade inteira.
            grade.localPosition = new Vector3(-colunas * 0.5f, -linhas * 0.5f, 0f);
            return grade;
        }

        private static Tilemap ObterTilemap(Transform grade, string nome, string camada)
        {
            Transform existente = grade.Find(nome);
            if (existente != null)
            {
                var atual = existente.GetComponent<Tilemap>();
                atual.ClearAllTiles();
                return atual;
            }

            var objeto = new GameObject(nome, typeof(Tilemap), typeof(TilemapRenderer));
            objeto.layer = LayerMask.NameToLayer(camada);
            objeto.transform.SetParent(grade, false);

            var corpo = objeto.AddComponent<Rigidbody2D>();
            corpo.bodyType = RigidbodyType2D.Static;
            var composto = objeto.AddComponent<CompositeCollider2D>();
            composto.geometryType = CompositeCollider2D.GeometryType.Polygons;
            var colisor = objeto.AddComponent<TilemapCollider2D>();
            colisor.compositeOperation = Collider2D.CompositeOperation.Merge;
            return objeto.GetComponent<Tilemap>();
        }

        // Sem corpo nem colisor: os enfeites são só desenho.
        private static Tilemap ObterTilemapDeEnfeites(Transform grade)
        {
            Transform existente = grade.Find("Enfeites");
            if (existente != null)
            {
                var atual = existente.GetComponent<Tilemap>();
                atual.ClearAllTiles();
                return atual;
            }

            var objeto = new GameObject("Enfeites", typeof(Tilemap), typeof(TilemapRenderer));
            objeto.transform.SetParent(grade, false);
            objeto.GetComponent<TilemapRenderer>().sortingOrder = 1;
            var mapa = objeto.GetComponent<Tilemap>();
            // O pivô dos enfeites é embaixo no centro. Um pixel abaixo da célula, a raiz entra na areia.
            mapa.tileAnchor = new Vector3(0.5f, -PixelDaArte, 0f);
            return mapa;
        }

        private static void Pintar(Tilemap mapa, TileBase tile, int coluna, int linha, int largura, int altura)
        {
            for (int x = 0; x < largura; x++)
            {
                for (int y = 0; y < altura; y++)
                {
                    mapa.SetTile(new Vector3Int(coluna + x, linha + y, 0), tile);
                }
            }
        }

        private static void AtualizarColisor(Tilemap mapa)
        {
            mapa.CompressBounds();
            mapa.GetComponent<TilemapCollider2D>().ProcessTilemapChanges();
            mapa.GetComponent<CompositeCollider2D>().GenerateGeometry();
        }

        private static TileBase ObterAreia()
        {
            TileDeTerreno tile = ObterTerreno("Areia", "Cenario/tile-areia");
            var meio = new RuleTile.TilingRule
            {
                m_Output = RuleTile.TilingRuleOutput.OutputSprite.Random,
                m_Sprites = new Sprite[VariacoesDaAreia],
                m_PerlinScale = EscalaDoSorteio,
                m_ColliderType = Tile.ColliderType.Grid,
                m_NeighborPositions = new List<Vector3Int>(),
            };
            System.Array.Fill(meio.m_Sprites, tile.m_DefaultSprite);
            meio.m_Sprites[PosicaoDaConcha] = ImportarArte.Imagem("Cenario/tile-areia-concha");
            tile.m_TilingRules.Add(meio);
            return Salvar(tile);
        }

        private static TileBase ObterRocha()
        {
            return Salvar(ObterTerreno("Rocha", "Cenario/tile-rocha"));
        }

        // Folha de 4 quadros: meio, borda esquerda, borda direita e sozinho.
        private static TileDeTerreno ObterTerreno(string nome, string folha)
        {
            var tile = ObterAsset<TileDeTerreno>(nome);
            tile.m_DefaultSprite = ImportarArte.Quadro(folha, 0);
            // Grid em vez de Sprite: o colisor ocupa a célula inteira, sem seguir o recorte da borda.
            tile.m_DefaultColliderType = Tile.ColliderType.Grid;
            tile.m_TilingRules = new List<RuleTile.TilingRule>
            {
                CriarRegra(ImportarArte.Quadro(folha, 3), Vector3Int.left, Vector3Int.right),
                CriarRegra(ImportarArte.Quadro(folha, 1), Vector3Int.left),
                CriarRegra(ImportarArte.Quadro(folha, 2), Vector3Int.right),
            };
            return tile;
        }

        /// <summary>Vale quando não há terreno em nenhum dos lados dados.</summary>
        private static RuleTile.TilingRule CriarRegra(Sprite sprite, params Vector3Int[] ladosVazios)
        {
            var regra = new RuleTile.TilingRule
            {
                m_Sprites = new[] { sprite },
                m_ColliderType = Tile.ColliderType.Grid,
                m_NeighborPositions = new List<Vector3Int>(ladosVazios),
            };
            foreach (Vector3Int _ in ladosVazios)
            {
                regra.m_Neighbors.Add(RuleTile.TilingRuleOutput.Neighbor.NotThis);
            }
            return regra;
        }

        private static TileBase ObterAlga()
        {
            var tile = ObterAsset<AnimatedTile>("Alga");
            tile.m_AnimatedSprites = new[]
            {
                ImportarArte.Quadro("Cenario/alga-balanco", 0), ImportarArte.Quadro("Cenario/alga-balanco", 1)
            };
            // Sem faixa de velocidade: ela é sorteada a cada abertura da cena, e o valor sorteado
            // apareceria como mudança no git toda vez que a cena fosse salva.
            tile.m_MinSpeed = 1f;
            tile.m_MaxSpeed = 1f;
            tile.m_TileColliderType = Tile.ColliderType.None;
            return Salvar(tile);
        }

        private static TileBase ObterCoral()
        {
            var tile = ObterAsset<Tile>("Coral");
            tile.sprite = ImportarArte.Imagem("Cenario/coral");
            tile.colliderType = Tile.ColliderType.None;
            // O Tile comum trava a cor em branco, e a tinta do andar não pegaria.
            tile.flags = TileFlags.None;
            return Salvar(tile);
        }

        private static T ObterAsset<T>(string nome) where T : TileBase
        {
            string caminho = $"{PastaTiles}/{nome}.asset";
            var tile = AssetDatabase.LoadAssetAtPath<T>(caminho);
            if (tile == null)
            {
                tile = ScriptableObject.CreateInstance<T>();
                AssetDatabase.CreateAsset(tile, caminho);
            }
            return tile;
        }

        private static TileBase Salvar(TileBase tile)
        {
            if (tile is RuleTile regras)
            {
                regras.UpdateNeighborPositions();
            }
            EditorUtility.SetDirty(tile);
            AssetDatabase.SaveAssetIfDirty(tile);
            return tile;
        }
    }
}
