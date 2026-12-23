using DeepDiver.Cenario;
using DeepDiver.Combate;
using DeepDiver.Hud;
using DeepDiver.Jogador;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using static DeepDiver.EditorTools.PecasDaInterface;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta o HUD (DIVE-58, 35, 36 e 71): o Canvas, o painel da área segura, o combo, a vida, o oxigênio, os
    /// peixes e as pérolas, nas medidas de design/hud/base.py e do design/guia-de-design.md. Rode depois do Ligar
    /// profundidade e descida e do Ligar respiração. Reaproveita os objetos que já existem e não mexe no que
    /// não é dele.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarHud.MontarNaFaseTeste
    /// </summary>
    public static class MontarHud
    {
        private const string Pasta = "Hud";
        private const float Pixel = PixelDaArte.Unidades;

        // x, y, largura e altura em pixels da arte. A placa conta do canto de cima da área segura, num HUD
        // de 180 pixels de largura. A barra conta do canto da placa, e a parte cheia, do canto do trilho.
        private const float LarguraDoHud = 180f;
        private static readonly Vector2 PlacaDaVida = new Vector2(2f, 2f);
        private static readonly Rect PlacaDoOxigenio = new Rect(2f, 21f, 50f, 18f);
        // O x destas duas conta da borda direita. A dos peixes fica à esquerda da pausa, e a largura da das
        // pérolas é a do número com um algarismo.
        private static readonly Rect PlacaDosPeixes = new Rect(23f, 2f, 34f, 18f);
        private static readonly Rect PlacaDasPerolas = new Rect(2f, 21f, 28f, 18f);
        private static readonly Rect Placa = new Rect(60f, 2f, 61f, 37f);
        private static readonly Rect Trilho = new Rect(4f, 26f, 53f, 8f);
        private static readonly Rect Cheia = new Rect(1f, 1f, 51f, 6f);

        private static readonly Color Tinta = new Color32(0x1B, 0x1A, 0x33, 255);
        private static readonly Color Ouro = new Color32(0xFF, 0xB8, 0x4D, 255);
        private static readonly Color Apagado = new Color32(0x8F, 0xA3, 0xB8, 255);

        [MenuItem("DeepDiver/Cena/Montar HUD")]
        public static void MontarNaFaseTeste()
        {
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out _, out _))
            {
                return;
            }
            var combo = Object.FindAnyObjectByType<Combo>();
            var mergulhador = Object.FindAnyObjectByType<Mergulhador>();
            var fase = Object.FindAnyObjectByType<Fase>();
            var profundidade = Object.FindAnyObjectByType<ProfundidadeDaPartida>();
            var respiracao = Object.FindAnyObjectByType<Respiracao>();
            if (combo == null || mergulhador == null || fase == null || profundidade == null || respiracao == null)
            {
                Debug.LogError("[DeepDiver] Faltou na cena o Combo, o Mergulhador, a Fase, o ProfundidadeDaPartida ou a " +
                               "Respiracao (os dois últimos vêm dos menus DeepDiver > Cena > Ligar profundidade e " +
                               "descida e Ligar respiração). Nada foi alterado.");
                return;
            }
            RectTransform area = MontarArea();
            MontarCombo(area, combo);
            MontarVida(area, mergulhador.GetComponent<Vida>());
            MontarOxigenio(area, respiracao);
            MontarPeixes(area, profundidade);
            MontarPerolas(area, fase);
            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] HUD montado.");
        }

        private static RectTransform MontarArea()
        {
            GameObject raiz = MontarCanvas("Hud");
            RectTransform area = Filho(raiz.transform, "AreaSegura");
            Esticar(area, 0f);
            Obter<AreaSegura>(area.gameObject);
            return area;
        }

        // A placa e o que vai nela vêm da vida: o VidaNaTela acerta tudo no jogo (design/hud/coracoes.py).
        private static void MontarVida(RectTransform area, Vida vida)
        {
            Image placa = Peca(area, "Vida", "placa", Image.Type.Sliced);
            PorNoCanto(placa.rectTransform, new Rect(PlacaDaVida, Vector2.zero));
            // Os de antes do DIVE-78, uma imagem repetida para os cheios e outra para os vazios.
            foreach (string velho in new[] { "Cheios", "Vazios" })
            {
                Transform antigo = placa.transform.Find(velho);
                if (antigo != null)
                {
                    Object.DestroyImmediate(antigo.gameObject);
                }
            }
            var coracoes = new Image[5];
            for (int i = 0; i < coracoes.Length; i++)
            {
                coracoes[i] = Peca(placa.rectTransform, $"Coracao_{i + 1}", "coracao-cheio", Image.Type.Simple);
                coracoes[i].transform.SetSiblingIndex(i);
                PorNoCanto(coracoes[i].rectTransform, new Rect(1f, 1f, 16f, 16f));
            }
            RectTransform atual = Filho(placa.rectTransform, "Atual");
            RectTransform maxima = Filho(placa.rectTransform, "Maxima");
            PorNoCanto(atual, Rect.zero);
            PorNoCanto(maxima, Rect.zero);
            Image barra = Peca(placa.rectTransform, "Barra", "barra-10px", Image.Type.Simple);
            PorNoCanto(barra.rectTransform, new Rect(0f, 0f, 6f, 10f));

            var vidaNaTela = Obter<VidaNaTela>(placa.gameObject);
            var ajustes = new SerializedObject(vidaNaTela);
            ajustes.FindProperty("vida").objectReferenceValue = vida;
            PorLista(ajustes.FindProperty("coracoes"), coracoes);
            ajustes.FindProperty("cheio").objectReferenceValue = ImportarArte.Imagem($"{Pasta}/coracao-cheio");
            ajustes.FindProperty("vazio").objectReferenceValue = ImportarArte.Imagem($"{Pasta}/coracao-vazio");
            ajustes.FindProperty("barra").objectReferenceValue = barra;
            PorNumero(ajustes.FindProperty("atual"), atual, $"{Pasta}/numeros-10px", 2, 1, new Vector2(20f, 4f));
            PorNumero(ajustes.FindProperty("maxima"), maxima, $"{Pasta}/numeros-10px", 2, 1, new Vector2(20f, 4f));
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            vidaNaTela.Mostrar(vida.Maxima, vida.Maxima);
        }

        // Num Canvas só dela, como o combo: a barra muda muito mais que o resto do HUD.
        private static void MontarOxigenio(RectTransform area, Respiracao respiracao)
        {
            RectTransform lugar = Filho(area, "Oxigenio");
            PorNoCanto(lugar, PlacaDoOxigenio);
            Obter<Canvas>(lugar.gameObject);

            Image placa = Peca(lugar, "Placa", "placa", Image.Type.Sliced);
            Esticar(placa.rectTransform, 0f);
            Image aro = Peca(lugar, "Aro", "combo-aro", Image.Type.Sliced);
            Esticar(aro.rectTransform, Pixel);
            aro.enabled = false;
            Image bolha = Peca(lugar, "Bolha", "oxigenio-bolha-cheia", Image.Type.Simple);
            PorNoCanto(bolha.rectTransform, new Rect(0f, 1f, 16f, 16f));
            Image trilho = Peca(lugar, "Trilho", "oxigenio-trilho", Image.Type.Sliced);
            PorNoCanto(trilho.rectTransform, new Rect(16f, 4f, 33f, 10f));
            Image cheia = BarraCheia(lugar, "Cheia", "oxigenio-cheia", new Rect(16f, 4f, 33f, 10f));
            Image cheiaDoAlerta = BarraCheia(lugar, "CheiaDoAlerta", "oxigenio-cheia-alerta-1", new Rect(17f, 5f, 31f, 8f));
            cheiaDoAlerta.enabled = false;
            Image risco = Peca(lugar, "Risco", "oxigenio-risco", Image.Type.Simple);
            PorNoCanto(risco.rectTransform, new Rect(24f, 4f, 1f, 10f));

            var ajustes = new SerializedObject(Obter<OxigenioNaTela>(lugar.gameObject));
            ajustes.FindProperty("respiracao").objectReferenceValue = respiracao;
            ajustes.FindProperty("aro").objectReferenceValue = aro;
            ajustes.FindProperty("bolha").objectReferenceValue = bolha;
            ajustes.FindProperty("trilho").objectReferenceValue = trilho;
            ajustes.FindProperty("cheiaNormal").objectReferenceValue = cheia;
            ajustes.FindProperty("cheiaDoAlerta").objectReferenceValue = cheiaDoAlerta;
            ajustes.FindProperty("risco").objectReferenceValue = risco;
            ajustes.FindProperty("bolhaCheia").objectReferenceValue = Desenho("oxigenio-bolha-cheia");
            ajustes.FindProperty("bolhaVazia").objectReferenceValue = Desenho("oxigenio-bolha-vazia");
            ajustes.FindProperty("trilhoNormal").objectReferenceValue = Desenho("oxigenio-trilho");
            ajustes.FindProperty("trilhoDoAlerta").objectReferenceValue = Desenho("oxigenio-trilho-alerta");
            ajustes.FindProperty("alerta1").objectReferenceValue = Desenho("oxigenio-cheia-alerta-1");
            ajustes.FindProperty("alerta2").objectReferenceValue = Desenho("oxigenio-cheia-alerta-2");
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        private static Image BarraCheia(RectTransform pai, string nome, string sprite, Rect lugar)
        {
            Image cheia = Peca(pai, nome, sprite, Image.Type.Filled);
            PorNoCanto(cheia.rectTransform, lugar);
            cheia.fillMethod = Image.FillMethod.Horizontal;
            cheia.fillOrigin = (int)Image.OriginHorizontal.Left;
            return cheia;
        }

        private static Sprite Desenho(string nome) => ImportarArte.Imagem($"{Pasta}/{nome}");

        // O x da placa conta da borda direita da área segura.
        private static void PorNaDireita(RectTransform lugar, Rect pixels)
        {
            lugar.anchorMin = lugar.anchorMax = lugar.pivot = Vector2.one;
            lugar.anchoredPosition = -pixels.position * Pixel;
            lugar.sizeDelta = pixels.size * Pixel;
        }

        private static void MontarPeixes(RectTransform area, ProfundidadeDaPartida profundidade)
        {
            Image placa = Peca(area, "Peixes", "placa", Image.Type.Sliced);
            PorNaDireita(placa.rectTransform, PlacaDosPeixes);
            Image icone = Peca(placa.rectTransform, "Icone", "peixe", Image.Type.Simple);
            PorNoCanto(icone.rectTransform, new Rect(1f, 1f, 16f, 16f));

            var ajustes = new SerializedObject(Obter<PeixesNaTela>(placa.gameObject));
            ajustes.FindProperty("profundidade").objectReferenceValue = profundidade;
            PorNumero(ajustes.FindProperty("numero"), placa.rectTransform, $"{Pasta}/numeros-10px", 2, 1,
                new Vector2(18f, 4f));
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        private static void MontarPerolas(RectTransform area, Fase fase)
        {
            Image placa = Peca(area, "Perolas", "placa", Image.Type.Sliced);
            RectTransform lugar = placa.rectTransform;
            PorNaDireita(lugar, PlacaDasPerolas);
            Image icone = Peca(lugar, "Icone", "perola", Image.Type.Simple);
            PorNoCanto(icone.rectTransform, new Rect(1f, 1f, 16f, 16f));

            var ajustes = new SerializedObject(Obter<PerolasNaTela>(placa.gameObject));
            ajustes.FindProperty("fase").objectReferenceValue = fase;
            PorNumero(ajustes.FindProperty("numero"), lugar, $"{Pasta}/numeros-10px", 4, 1, new Vector2(19f, 4f));
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        private static void MontarCombo(RectTransform area, Combo combo)
        {
            RectTransform lugar = Filho(area, "Combo");
            lugar.anchorMin = lugar.anchorMax = lugar.pivot = new Vector2(0.5f, 1f);
            lugar.anchoredPosition = new Vector2(Placa.center.x - LarguraDoHud * 0.5f, -Placa.y) * Pixel;
            lugar.sizeDelta = Placa.size * Pixel;
            // Fora do jogo fica desligado: sem combo não há nada na tela.
            Obter<Canvas>(lugar.gameObject).enabled = false;

            Image placa = Peca(lugar, "Placa", "combo-nivel-1", Image.Type.Sliced);
            Esticar(placa.rectTransform, 0f);
            Image aro = Peca(lugar, "Aro", "combo-aro", Image.Type.Sliced);
            Esticar(aro.rectTransform, Pixel);
            aro.enabled = false;

            Image trilho = Peca(lugar, "Trilho", "barra-a-trilho", Image.Type.Simple);
            PorNoCanto(trilho.rectTransform, Trilho);
            Image cheia = BarraCheia(trilho.rectTransform, "Cheia", "barra-a-cheia-laranja", Cheia);

            // O ComboNaTela dá o lugar e o tamanho do "x" e dos algarismos conforme o número.
            Image vezes = Peca(lugar, "Vezes", "vezes-10px", Image.Type.Simple);
            PorNoCanto(vezes.rectTransform, vezes.sprite.rect);

            var ajustes = new SerializedObject(Obter<ComboNaTela>(lugar.gameObject));
            ajustes.FindProperty("combo").objectReferenceValue = combo;
            ajustes.FindProperty("config").objectReferenceValue =
                new SerializedObject(combo).FindProperty("config").objectReferenceValue;
            ajustes.FindProperty("placa").objectReferenceValue = placa;
            ajustes.FindProperty("aro").objectReferenceValue = aro;
            ajustes.FindProperty("barra").objectReferenceValue = cheia;
            ajustes.FindProperty("vezes").objectReferenceValue = vezes;
            PorNumero(ajustes.FindProperty("numero"), lugar, $"{Pasta}/numeros-20px", 2, 2, Vector2.zero);
            PorEstilo(ajustes.FindProperty("nivel1"), "combo-nivel-1", "laranja", Ouro);
            PorEstilo(ajustes.FindProperty("nivel2"), "combo-nivel-2", "creme", Tinta);
            PorEstilo(ajustes.FindProperty("nivel3"), "combo-nivel-3-a", "creme", Tinta);
            PorEstilo(ajustes.FindProperty("acerto"), "combo-acerto", "laranja", Tinta);
            PorEstilo(ajustes.FindProperty("fim"), "combo-fim", "laranja", Apagado);
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        private static void PorEstilo(SerializedProperty estilo, string placa, string barra, Color numero)
        {
            estilo.FindPropertyRelative("placa").objectReferenceValue = ImportarArte.Imagem($"{Pasta}/{placa}");
            estilo.FindPropertyRelative("barra").objectReferenceValue =
                ImportarArte.Imagem($"{Pasta}/barra-a-cheia-{barra}");
            estilo.FindPropertyRelative("numero").colorValue = numero;
        }

        private static Image Peca(RectTransform pai, string nome, string sprite, Image.Type tipo)
        {
            return PecasDaInterface.Peca(pai, nome, ImportarArte.Imagem($"{Pasta}/{sprite}"), tipo);
        }
    }
}
