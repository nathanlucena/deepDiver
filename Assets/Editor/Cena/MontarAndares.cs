using System.IO;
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
    /// do componente Fase (DIVE-8). Pode rodar de novo depois de mudar as alturas.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarAndares.MontarNaFaseTeste
    /// </summary>
    public static class MontarAndares
    {
        public const string CaminhoSprite = "Assets/Sprites/Quadrado.png";
        private const string CaminhoTileChao = "Assets/Tiles/Chao.asset";
        private const string CaminhoTileParede = "Assets/Tiles/Parede.asset";
        private const int PixelsDoTile = 16;

        // Colunas de rocha além da parede visível. Em 16:9 a câmera mostra um pouco mais
        // que a largura da fase, e essa sobra evita a fresta entre a parede e a borda da tela.
        private const int ColunasDeSobra = 2;

        [MenuItem("DeepDiver/Cena/Montar andares e paredes")]
        public static void MontarNaFaseTeste()
        {
            Scene cena = SceneManager.GetActiveScene();
            if (cena.path != CriarFaseTeste.CaminhoCena)
            {
                if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
                {
                    return;
                }
                cena = EditorSceneManager.OpenScene(CriarFaseTeste.CaminhoCena, OpenSceneMode.Single);
            }

            var raiz = GameObject.Find("Fase");
            var configuracao = AssetDatabase.LoadAssetAtPath<ConfiguracaoFase>(CriarFaseTeste.CaminhoConfiguracao);
            if (raiz == null || configuracao == null)
            {
                Debug.LogError("[DeepDiver] Faltou o objeto Fase ou a ConfiguracaoFaseTeste. Nada foi alterado.");
                return;
            }

            Montar(raiz, configuracao);
            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Andares e paredes montados.");
        }

        public static void Montar(GameObject raiz, ConfiguracaoFase configuracao)
        {
            if (!raiz.TryGetComponent(out Fase fase))
            {
                fase = raiz.AddComponent<Fase>();
            }

            Sprite sprite = ObterSprite();
            TileBase tileChao = ObterTile(CaminhoTileChao, sprite, new Color(0.76f, 0.66f, 0.45f));
            TileBase tileParede = ObterTile(CaminhoTileParede, sprite, new Color(0.35f, 0.40f, 0.45f));

            int colunas = Mathf.RoundToInt(configuracao.LarguraEmUnidades);
            int linhas = Mathf.RoundToInt(configuracao.AlturaEmUnidades);
            Transform grade = ObterGrade(raiz.transform, colunas, linhas);

            Tilemap paredes = ObterTilemap(grade, "Paredes", "Parede");
            Pintar(paredes, tileParede, -ColunasDeSobra, 0, 1 + ColunasDeSobra, linhas);
            Pintar(paredes, tileParede, colunas - 1, 0, 1 + ColunasDeSobra, linhas);
            AtualizarColisor(paredes);

            ApagarAndaresSobrando(grade, fase.QuantidadeDeAndares);

            // Um Tilemap por andar: cada chão precisa do próprio colisor.
            float base0 = grade.position.y;
            for (int andar = 1; andar <= fase.QuantidadeDeAndares; andar++)
            {
                Tilemap chao = ObterTilemap(grade, $"Chao_Andar_{andar}", "Chao");
                int linha = Mathf.RoundToInt(fase.AlturaDoAndar(andar) - base0) - 1;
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

        private static TileBase ObterTile(string caminho, Sprite sprite, Color cor)
        {
            var tile = AssetDatabase.LoadAssetAtPath<Tile>(caminho);
            if (tile == null)
            {
                tile = ScriptableObject.CreateInstance<Tile>();
                tile.sprite = sprite;
                tile.color = cor;
                tile.colliderType = Tile.ColliderType.Grid;
                AssetDatabase.CreateAsset(tile, caminho);
            }
            return tile;
        }

        private static Sprite ObterSprite()
        {
            var sprite = AssetDatabase.LoadAssetAtPath<Sprite>(CaminhoSprite);
            if (sprite != null)
            {
                return sprite;
            }

            var textura = new Texture2D(PixelsDoTile, PixelsDoTile, TextureFormat.RGBA32, false);
            var pixels = new Color32[PixelsDoTile * PixelsDoTile];
            for (int i = 0; i < pixels.Length; i++)
            {
                pixels[i] = new Color32(255, 255, 255, 255);
            }
            textura.SetPixels32(pixels);
            File.WriteAllBytes(CaminhoSprite, textura.EncodeToPNG());
            Object.DestroyImmediate(textura);
            AssetDatabase.ImportAsset(CaminhoSprite, ImportAssetOptions.ForceSynchronousImport);

            var importador = (TextureImporter)AssetImporter.GetAtPath(CaminhoSprite);
            importador.textureType = TextureImporterType.Sprite;
            importador.spriteImportMode = SpriteImportMode.Single;
            importador.spritePixelsPerUnit = PixelsDoTile;
            importador.filterMode = FilterMode.Point;
            importador.textureCompression = TextureImporterCompression.Uncompressed;
            importador.mipmapEnabled = false;
            var ajustes = new TextureImporterSettings();
            importador.ReadTextureSettings(ajustes);
            ajustes.spriteMeshType = SpriteMeshType.FullRect;
            importador.SetTextureSettings(ajustes);
            importador.SaveAndReimport();
            return AssetDatabase.LoadAssetAtPath<Sprite>(CaminhoSprite);
        }
    }
}
