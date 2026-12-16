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
    /// do componente Fase (DIVE-8), põe as algas e os corais num Tilemap sem colisão (DIVE-30) e
    /// posiciona o limite de cima da água. O chão e as paredes têm grades separadas (DIVE-50): o
    /// piso tem meia unidade de altura, e a face de dentro das paredes não cai na grade do chão.
    /// Pode rodar de novo depois de mudar as alturas.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarAndares.MontarNaFaseTeste
    /// </summary>
    public static class MontarAndares
    {
        private const string PastaTiles = "Assets/Tiles";

        // Célula da grade do chão (tile de 16x8 px) e da grade das paredes (tile de 8x16 px).
        private static readonly Vector3 CelulaDoChao = new Vector3(1f, AlturaDoPiso, 0f);
        private static readonly Vector3 CelulaDaParede = new Vector3(0.5f, 1f, 0f);

        public const float AlturaDoPiso = 0.5f;

        // Quanto o cenário passa da área da fase, em unidades. Dos lados aparece em telas mais largas
        // que 9:20 (cobre até 3:4) e, em cima e embaixo, nas mais altas que 9:16 (cobre até 9:24).
        public const float SobraDosLados = 2f;
        public const float SobraVertical = 5f;

        // O piso avança 1 px sobre a borda da parede, por isso fica na frente dela.
        public const int OrdemDasParedes = -2;
        private const int OrdemDoChao = 0;
        private const int OrdemDosEnfeites = 1;

        private const float EspessuraDoLimite = 2f;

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

        // Andar e distância entre a borda esquerda da área da fase e a do desenho, em pixels da arte.
        private static readonly (Enfeite tipo, int andar, int pixels)[] Enfeites =
        {
            (Enfeite.Alga, 1, 9), (Enfeite.Coral, 2, 150), (Enfeite.Alga, 3, 12),
            (Enfeite.Coral, 4, 60), (Enfeite.Alga, 4, 158),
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

            PosicionarLimiteDaAgua(raiz.transform, configuracao);
            MontarParedes(raiz.transform, fase, configuracao);

            float largura = configuracao.LarguraEmUnidades;
            Transform grade = ObterGrade(raiz.transform, "Grade", CelulaDoChao);
            grade.localPosition = new Vector3(-largura * 0.5f, -configuracao.AlturaEmUnidades * 0.5f, 0f);

            // As paredes ficavam nesta grade até o DIVE-50.
            if (grade.Find("Paredes") is Transform antigas)
            {
                Object.DestroyImmediate(antigas.gameObject);
            }
            ApagarAndaresSobrando(grade, fase.QuantidadeDeAndares);

            TileBase tileChao = ObterTerreno("Piso", "Cenario/tile-piso");
            int colunas = Mathf.RoundToInt(largura / CelulaDoChao.x);

            // Um Tilemap por andar: cada chão precisa do próprio colisor.
            for (int andar = 1; andar <= fase.QuantidadeDeAndares; andar++)
            {
                Tilemap chao = ObterTilemap(grade, $"Chao_Andar_{andar}", "Chao", OrdemDoChao);
                Pintar(chao, tileChao, 0, LinhaAcimaDoPiso(grade, fase, andar) - 1, colunas, 1);
                AtualizarColisor(chao);
                Escurecer(chao, fase);
                if (andar < fase.QuantidadeDeAndares)
                {
                    TornarSentidoUnico(chao.gameObject);
                }
                else
                {
                    TornarSolido(chao.gameObject);
                }
            }

            PorEnfeites(grade, fase, configuracao.PixelsPorUnidade);
        }

        // Um Tilemap por parede, deslocado para a borda da célula 0 cair na face de dentro.
        private static void MontarParedes(Transform raiz, Fase fase, ConfiguracaoFase configuracao)
        {
            Transform grade = ObterGrade(raiz, "Paredes", CelulaDaParede);
            grade.localPosition = new Vector3(0f, -configuracao.AlturaEmUnidades * 0.5f, 0f);

            TileBase tile = ObterTerreno("Parede", "Cenario/tile-parede");
            float face = configuracao.LarguraEntreParedes * 0.5f;
            float borda = configuracao.LarguraEmUnidades * 0.5f + SobraDosLados;
            int colunas = Mathf.CeilToInt((borda - face) / CelulaDaParede.x);
            int linhas = Mathf.CeilToInt((configuracao.AlturaEmUnidades + SobraVertical) / CelulaDaParede.y);

            foreach ((string nome, float x, int coluna) in new[] { ("Esquerda", -face, -colunas), ("Direita", face, 0) })
            {
                Tilemap parede = ObterTilemap(grade, $"Parede_{nome}", "Parede", OrdemDasParedes);
                parede.transform.localPosition = new Vector3(x, 0f, 0f);
                Pintar(parede, tile, coluna, 0, colunas, linhas);
                AtualizarColisor(parede);
                Escurecer(parede, fase);
            }
        }

        // Limite de cima da água: o mergulhador nunca entra na faixa do HUD. Fica na camada Default, que
        // colide com ele mas não é Chao nem Parede, então não apoia um pulo nem para o nado.
        private static void PosicionarLimiteDaAgua(Transform raiz, ConfiguracaoFase configuracao)
        {
            Transform superficie = raiz.Find("Superficie");
            if (superficie == null)
            {
                superficie = new GameObject("Superficie").transform;
                superficie.SetParent(raiz, false);
            }
            // Até o DIVE-50 ela tinha um desenho, que agora ficaria no meio da água.
            if (superficie.TryGetComponent(out SpriteRenderer desenho))
            {
                Object.DestroyImmediate(desenho);
            }
            if (!superficie.TryGetComponent(out BoxCollider2D colisor))
            {
                colisor = superficie.gameObject.AddComponent<BoxCollider2D>();
            }
            superficie.position = new Vector3(configuracao.Centro.x, configuracao.TopoDaAgua, 0f);
            colisor.size = new Vector2(configuracao.LarguraEmUnidades, EspessuraDoLimite);
            colisor.offset = new Vector2(0f, EspessuraDoLimite * 0.5f);
        }

        private static int LinhaAcimaDoPiso(Transform grade, Fase fase, int andar)
        {
            return Mathf.RoundToInt((fase.AlturaDoAndar(andar) - grade.position.y) / CelulaDoChao.y);
        }

        private static void PorEnfeites(Transform grade, Fase fase, int pixelsPorUnidade)
        {
            Tilemap mapa = ObterTilemapDeEnfeites(grade);
            mapa.animationFrameRate = QuadrosPorSegundoDaAlga;
            TileBase alga = ObterAlga();
            TileBase coral = ObterCoral();
            foreach ((Enfeite tipo, int andar, int pixels) in Enfeites)
            {
                if (andar > fase.QuantidadeDeAndares)
                {
                    continue;
                }
                TileBase tile = tipo == Enfeite.Alga ? alga : coral;
                var celula = new Vector3Int(
                    Mathf.FloorToInt(pixels / (CelulaDoChao.x * pixelsPorUnidade)), LinhaAcimaDoPiso(grade, fase, andar), 0);
                mapa.SetTile(celula, tile);
                // O tile fica na célula e o resto da distância vai no deslocamento, pixel a pixel.
                float x = (float)pixels / pixelsPorUnidade + mapa.GetSprite(celula).bounds.extents.x;
                mapa.SetTransformMatrix(celula, Matrix4x4.Translate(new Vector3(x - celula.x * CelulaDoChao.x, 0f, 0f)));
            }
            Escurecer(mapa, fase);
        }

        // Fica por último em cada Tilemap: pintar um tile refaz os vizinhos e apagaria a cor deles.
        private static void Escurecer(Tilemap mapa, Fase fase)
        {
            foreach (Vector3Int celula in mapa.cellBounds.allPositionsWithin)
            {
                if (mapa.HasTile(celula))
                {
                    mapa.SetColor(celula, TintaDaAltura(mapa.GetCellCenterWorld(celula).y, fase));
                }
            }
        }

        // Um andar vai da base do piso dele até a base do piso de cima.
        private static Color TintaDaAltura(float altura, Fase fase)
        {
            int andar = 1;
            while (andar < fase.QuantidadeDeAndares && altura < fase.AlturaDoAndar(andar) - AlturaDoPiso)
            {
                andar++;
            }
            return Color.Lerp(Color.white, AzulMarinho, Escurecimento[Mathf.Min(andar, Escurecimento.Length) - 1]);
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

        private static Transform ObterGrade(Transform raiz, string nome, Vector3 celula)
        {
            Transform grade = raiz.Find(nome);
            if (grade == null)
            {
                grade = new GameObject(nome, typeof(Grid)).transform;
                grade.SetParent(raiz, false);
            }
            grade.GetComponent<Grid>().cellSize = celula;
            return grade;
        }

        private static Tilemap ObterTilemap(Transform grade, string nome, string camada, int ordem)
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
            objeto.GetComponent<TilemapRenderer>().sortingOrder = ordem;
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
            if (existente == null)
            {
                existente = new GameObject("Enfeites", typeof(Tilemap), typeof(TilemapRenderer)).transform;
                existente.SetParent(grade, false);
                existente.GetComponent<TilemapRenderer>().sortingOrder = OrdemDosEnfeites;
            }
            var mapa = existente.GetComponent<Tilemap>();
            mapa.ClearAllTiles();
            // O pivô dos enfeites é embaixo no centro: a âncora na base da célula os apoia no piso.
            mapa.tileAnchor = Vector3.zero;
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

        // Folha de 3 quadros: meio, ponta sem vizinho à esquerda e ponta sem vizinho à direita.
        private static TileBase ObterTerreno(string nome, string folha)
        {
            var tile = ObterAsset<RuleTile>(nome);
            tile.m_DefaultSprite = ImportarArte.Quadro(folha, 0);
            // Grid em vez de Sprite: o colisor ocupa a célula inteira, sem seguir o recorte da borda.
            tile.m_DefaultColliderType = Tile.ColliderType.Grid;
            tile.m_TilingRules = new List<RuleTile.TilingRule>
            {
                CriarRegra(ImportarArte.Quadro(folha, 1), Vector3Int.left),
                CriarRegra(ImportarArte.Quadro(folha, 2), Vector3Int.right),
            };
            return Salvar(tile);
        }

        /// <summary>Vale quando não há tile no lado dado.</summary>
        private static RuleTile.TilingRule CriarRegra(Sprite sprite, Vector3Int ladoVazio)
        {
            var regra = new RuleTile.TilingRule
            {
                m_Sprites = new[] { sprite },
                m_ColliderType = Tile.ColliderType.Grid,
                m_NeighborPositions = new List<Vector3Int> { ladoVazio },
            };
            regra.m_Neighbors.Add(RuleTile.TilingRuleOutput.Neighbor.NotThis);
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
