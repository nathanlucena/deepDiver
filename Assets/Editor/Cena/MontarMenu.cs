using DeepDiver.Audio;
using DeepDiver.Cenario;
using DeepDiver.Hud;
using DeepDiver.Interface;
using DeepDiver.Menu;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using static DeepDiver.EditorTools.PecasDaInterface;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta na praia o menu inicial (DIVE-39), o toque, o som e a passagem para a fase (DIVE-45), pelas
    /// medidas do menu.json, e põe a praia e a fase na lista do build. Reaproveita os objetos que já existem e não mexe
    /// no que não é dele. O Montar praia também não mexe no menu.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarMenu.Montar
    /// </summary>
    public static class MontarMenu
    {
        private const string Pasta = "Menu";
        private const string PastaDosSons = "Assets/Audio";
        private const string CaminhoConfigDoAudio = "Assets/Settings/ConfigAudio.asset";
        private const float Pixel = PixelDaArte.Unidades;
        private const int OrdemDaCortina = 100;

        [MenuItem("DeepDiver/Cena/Montar menu")]
        public static void Montar()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
            {
                return;
            }
            if (AssetDatabase.LoadAssetAtPath<SceneAsset>(MontarPraia.CaminhoCena) == null)
            {
                MontarPraia.Montar();
            }
            Scene cena = EditorSceneManager.OpenScene(MontarPraia.CaminhoCena, OpenSceneMode.Single);
            DadosDoMenu dados = DadosDoMenu.Ler();

            SaidaDeSom saida = MontarSom();
            GameObject canvas = MontarCanvas("Menu");
            AceitarToque(canvas);
            MenuInicial menu = MontarBloco(canvas.transform, dados, saida);

            MontarAbertura(menu, saida);

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            ConfigurarCenasDoBuild.Configurar();
            Debug.Log("[DeepDiver] Menu montado.");
        }

        // Os tempos e os quadros ficam como estão no Inspector: só as peças e as cores voltam.
        private static void MontarAbertura(MenuInicial menu, SaidaDeSom saida)
        {
            GameObject abertura = MontarCanvas("Abertura");
            // Por cima do menu, do HUD e do que mais a fase tiver.
            abertura.GetComponent<Canvas>().sortingOrder = OrdemDaCortina;

            RectTransform lugar = Filho(abertura.transform, "Cortina");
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

            ajustes = new SerializedObject(Obter<PassagemParaAFase>(abertura));
            ajustes.FindProperty("menu").objectReferenceValue = menu;
            ajustes.FindProperty("saida").objectReferenceValue = saida;
            ajustes.FindProperty("cortina").objectReferenceValue = cortina;
            ajustes.FindProperty("topete").objectReferenceValue = Object.FindAnyObjectByType<QuadrosUmaVez>();
            ajustes.FindProperty("mergulho").objectReferenceValue = Som("mergulho");
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        private static SaidaDeSom MontarSom()
        {
            GameObject objeto = GameObject.Find("Som");
            if (objeto == null)
            {
                objeto = new GameObject("Som");
            }
            AudioSource[] fontes = objeto.GetComponents<AudioSource>();
            AudioSource efeitos = fontes.Length > 0 ? fontes[0] : objeto.AddComponent<AudioSource>();
            AudioSource ambiente = fontes.Length > 1 ? fontes[1] : objeto.AddComponent<AudioSource>();
            efeitos.playOnAwake = false;
            ambiente.playOnAwake = false;

            var saida = Obter<SaidaDeSom>(objeto);
            var ajustes = new SerializedObject(saida);
            ajustes.FindProperty("config").objectReferenceValue =
                AssetDatabase.LoadAssetAtPath<ConfigAudio>(CaminhoConfigDoAudio);
            ajustes.FindProperty("saidaDosEfeitos").objectReferenceValue = efeitos;
            ajustes.FindProperty("saidaDoAmbiente").objectReferenceValue = ambiente;
            ajustes.FindProperty("ambiente").objectReferenceValue = Som("ambiente");
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            return saida;
        }

        private static MenuInicial MontarBloco(Transform canvas, DadosDoMenu dados, SaidaDeSom saida)
        {
            DadosDoMenu.Opcao desenho = dados.opcoes.A;

            // No centro da tela inteira, e não no da área segura: é o que mantém o bloco no céu.
            RectTransform bloco = Filho(canvas, "Bloco");
            bloco.anchorMin = bloco.anchorMax = new Vector2(0.5f, 0.5f);
            bloco.pivot = new Vector2(0.5f, 0f);
            bloco.anchoredPosition = Vector2.down * (dados.base_do_bloco_abaixo_do_centro_da_tela * Pixel);
            bloco.sizeDelta = new Vector2(dados.largura, desenho.altura) * Pixel;

            Image logo = Peca(bloco, "Logo", desenho.titulo.peca, Image.Type.Simple);
            PorNoCanto(logo.rectTransform, DadosDoMenu.Area(desenho.titulo.xywh));

            Botao jogar = MontarJogar(bloco, dados);

            Image painel = Peca(bloco, "Painel", "painel", Image.Type.Sliced);
            PorNoCanto(painel.rectTransform, DadosDoMenu.Area(desenho.painel));
            Image divisa = Peca(bloco, "Divisa", "divisa", Image.Type.Simple);
            PorNoCanto(divisa.rectTransform, DadosDoMenu.Area(desenho.divisa));

            ControleDeVolume efeitos = MontarVolume(bloco, "Efeitos", 0, desenho.volumes.efeitos, dados.numeros, saida);
            ControleDeVolume ambiente = MontarVolume(bloco, "Ambiente", 1, desenho.volumes.ambiente, dados.numeros, saida);

            Obter<CanvasGroup>(bloco.gameObject);
            var menu = Obter<MenuInicial>(bloco.gameObject);
            var ajustes = new SerializedObject(menu);
            ajustes.FindProperty("jogar").objectReferenceValue = jogar;
            PorLista(ajustes.FindProperty("volumes"), new Object[] { efeitos, ambiente });
            ajustes.FindProperty("tempoParaSumir").floatValue = dados.sumir.segundos;
            ajustes.FindProperty("subida").intValue = dados.sumir.sobe;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            return menu;
        }

        private static Botao MontarJogar(RectTransform bloco, DadosDoMenu dados)
        {
            DadosDoMenu.Jogar desenho = dados.opcoes.A.jogar;
            Rect area = DadosDoMenu.Area(desenho.botao);
            Image imagem = Peca(bloco, "Jogar", "botao-normal", Image.Type.Sliced);
            PorNoCanto(imagem.rectTransform, area);
            AceitarToqueEm(imagem, area, DadosDoMenu.Area(desenho.toque));

            Image texto = Peca(imagem.rectTransform, "Texto", "jogar", Image.Type.Simple);
            PorNoCanto(texto.rectTransform, Dentro(area, desenho.texto));

            var botao = Obter<Botao>(imagem.gameObject);
            var ajustes = new SerializedObject(botao);
            ajustes.FindProperty("normal").objectReferenceValue = imagem.sprite;
            ajustes.FindProperty("pressionado").objectReferenceValue = Imagem("botao-pressionado");
            ajustes.FindProperty("conteudo").objectReferenceValue = texto.rectTransform;
            ajustes.FindProperty("descida").floatValue = dados.jogar_pressionado_desce * Pixel;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            return botao;
        }

        // O nome, em minúsculas, é o do rótulo e o do ícone. A ordem é a do enum do ControleDeVolume.
        private static ControleDeVolume MontarVolume(RectTransform bloco, string nome, int ordem,
            DadosDoMenu.Volume desenho, DadosDoMenu.Numeros numeros, SaidaDeSom saida)
        {
            string peca = nome.ToLowerInvariant();
            Rect area = DadosDoMenu.Area(desenho.trilho);
            Image trilho = Peca(bloco, nome, "trilho", Image.Type.Sliced);
            RectTransform lugar = trilho.rectTransform;
            PorNoCanto(lugar, area);
            AceitarToqueEm(trilho, area, DadosDoMenu.Area(desenho.toque));

            Image rotulo = Peca(lugar, "Rotulo", peca, Image.Type.Simple);
            PorNoCanto(rotulo.rectTransform, Dentro(area, desenho.rotulo));
            Image icone = Peca(lugar, "Icone", $"som-{peca}", Image.Type.Simple);
            PorNoCanto(icone.rectTransform, Dentro(area, desenho.icone));
            Image cheia = Peca(lugar, "Cheia", "cheia", Image.Type.Sliced);
            PorNoCanto(cheia.rectTransform, new Rect(1f, 1f, 0f, 0f));
            Image punho = Peca(lugar, "Punho", "punho-normal", Image.Type.Simple);
            PorNoCanto(punho.rectTransform, Rect.zero);
            Image porcento = PecasDaInterface.Peca(lugar, "Porcento",
                ImportarArte.Quadro($"{Pasta}/numeros-7px", 10), Image.Type.Simple);
            PorNoCanto(porcento.rectTransform, Rect.zero);

            var controle = Obter<ControleDeVolume>(trilho.gameObject);
            var ajustes = new SerializedObject(controle);
            ajustes.FindProperty("saida").objectReferenceValue = saida;
            ajustes.FindProperty("som").enumValueIndex = ordem;
            // O ambiente já está tocando. Para os efeitos, um som curto mostra o volume novo.
            ajustes.FindProperty("amostra").objectReferenceValue = ordem == 0 ? Som("perola") : null;
            ajustes.FindProperty("cheia").objectReferenceValue = cheia;
            ajustes.FindProperty("punho").objectReferenceValue = punho;
            ajustes.FindProperty("icone").objectReferenceValue = icone;
            ajustes.FindProperty("porcento").objectReferenceValue = porcento;
            PorNumero(ajustes.FindProperty("numero"), lugar, $"{Pasta}/numeros-7px", 3, 0, Vector2.zero);
            ajustes.FindProperty("punhoNormal").objectReferenceValue = punho.sprite;
            ajustes.FindProperty("punhoArrastado").objectReferenceValue = Imagem("punho-arrastado");
            ajustes.FindProperty("iconeNormal").objectReferenceValue = icone.sprite;
            ajustes.FindProperty("iconeMudo").objectReferenceValue = Imagem($"som-{peca}-mudo");
            ajustes.FindProperty("corNormal").colorValue = Cor(numeros.cor);
            ajustes.FindProperty("corArrastando").colorValue = Cor(numeros.cor_arrastando);
            ajustes.FindProperty("fimDoNumero").vector2IntValue = new Vector2Int(
                desenho.numero_direita[0] - desenho.trilho[0], desenho.numero_direita[1] - desenho.trilho[1]);
            ajustes.ApplyModifiedPropertiesWithoutUndo();

            var config = new SerializedObject(saida).FindProperty("config").objectReferenceValue as ConfigAudio;
            controle.Mostrar(Mathf.RoundToInt(100f * (ordem == 0 ? config.VolumeDosEfeitos : config.VolumeDoAmbiente)));
            return controle;
        }

        // A área do dedo pode ser maior que a peça: o que passa dela entra como margem negativa.
        private static void AceitarToqueEm(Image peca, Rect area, Rect toque)
        {
            peca.raycastTarget = true;
            peca.raycastPadding = new Vector4(toque.xMin - area.xMin, area.yMax - toque.yMax,
                area.xMax - toque.xMax, toque.yMin - area.yMin) * Pixel;
        }

        private static Rect Dentro(Rect area, int[] xywh)
        {
            Rect peca = DadosDoMenu.Area(xywh);
            peca.position -= area.position;
            return peca;
        }

        private static Color Cor(string codigo)
        {
            ColorUtility.TryParseHtmlString(codigo, out Color cor);
            return cor;
        }

        private static Image Peca(Transform pai, string nome, string sprite, Image.Type tipo)
        {
            return PecasDaInterface.Peca(pai, nome, Imagem(sprite), tipo);
        }

        private static Sprite Imagem(string nome) => ImportarArte.Imagem($"{Pasta}/{nome}");

        private static AudioClip Som(string nome) =>
            AssetDatabase.LoadAssetAtPath<AudioClip>($"{PastaDosSons}/{nome}.wav");
    }
}
