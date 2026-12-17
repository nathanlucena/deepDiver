using DeepDiver.Cenario;
using DeepDiver.Combate;
using DeepDiver.Hud;
using DeepDiver.Jogador;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta o HUD (DIVE-58, 35 e 36): o Canvas, o painel da área segura, o combo, a vida, os peixes e as
    /// pérolas, nas medidas de design/hud/base.py. Reaproveita os objetos que já existem e não mexe no que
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
        private static readonly Rect PlacaDosPeixes = new Rect(2f, 21f, 37f, 18f);
        // O x desta conta da borda direita, e a largura é a do número com um algarismo.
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
            var peixes = Object.FindAnyObjectByType<PosicionadorDePeixes>();
            if (combo == null || mergulhador == null || fase == null || peixes == null)
            {
                Debug.LogError("[DeepDiver] Faltou o Combo, o Mergulhador, a Fase ou o PosicionadorDePeixes na cena. " +
                               "Nada foi alterado.");
                return;
            }
            RectTransform area = MontarArea();
            MontarCombo(area, combo);
            MontarVida(area, mergulhador.GetComponent<Vida>());
            MontarPeixes(area, peixes);
            MontarPerolas(area, fase);
            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] HUD montado.");
        }

        private static RectTransform MontarArea()
        {
            GameObject raiz = GameObject.Find("Hud");
            if (raiz == null)
            {
                raiz = new GameObject("Hud", typeof(RectTransform)) { layer = LayerMask.NameToLayer("UI") };
            }
            Obter<Canvas>(raiz).renderMode = RenderMode.ScreenSpaceOverlay;
            var escala = Obter<CanvasScaler>(raiz);
            escala.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            escala.referenceResolution = new Vector2(360f, 640f);
            escala.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight;
            escala.matchWidthOrHeight = 0f;
            // A arte tem 16 pixels por unidade: com 32, cada pixel dela vale 2 unidades do Canvas.
            escala.referencePixelsPerUnit = 16f * Pixel;

            RectTransform area = Filho(raiz.transform, "AreaSegura");
            Esticar(area, 0f);
            Obter<AreaSegura>(area.gameObject);
            return area;
        }

        // A largura da placa e a dos corações vêm da vida máxima: o VidaNaTela acerta as duas no jogo.
        private static void MontarVida(RectTransform area, Vida vida)
        {
            Image placa = Peca(area, "Vida", "placa", Image.Type.Sliced);
            Image cheios = Peca(placa.rectTransform, "Cheios", "coracao-cheio", Image.Type.Tiled);
            Image vazios = Peca(placa.rectTransform, "Vazios", "coracao-vazio", Image.Type.Tiled);
            PorNoCanto(placa.rectTransform, new Rect(PlacaDaVida, Vector2.zero));
            PorNoCanto(cheios.rectTransform, Rect.zero);
            PorNoCanto(vazios.rectTransform, Rect.zero);

            var vidaNaTela = Obter<VidaNaTela>(placa.gameObject);
            var ajustes = new SerializedObject(vidaNaTela);
            ajustes.FindProperty("vida").objectReferenceValue = vida;
            ajustes.FindProperty("cheios").objectReferenceValue = cheios;
            ajustes.FindProperty("vazios").objectReferenceValue = vazios;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            vidaNaTela.Mostrar(vida.Maxima, vida.Maxima);
        }

        private static void MontarPeixes(RectTransform area, PosicionadorDePeixes peixes)
        {
            Image placa = Peca(area, "Peixes", "placa", Image.Type.Sliced);
            PorNoCanto(placa.rectTransform, PlacaDosPeixes);
            Image icone = Peca(placa.rectTransform, "Icone", "peixe", Image.Type.Simple);
            PorNoCanto(icone.rectTransform, new Rect(2f, 1f, 16f, 16f));

            var ajustes = new SerializedObject(Obter<PeixesNaTela>(placa.gameObject));
            ajustes.FindProperty("peixes").objectReferenceValue = peixes;
            PorNumero(ajustes.FindProperty("numero"), placa.rectTransform, "numeros-10px", 2, 1, new Vector2(20f, 4f));
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        private static void MontarPerolas(RectTransform area, Fase fase)
        {
            Image placa = Peca(area, "Perolas", "placa", Image.Type.Sliced);
            RectTransform lugar = placa.rectTransform;
            lugar.anchorMin = lugar.anchorMax = lugar.pivot = Vector2.one;
            lugar.anchoredPosition = -PlacaDasPerolas.position * Pixel;
            lugar.sizeDelta = PlacaDasPerolas.size * Pixel;
            Image icone = Peca(lugar, "Icone", "perola", Image.Type.Simple);
            PorNoCanto(icone.rectTransform, new Rect(1f, 1f, 16f, 16f));

            var ajustes = new SerializedObject(Obter<PerolasNaTela>(placa.gameObject));
            ajustes.FindProperty("fase").objectReferenceValue = fase;
            PorNumero(ajustes.FindProperty("numero"), lugar, "numeros-10px", 4, 1, new Vector2(19f, 4f));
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
            Image cheia = Peca(trilho.rectTransform, "Cheia", "barra-a-cheia-laranja", Image.Type.Filled);
            PorNoCanto(cheia.rectTransform, Cheia);
            cheia.fillMethod = Image.FillMethod.Horizontal;
            cheia.fillOrigin = (int)Image.OriginHorizontal.Left;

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
            PorNumero(ajustes.FindProperty("numero"), lugar, "numeros-20px", 2, 2, Vector2.zero);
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

        // Na cena fica um zero à mostra. O jogo troca pelo número certo antes do primeiro quadro.
        private static void PorNumero(SerializedProperty numero, RectTransform placa, string folha, int quantidade,
            int espaco, Vector2 canto)
        {
            var numeros = new Sprite[10];
            for (int i = 0; i < numeros.Length; i++)
            {
                numeros[i] = ImportarArte.Quadro($"{Pasta}/{folha}", i);
            }
            var algarismos = new Image[quantidade];
            for (int i = 0; i < algarismos.Length; i++)
            {
                algarismos[i] = Peca(placa, $"Algarismo_{i + 1}", numeros[0], Image.Type.Simple);
                algarismos[i].enabled = i == 0;
                PorNoCanto(algarismos[i].rectTransform, new Rect(canto, numeros[0].rect.size));
            }
            PorLista(numero.FindPropertyRelative("algarismos"), algarismos);
            PorLista(numero.FindPropertyRelative("numeros"), numeros);
            numero.FindPropertyRelative("espaco").intValue = espaco;
        }

        private static void PorLista(SerializedProperty lista, Object[] itens)
        {
            lista.arraySize = itens.Length;
            for (int i = 0; i < itens.Length; i++)
            {
                lista.GetArrayElementAtIndex(i).objectReferenceValue = itens[i];
            }
        }

        private static Image Peca(RectTransform pai, string nome, string sprite, Image.Type tipo)
        {
            return Peca(pai, nome, ImportarArte.Imagem($"{Pasta}/{sprite}"), tipo);
        }

        private static Image Peca(RectTransform pai, string nome, Sprite sprite, Image.Type tipo)
        {
            var imagem = Obter<Image>(Filho(pai, nome).gameObject);
            imagem.sprite = sprite;
            imagem.type = tipo;
            // O InputGestos ignora o dedo que começa sobre a UI: ligado, isto criaria uma zona morta.
            imagem.raycastTarget = false;
            return imagem;
        }

        private static RectTransform Filho(Transform pai, string nome)
        {
            if (pai.Find(nome) is RectTransform existente)
            {
                return existente;
            }
            var objeto = new GameObject(nome, typeof(RectTransform)) { layer = pai.gameObject.layer };
            objeto.transform.SetParent(pai, false);
            return (RectTransform)objeto.transform;
        }

        private static T Obter<T>(GameObject objeto) where T : Component
        {
            return objeto.TryGetComponent(out T componente) ? componente : objeto.AddComponent<T>();
        }

        private static void Esticar(RectTransform lugar, float sobra)
        {
            lugar.anchorMin = Vector2.zero;
            lugar.anchorMax = Vector2.one;
            lugar.offsetMin = Vector2.one * -sobra;
            lugar.offsetMax = Vector2.one * sobra;
        }

        private static void PorNoCanto(RectTransform lugar, Rect pixels)
        {
            lugar.anchorMin = lugar.anchorMax = lugar.pivot = Vector2.up;
            lugar.anchoredPosition = new Vector2(pixels.x, -pixels.y) * Pixel;
            lugar.sizeDelta = pixels.size * Pixel;
        }
    }
}
