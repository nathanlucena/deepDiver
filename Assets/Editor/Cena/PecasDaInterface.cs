using DeepDiver.Hud;
using DeepDiver.Interface;
using UnityEditor;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// O que os montadores de tela têm em comum: o Canvas na escala da pixel art, as peças e o toque. Tudo
    /// reaproveita o objeto que já existe. Medidas em pixels da arte, do canto de cima à esquerda do pai.
    /// </summary>
    public static class PecasDaInterface
    {
        private const float Pixel = PixelDaArte.Unidades;

        // Por cima do menu, do HUD, das telas e do que mais a cena tiver.
        private const int OrdemDaCortina = 100;

        /// <summary>Canvas por cima de tudo, com 180 pixels da arte de largura em qualquer tela.</summary>
        public static GameObject MontarCanvas(string nome)
        {
            GameObject raiz = GameObject.Find(nome);
            if (raiz == null)
            {
                raiz = new GameObject(nome, typeof(RectTransform)) { layer = LayerMask.NameToLayer("UI") };
            }
            Obter<Canvas>(raiz).renderMode = RenderMode.ScreenSpaceOverlay;
            var escala = Obter<CanvasScaler>(raiz);
            escala.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            escala.referenceResolution = new Vector2(360f, 640f);
            escala.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight;
            escala.matchWidthOrHeight = 0f;
            // A arte tem 16 pixels por unidade: com 32, cada pixel dela vale 2 unidades do Canvas.
            escala.referencePixelsPerUnit = 16f * Pixel;
            return raiz;
        }

        /// <summary>
        /// Deixa o Canvas receber toque e põe na cena o EventSystem, com o Input System novo. Só as peças com
        /// Raycast Target recebem: as outras continuam deixando o deslize passar.
        /// </summary>
        public static void AceitarToque(GameObject canvas)
        {
            Obter<GraphicRaycaster>(canvas);
            var eventos = Object.FindAnyObjectByType<EventSystem>(FindObjectsInactive.Include);
            if (eventos == null)
            {
                eventos = new GameObject("EventSystem").AddComponent<EventSystem>();
            }
            Obter<InputSystemUIInputModule>(eventos.gameObject);
        }

        /// <summary>
        /// A cortina de água, desligada, num Canvas só dela por cima de tudo. As cores voltam; os tempos ficam
        /// como estão no Inspector.
        /// </summary>
        public static Cortina MontarCortina(GameObject canvas)
        {
            canvas.GetComponent<Canvas>().sortingOrder = OrdemDaCortina;
            RectTransform lugar = Filho(canvas.transform, "Cortina");
            lugar.anchorMin = lugar.pivot = Vector2.zero;
            lugar.anchorMax = Vector2.right;
            lugar.sizeDelta = lugar.anchoredPosition = Vector2.zero;
            var cortina = Obter<Cortina>(lugar.gameObject);
            cortina.color = Cor("#3f9fd0");
            cortina.raycastTarget = false;
            var ajustes = new SerializedObject(cortina);
            ajustes.FindProperty("corDaEspuma").colorValue = Cor("#a5ecec");
            ajustes.FindProperty("corDaFaixa").colorValue = Cor("#63bde0");
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            cortina.enabled = false;
            return cortina;
        }

        /// <summary>
        /// Deixa a peça receber o dedo. A área do dedo pode ser maior que a peça: o que passa dela entra como
        /// margem negativa. As duas em pixels da arte, no mesmo pai.
        /// </summary>
        public static void AceitarToqueEm(Image peca, Rect area, Rect toque)
        {
            peca.raycastTarget = true;
            peca.raycastPadding = new Vector4(toque.xMin - area.xMin, area.yMax - toque.yMax,
                area.xMax - toque.xMax, toque.yMin - area.yMin) * Pixel;
        }

        /// <summary>Retângulo x, y, largura e altura de uma lista do JSON, em pixels da arte.</summary>
        public static Rect Area(int[] xywh) => new Rect(xywh[0], xywh[1], xywh[2], xywh[3]);

        /// <summary>O retângulo do JSON contado a partir do canto da área, para pôr a peça dentro dela.</summary>
        public static Rect Dentro(Rect area, int[] xywh)
        {
            Rect peca = Area(xywh);
            peca.position -= area.position;
            return peca;
        }

        public static Color Cor(string codigo)
        {
            ColorUtility.TryParseHtmlString(codigo, out Color cor);
            return cor;
        }

        public static Image Peca(Transform pai, string nome, Sprite sprite, Image.Type tipo)
        {
            var imagem = Obter<Image>(Filho(pai, nome).gameObject);
            imagem.sprite = sprite;
            imagem.type = tipo;
            // O InputGestos ignora o dedo que começa sobre a UI: ligado, isto criaria uma zona morta.
            imagem.raycastTarget = false;
            return imagem;
        }

        public static RectTransform Filho(Transform pai, string nome)
        {
            if (pai.Find(nome) is RectTransform existente)
            {
                return existente;
            }
            var objeto = new GameObject(nome, typeof(RectTransform)) { layer = pai.gameObject.layer };
            objeto.transform.SetParent(pai, false);
            return (RectTransform)objeto.transform;
        }

        public static T Obter<T>(GameObject objeto) where T : Component
        {
            return objeto.TryGetComponent(out T componente) ? componente : objeto.AddComponent<T>();
        }

        public static void Esticar(RectTransform lugar, float sobra)
        {
            lugar.anchorMin = Vector2.zero;
            lugar.anchorMax = Vector2.one;
            lugar.offsetMin = Vector2.one * -sobra;
            lugar.offsetMax = Vector2.one * sobra;
        }

        public static void PorNoCanto(RectTransform lugar, Rect pixels)
        {
            lugar.anchorMin = lugar.anchorMax = lugar.pivot = Vector2.up;
            lugar.anchoredPosition = new Vector2(pixels.x, -pixels.y) * Pixel;
            lugar.sizeDelta = pixels.size * Pixel;
        }

        /// <summary>
        /// Monta os algarismos de um NumeroNaTela. Na cena fica um zero à mostra, e o jogo troca pelo número
        /// certo antes do primeiro quadro.
        /// </summary>
        public static void PorNumero(SerializedProperty numero, RectTransform pai, string folha, int quantidade,
            int espaco, Vector2 canto)
        {
            var numeros = new Sprite[10];
            for (int i = 0; i < numeros.Length; i++)
            {
                numeros[i] = ImportarArte.Quadro(folha, i);
            }
            var algarismos = new Image[quantidade];
            for (int i = 0; i < algarismos.Length; i++)
            {
                algarismos[i] = Peca(pai, $"Algarismo_{i + 1}", numeros[0], Image.Type.Simple);
                algarismos[i].enabled = i == 0;
                PorNoCanto(algarismos[i].rectTransform, new Rect(canto, numeros[0].rect.size));
            }
            PorLista(numero.FindPropertyRelative("algarismos"), algarismos);
            PorLista(numero.FindPropertyRelative("numeros"), numeros);
            numero.FindPropertyRelative("espaco").intValue = espaco;
        }

        public static void PorLista(SerializedProperty lista, Object[] itens)
        {
            lista.arraySize = itens.Length;
            for (int i = 0; i < itens.Length; i++)
            {
                lista.GetArrayElementAtIndex(i).objectReferenceValue = itens[i];
            }
        }
    }
}
