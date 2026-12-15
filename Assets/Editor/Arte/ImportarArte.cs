using System.IO;
using UnityEditor;
using UnityEditor.U2D.Sprites;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Configura a importação da pixel art: 16 pixels por unidade, Point, sem compressão, e corta as
    /// folhas em quadros. Rode depois de acrescentar uma imagem ou de mudar o número de quadros.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.ImportarArte.Importar
    /// </summary>
    public static class ImportarArte
    {
        public const string PastaSprites = "Assets/Sprites";
        private const int PixelsPorUnidade = 16;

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
            new Folha("Cenario/tile-areia", 16),
            new Folha("Cenario/tile-areia-concha"),
            new Folha("Cenario/tile-rocha", 16),
            new Folha("Cenario/alga-balanco", 8, SpriteAlignment.BottomCenter),
            new Folha("Cenario/coral", 0, SpriteAlignment.BottomCenter),
            new Folha("Cenario/fundo-andar-1"),
            new Folha("Cenario/fundo-andar-2"),
            new Folha("Cenario/fundo-andar-3"),
            new Folha("Cenario/fundo-andar-4"),
            new Folha("Cenario/raio-fino"),
            new Folha("Cenario/raio-largo"),
            new Folha("Personagens/mergulhador", 32),
            new Folha("Personagens/faca"),
            new Folha("Personagens/peixe-passivo", 20),
            new Folha("Personagens/peixe-agressivo", 20),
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
