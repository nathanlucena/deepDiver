using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.U2D;
using UnityEditor.U2D.Sprites;
using UnityEngine;
using UnityEngine.U2D;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Configura a importação da pixel art: 16 pixels por unidade (32 no mergulhador, nas armas, nos
    /// peixes, nos outros inimigos, no cenário, no fundo da fase, na praia e no navio, desenhados em escala 2), Point,
    /// sem compressão, corta as folhas em quadros e junta as peças do fundo, as da praia, as do HUD, as do menu e as
    /// das telas em atlas.
    /// Rode depois de acrescentar uma imagem ou de mudar o número de quadros.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.ImportarArte.Importar
    /// </summary>
    public static class ImportarArte
    {
        public const string PastaSprites = "Assets/Sprites";
        private const int PixelsPorUnidade = 16;

        // O mergulhador, as armas, os peixes, os outros inimigos, o cenário, o fundo da fase, a praia e o navio são
        // desenhados com 2 pixels da imagem para cada pixel do jogo: com 32 por unidade, ocupam no mundo o mesmo
        // lugar que ocupariam a 16.
        private const int PixelsPorUnidadeDobrado = PixelsPorUnidade * 2;

        // As peças de cada uma destas pastas vão para uma textura só, para a Unity desenhá-las juntas.
        private static readonly string[] PastasComAtlas = { "Mar", "Praia", "Hud", "Menu", "Telas" };

        // As peças das telas que não precisam entrar na lista de folhas: basta o nome começar assim.
        // carta-: cartas do baú (DIVE-77); loja-: loja (DIVE-82); tela-: menu, som e derrota (DIVE-86).
        private static readonly string[] PrefixosDasTelas = { "carta-", "loja-", "tela-" };

        // Delas, só estas têm borda de 9-slice: as do bloco nove_fatias dos arquivos JSON.
        private static readonly Dictionary<string, int> BordasDasTelas = new Dictionary<string, int>
        {
            { "loja-linha", 2 }, { "loja-cartao-em-uso", 2 }, { "loja-aba-ativa", 3 }, { "loja-aba-parada", 3 },
            { "loja-aba-pressionada", 4 }, { "loja-compra-desabilitada", 3 }, { "tela-selo", 3 },
        };

        private readonly struct Folha
        {
            public readonly string Caminho;
            public readonly int Largura;
            public readonly int Altura;
            public readonly int Total;
            public readonly int PixelsPorUnidade;
            public readonly SpriteAlignment Pivo;
            public readonly Vector2 PivoLivre;
            public readonly int Borda;
            public readonly bool Justo;

            /// <summary>
            /// Largura e altura são as de cada quadro, em pixels. Com largura 0, a imagem inteira é um sprite só;
            /// com altura 0, a folha tem uma linha só. Em várias linhas, os quadros são numerados da esquerda para
            /// a direita e de cima para baixo, e total diz quantos existem (0 = todas as casas da grade). Borda é
            /// a do 9-slice, igual nos quatro lados. Justo tira de cada quadro as colunas vazias da direita. PivoLivre, em
            /// partes da imagem de 0 a 1, só vale com o pivô Custom e a imagem inteira.
            /// </summary>
            public Folha(string caminho, int largura = 0, SpriteAlignment pivo = SpriteAlignment.Center,
                int borda = 0, bool justo = false, int altura = 0, int total = 0,
                int pixelsPorUnidade = ImportarArte.PixelsPorUnidade,
                Vector2 pivoLivre = default)
            {
                Caminho = $"{PastaSprites}/{caminho}.png";
                Largura = largura;
                Altura = altura;
                Total = total;
                PixelsPorUnidade = pixelsPorUnidade;
                Pivo = pivo;
                PivoLivre = pivoLivre;
                Borda = borda;
                Justo = justo;
            }
        }

        private static readonly Folha[] Folhas =
        {
            new Folha("Cenario/tile-piso", 32, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Cenario/tile-parede", 16, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Cenario/base-rocha", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Cenario/alga-balanco", 16, SpriteAlignment.BottomCenter,
                pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Cenario/coral", 0, SpriteAlignment.BottomCenter,
                pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/ceu-e-mar", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/nuvem-1", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/nuvem-2", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/nuvem-3", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/nuvem-4", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/nuvens-do-horizonte", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/ilha", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/brilhos-do-mar", 360, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/raio-fino", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/raio-largo", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/espuma", 184, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/areia", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/capim-do-recife", 32, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/cardume-da-praia", 84, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Praia/coqueiro", 120, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Navio/navio", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Navio/navio-surgindo-folha", 192, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Navio/bau", pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Navio/bau-brilho-folha", 52, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Personagens/mergulhador", 120, altura: 88, total: 23,
                pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Personagens/mergulhador-praia", 120, altura: 88, total: 9,
                pixelsPorUnidade: PixelsPorUnidadeDobrado),
            // As armas na mão. O pivô é o pivo_px do pixel-art/armas/armas.json, no lugar do centro da faca antiga.
            new Folha("Personagens/arpao-de-madeira", pivo: SpriteAlignment.Custom,
                pixelsPorUnidade: PixelsPorUnidadeDobrado, pivoLivre: new Vector2(19f / 34f, 0.5f)),
            new Folha("Personagens/arpao-de-ferro", pivo: SpriteAlignment.Custom,
                pixelsPorUnidade: PixelsPorUnidadeDobrado, pivoLivre: new Vector2(19f / 34f, 0.5f)),
            new Folha("Personagens/tridente-de-netuno", pivo: SpriteAlignment.Custom,
                pixelsPorUnidade: PixelsPorUnidadeDobrado, pivoLivre: new Vector2(21f / 55f, 0.5f)),
            new Folha("Personagens/peixe-passivo", 64, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Personagens/peixe-agressivo", 80, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Personagens/peixe-espada", 136, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Personagens/alga-que-puxa", 64, SpriteAlignment.BottomCenter,
                pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Personagens/baiacu", 160, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Personagens/enguia", 128, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Personagens/choque-da-enguia", 64, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Personagens/tubarao", 192, pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Personagens/rosto-do-tubarao", 64, SpriteAlignment.LeftCenter,
                pixelsPorUnidade: PixelsPorUnidadeDobrado),
            new Folha("Personagens/escudo-da-bolha", 40),
            new Folha("Telas/icones-das-cartas", 16),
            // 6 itens em linhas, 3 níveis em colunas: o quadro do item i no nível n é i * 3 + n - 1 (DIVE-81).
            new Folha("Telas/itens-da-loja", 16, altura: 16),
            new Folha("Coletaveis/perola"),
            new Folha("Coletaveis/bolha-grande-folha", 20),
            new Folha("Coletaveis/bolha-estouro-folha", 32),
            new Folha("Coletaveis/coracao-drop"),
            new Folha("Efeitos/bolhas", 8),
            new Folha("Efeitos/falta-de-ar-folha", 6),
            new Folha("Hud/combo-nivel-1", borda: 3),
            new Folha("Hud/combo-nivel-2", borda: 3),
            new Folha("Hud/combo-nivel-3-a", borda: 4),
            new Folha("Hud/combo-acerto", borda: 3),
            new Folha("Hud/combo-fim", borda: 3),
            new Folha("Hud/combo-aro", borda: 3),
            new Folha("Hud/barra-a-trilho"),
            new Folha("Hud/barra-a-cheia-laranja"),
            new Folha("Hud/barra-a-cheia-creme"),
            new Folha("Hud/numeros-20px", 14, justo: true),
            new Folha("Hud/vezes-10px"),
            new Folha("Hud/barra-10px"),
            new Folha("Hud/placa", borda: 3),
            new Folha("Hud/coracao-cheio"),
            new Folha("Hud/coracao-vazio"),
            new Folha("Hud/peixe"),
            new Folha("Hud/perola"),
            new Folha("Hud/numeros-10px", 7, justo: true),
            new Folha("Hud/oxigenio-bolha-cheia"),
            new Folha("Hud/oxigenio-bolha-vazia"),
            new Folha("Hud/oxigenio-trilho"),
            new Folha("Hud/oxigenio-trilho-alerta", borda: 1),
            new Folha("Hud/oxigenio-cheia"),
            new Folha("Hud/oxigenio-cheia-alerta-1"),
            new Folha("Hud/oxigenio-cheia-alerta-2"),
            new Folha("Hud/oxigenio-risco"),
            new Folha("Menu/logo-a"),
            new Folha("Menu/botao-normal", borda: 3),
            new Folha("Menu/botao-pressionado", borda: 4),
            new Folha("Menu/jogar"),
            new Folha("Menu/painel", borda: 2),
            new Folha("Menu/divisa"),
            new Folha("Menu/efeitos"),
            new Folha("Menu/ambiente"),
            new Folha("Menu/som-efeitos"),
            new Folha("Menu/som-efeitos-mudo"),
            new Folha("Menu/som-ambiente"),
            new Folha("Menu/som-ambiente-mudo"),
            new Folha("Menu/trilho", borda: 2),
            new Folha("Menu/cheia", borda: 1),
            new Folha("Menu/punho-normal"),
            new Folha("Menu/punho-arrastado"),
            new Folha("Menu/numeros-7px", 5),
            new Folha("Telas/pausa-normal"),
            new Folha("Telas/pausa-pressionado"),
            new Folha("Telas/botao-azul-normal", borda: 3),
            new Folha("Telas/botao-azul-pressionado", borda: 4),
            new Folha("Telas/titulo-pausa"),
            new Folha("Telas/aviso-1"),
            new Folha("Telas/aviso-2"),
            new Folha("Telas/aviso-3"),
            new Folha("Telas/texto-continuar-escuro"),
            new Folha("Telas/texto-recomecar-claro"),
            new Folha("Telas/texto-menu-claro"),
            new Folha("Telas/titulo-parabens"),
            new Folha("Telas/frase-vitoria-a"),
            new Folha("Telas/rotulo-perolas-da-fase"),
            new Folha("Telas/rotulo-total-guardado"),
            new Folha("Telas/texto-jogar-de-novo-escuro"),
            new Folha("Telas/mais-10px"),
            new Folha("Telas/numeros-10px", 7, justo: true),
            new Folha("Telas/titulo-que-pena"),
            new Folha("Telas/frase-derrota-a"),
            new Folha("Telas/texto-recomecar-escuro"),
            new Folha("Telas/titulo-tesouro"),
        };

        [MenuItem("DeepDiver/Arte/Configurar importação")]
        public static void Importar()
        {
            foreach (Folha folha in Folhas)
            {
                ImportarSprite(folha);
            }
            // O fundo da fase (DIVE-110): as fatias e os raios são um desenho só, e as peças que se mexem, folhas com
            // a largura do quadro no panoramas.json.
            var fundo = new DadosDoFundo();
            foreach (string caminho in Directory.GetFiles($"{PastaSprites}/Mar", "*.png"))
            {
                string nome = Path.GetFileNameWithoutExtension(caminho);
                ImportarSprite(new Folha($"Mar/{nome}", fundo.LarguraDoQuadro(nome),
                    pixelsPorUnidade: PixelsPorUnidadeDobrado));
            }
            foreach (string prefixo in PrefixosDasTelas)
            {
                foreach (string caminho in Directory.GetFiles($"{PastaSprites}/Telas", $"{prefixo}*.png"))
                {
                    string nome = Path.GetFileNameWithoutExtension(caminho);
                    ImportarSprite(new Folha($"Telas/{nome}", borda: BordasDasTelas.GetValueOrDefault(nome)));
                }
            }
            foreach (string pasta in PastasComAtlas)
            {
                MontarAtlas(pasta);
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
            importador.spritePixelsPerUnit = folha.PixelsPorUnidade;
            importador.filterMode = FilterMode.Point;
            importador.textureCompression = TextureImporterCompression.Uncompressed;
            importador.mipmapEnabled = false;
            // Folha maior que o limite padrão (2048) seria reduzida e perderia os pixels.
            importador.GetSourceTextureWidthAndHeight(out int larguraDaImagem, out int alturaDaImagem);
            importador.maxTextureSize = Mathf.Max(2048, Mathf.NextPowerOfTwo(Mathf.Max(larguraDaImagem, alturaDaImagem)));
            var ajustes = new TextureImporterSettings();
            importador.ReadTextureSettings(ajustes);
            ajustes.spriteMeshType = SpriteMeshType.FullRect;
            ajustes.spriteAlignment = (int)folha.Pivo;
            if (folha.Pivo == SpriteAlignment.Custom)
            {
                ajustes.spritePivot = folha.PivoLivre;
            }
            ajustes.spriteBorder = Vector4.one * folha.Borda;
            importador.SetTextureSettings(ajustes);
            if (folha.Largura > 0)
            {
                Cortar(importador, folha);
            }
            importador.SaveAndReimport();
        }

        // O atlas aponta para a pasta: imagem nova nela entra sozinha.
        private static void MontarAtlas(string nome)
        {
            string pasta = $"{PastaSprites}/{nome}";
            string caminho = $"{pasta}/{nome}.spriteatlasv2";
            if (AssetImporter.GetAtPath(caminho) == null)
            {
                var atlas = new SpriteAtlasAsset();
                atlas.Add(new[] { AssetDatabase.LoadAssetAtPath<Object>(pasta) });
                SpriteAtlasAsset.Save(atlas, caminho);
                AssetDatabase.ImportAsset(caminho, ImportAssetOptions.ForceSynchronousImport);
            }
            var importador = (SpriteAtlasImporter)AssetImporter.GetAtPath(caminho);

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
            Color32[] pixels = folha.Justo ? LerPixels(folha.Caminho) : null;

            SpriteRect[] atuais = dados.GetSpriteRects();
            int alturaDoQuadro = folha.Altura > 0 ? folha.Altura : altura;
            int colunasDaGrade = larguraDaFolha / folha.Largura;
            int casas = colunasDaGrade * (altura / alturaDoQuadro);
            var quadros = new SpriteRect[folha.Total > 0 ? Mathf.Min(folha.Total, casas) : casas];
            for (int i = 0; i < quadros.Length; i++)
            {
                string nome = $"{Path.GetFileNameWithoutExtension(folha.Caminho)}_{i}";
                // Reaproveita o quadro que já existe: um ID novo quebraria quem usa o sprite.
                SpriteRect quadro = System.Array.Find(atuais, atual => atual.name == nome)
                                    ?? new SpriteRect { name = nome, spriteID = GUID.Generate() };
                int coluna = i % colunasDaGrade;
                int linha = i / colunasDaGrade;
                int largura = folha.Largura;
                while (folha.Justo && largura > 1
                       && ColunaVazia(pixels, larguraDaFolha, coluna * folha.Largura + largura - 1))
                {
                    largura--;
                }
                // A linha 0 é a de cima da imagem; no SpriteRect, o y conta de baixo para cima.
                quadro.rect = new Rect(coluna * folha.Largura, altura - (linha + 1) * alturaDoQuadro,
                    largura, alturaDoQuadro);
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

        // Lê do arquivo: a textura importada não deixa ler os pixels.
        private static Color32[] LerPixels(string caminho)
        {
            var textura = new Texture2D(2, 2);
            textura.LoadImage(File.ReadAllBytes(caminho));
            Color32[] pixels = textura.GetPixels32();
            Object.DestroyImmediate(textura);
            return pixels;
        }

        private static bool ColunaVazia(Color32[] pixels, int largura, int coluna)
        {
            for (int i = coluna; i < pixels.Length; i += largura)
            {
                if (pixels[i].a > 0)
                {
                    return false;
                }
            }
            return true;
        }
    }
}
