using System.IO;
using UnityEditor;
using UnityEditor.U2D;
using UnityEditor.U2D.Sprites;
using UnityEngine;
using UnityEngine.U2D;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Configura a importação da pixel art: 16 pixels por unidade, Point, sem compressão, corta as
    /// folhas em quadros e junta as peças do fundo num atlas. Rode depois de acrescentar uma imagem ou de mudar o número de quadros.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.ImportarArte.Importar
    /// </summary>
    public static class ImportarArte
    {
        public const string PastaSprites = "Assets/Sprites";
        private const int PixelsPorUnidade = 16;

        // As peças do fundo numa textura só, para a Unity desenhá-las juntas.
        private const string PastaDoFundo = PastaSprites + "/Fundo";
        private const string CaminhoDoAtlas = PastaDoFundo + "/Fundo.spriteatlasv2";

        private readonly struct Folha
        {
            public readonly string Caminho;
            public readonly int Largura;
            public readonly SpriteAlignment Pivo;

            /// <summary>Largura é a de cada quadro, em pixels. Com 0, a imagem inteira é um sprite só.</summary>
            public Folha(string caminho, int largura = 0, SpriteAlignment pivo = SpriteAlignment.Center)
            {
                Caminho = $"{PastaSprites}/{caminho}.png";
                Largura = largura;
                Pivo = pivo;
            }
        }

        private static readonly Folha[] Folhas =
        {
            new Folha("Cenario/tile-piso", 16),
            new Folha("Cenario/tile-parede", 8),
            new Folha("Cenario/base-rocha"),
            new Folha("Cenario/alga-balanco", 8, SpriteAlignment.BottomCenter),
            new Folha("Cenario/coral", 0, SpriteAlignment.BottomCenter),
            new Folha("Fundo/fundo-recife"),
            new Folha("Fundo/fundo-ruinas"),
            new Folha("Fundo/fundo-caverna"),
            new Folha("Fundo/fundo-abismo"),
            new Folha("Fundo/planta-recife", 16),
            new Folha("Fundo/planta-ruinas", 16),
            new Folha("Fundo/planta-caverna", 20),
            new Folha("Fundo/planta-abismo", 22),
            new Folha("Fundo/cristal", 18),
            new Folha("Fundo/fumaca", 14),
            new Folha("Fundo/cardume-recife", 38),
            new Folha("Fundo/cardume-ruinas", 30),
            new Folha("Fundo/cardume-caverna", 32),
            new Folha("Fundo/cardume-abismo", 26),
            new Folha("Fundo/raio-fino"),
            new Folha("Fundo/raio-largo"),
            new Folha("Personagens/mergulhador", 48),
            new Folha("Personagens/faca"),
            new Folha("Personagens/peixe-passivo", 32),
            new Folha("Personagens/peixe-agressivo", 40),
            new Folha("Coletaveis/perola"),
            new Folha("Efeitos/bolhas", 8),
        };

        [MenuItem("DeepDiver/Arte/Configurar importação")]
        public static void Importar()
        {
            foreach (Folha folha in Folhas)
            {
                ImportarSprite(folha);
            }
            MontarAtlasDoFundo();
            Debug.Log($"[DeepDiver] Importação configurada: {Folhas.Length} imagens.");
        }

        /// <summary>Quadro de uma folha pelo número, a partir de 0.</summary>
        public static Sprite Quadro(string caminho, int numero)
        {
            string nome = $"{Path.GetFileName(caminho)}_{numero}";
            foreach (Object item in AssetDatabase.LoadAllAssetsAtPath($"{PastaSprites}/{caminho}.png"))
            {
                if (item is Sprite sprite && sprite.name == nome)
                {
                    return sprite;
                }
            }
            Debug.LogError($"[DeepDiver] Faltou o sprite {nome}. Rode DeepDiver > Arte > Configurar importação.");
            return null;
        }

        /// <summary>Sprite de uma imagem que não é folha.</summary>
        public static Sprite Imagem(string caminho)
        {
            return AssetDatabase.LoadAssetAtPath<Sprite>($"{PastaSprites}/{caminho}.png");
        }

        private static void ImportarSprite(Folha folha)
        {
            AssetDatabase.ImportAsset(folha.Caminho, ImportAssetOptions.ForceSynchronousImport);
            if (AssetImporter.GetAtPath(folha.Caminho) is not TextureImporter importador)
            {
                Debug.LogError($"[DeepDiver] Faltou a imagem {folha.Caminho}.");
                return;
            }

            importador.textureType = TextureImporterType.Sprite;
            importador.spriteImportMode = folha.Largura > 0 ? SpriteImportMode.Multiple : SpriteImportMode.Single;
            importador.spritePixelsPerUnit = PixelsPorUnidade;
            importador.filterMode = FilterMode.Point;
            importador.textureCompression = TextureImporterCompression.Uncompressed;
            importador.mipmapEnabled = false;
            var ajustes = new TextureImporterSettings();
            importador.ReadTextureSettings(ajustes);
            ajustes.spriteMeshType = SpriteMeshType.FullRect;
            ajustes.spriteAlignment = (int)folha.Pivo;
            importador.SetTextureSettings(ajustes);
            if (folha.Largura > 0)
            {
                Cortar(importador, folha);
            }
            importador.SaveAndReimport();
        }

        // O atlas aponta para a pasta: imagem nova nela entra sozinha.
        private static void MontarAtlasDoFundo()
        {
            if (AssetImporter.GetAtPath(CaminhoDoAtlas) == null)
            {
                var atlas = new SpriteAtlasAsset();
                atlas.Add(new[] { AssetDatabase.LoadAssetAtPath<Object>(PastaDoFundo) });
                SpriteAtlasAsset.Save(atlas, CaminhoDoAtlas);
                AssetDatabase.ImportAsset(CaminhoDoAtlas, ImportAssetOptions.ForceSynchronousImport);
            }
            var importador = (SpriteAtlasImporter)AssetImporter.GetAtPath(CaminhoDoAtlas);

            SpriteAtlasPackingSettings encaixe = importador.packingSettings;
            encaixe.enableRotation = false;
            encaixe.enableTightPacking = false;
            importador.packingSettings = encaixe;

            SpriteAtlasTextureSettings textura = importador.textureSettings;
            textura.filterMode = FilterMode.Point;
            textura.generateMipMaps = false;
            importador.textureSettings = textura;

            TextureImporterPlatformSettings plataforma = importador.GetPlatformSettings("DefaultTexturePlatform");
            plataforma.textureCompression = TextureImporterCompression.Uncompressed;
            importador.SetPlatformSettings(plataforma);
            importador.SaveAndReimport();
        }

        private static void Cortar(TextureImporter importador, Folha folha)
        {
            var fabrica = new SpriteDataProviderFactories();
            fabrica.Init();
            ISpriteEditorDataProvider dados = fabrica.GetSpriteEditorDataProviderFromObject(importador);
            dados.InitSpriteEditorDataProvider();
            importador.GetSourceTextureWidthAndHeight(out int larguraDaFolha, out int altura);

            SpriteRect[] atuais = dados.GetSpriteRects();
            var quadros = new SpriteRect[larguraDaFolha / folha.Largura];
            for (int i = 0; i < quadros.Length; i++)
            {
                string nome = $"{Path.GetFileNameWithoutExtension(folha.Caminho)}_{i}";
                // Reaproveita o quadro que já existe: um ID novo quebraria quem usa o sprite.
                SpriteRect quadro = System.Array.Find(atuais, atual => atual.name == nome)
                                    ?? new SpriteRect { name = nome, spriteID = GUID.Generate() };
                quadro.rect = new Rect(i * folha.Largura, 0f, folha.Largura, altura);
                quadro.alignment = folha.Pivo;
                quadros[i] = quadro;
            }
            dados.SetSpriteRects(quadros);

            var pares = new SpriteNameFileIdPair[quadros.Length];
            for (int i = 0; i < quadros.Length; i++)
            {
                pares[i] = new SpriteNameFileIdPair(quadros[i].name, quadros[i].spriteID);
            }
            dados.GetDataProvider<ISpriteNameFileIdDataProvider>().SetNameFileIdPairs(pares);
            dados.Apply();
        }
    }
}
