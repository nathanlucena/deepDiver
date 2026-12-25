using DeepDiver.Audio;
using DeepDiver.Cenario;
using DeepDiver.Hud;
using DeepDiver.Interface;
using DeepDiver.Menu;
using DeepDiver.Telas;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using static DeepDiver.EditorTools.PecasDaInterface;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta na praia o menu inicial com o painel de som (DIVE-39 e 87), o toque, o som e a passagem para a
    /// fase (DIVE-45), pelas medidas do menu-s12.json e do menu.json, e põe a praia e a fase na lista do build. Reaproveita os objetos que já existem e não mexe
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

        // Por cima do menu e por baixo da cortina da abertura, como a loja.
        private const int OrdemDoPainel = 10;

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
            Cortina cortina = MontarCortina(abertura);

            var ajustes = new SerializedObject(Obter<PassagemParaAFase>(abertura));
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
            DadosDoMenuEDerrota m = DadosDoMenuEDerrota.Ler();

            // No centro da tela inteira, e não no da área segura: é o que mantém o bloco no céu.
            RectTransform bloco = Filho(canvas, "Bloco");
            bloco.anchorMin = bloco.anchorMax = new Vector2(0.5f, 0.5f);
            bloco.pivot = new Vector2(0.5f, 0f);
            bloco.anchoredPosition = Vector2.down * (m.menu_base_abaixo_do_centro * Pixel);
            bloco.sizeDelta = new Vector2(m.menu_largura, m.menu_altura) * Pixel;
            // Os volumes ficavam aqui antes do painel de som (DIVE-87).
            foreach (string antigo in new[] { "Painel", "Divisa", "Efeitos", "Ambiente" })
            {
                Transform peca = bloco.Find(antigo);
                if (peca != null)
                {
                    Object.DestroyImmediate(peca.gameObject);
                }
            }

            Image logo = Peca(bloco, "Logo", dados.opcoes.A.titulo.peca, Image.Type.Simple);
            PorNoCanto(logo.rectTransform, Area(m.menu_logo_xywh));
            // Os nomes são únicos na cena: o MontarCanvas e o MontarSom procuram "Loja" e "Som" pelo nome.
            Botao jogar = MontarBotao(bloco, "Jogar", "Menu/botao", "Menu/jogar", m.menu_jogar_xywh, m.menu_jogar_toque,
                m.menu_jogar_texto_xy, m.menu_pressionado_desce);
            Botao loja = MontarBotao(bloco, "BotaoDaLoja", "Telas/botao-azul", "Telas/tela-texto-loja-claro", m.menu_loja_xywh,
                m.menu_loja_toque, m.menu_loja_texto_xy, m.menu_pressionado_desce);
            Botao som = MontarBotao(bloco, "BotaoDoSom", "Telas/botao-azul", "Menu/som-efeitos", m.menu_som_xywh,
                m.menu_som_toque, m.menu_som_icone_xy, m.menu_pressionado_desce);

            CanvasGroup grupo = Obter<CanvasGroup>(bloco.gameObject);
            var menu = Obter<MenuInicial>(bloco.gameObject);
            var ajustes = new SerializedObject(menu);
            ajustes.FindProperty("jogar").objectReferenceValue = jogar;
            ajustes.FindProperty("botaoDaLoja").objectReferenceValue = loja;
            ajustes.FindProperty("botaoDoSom").objectReferenceValue = som;
            // A loja vem do Montar loja na praia, que também liga este campo.
            ajustes.FindProperty("loja").objectReferenceValue =
                Object.FindAnyObjectByType<TelaDaLoja>(FindObjectsInactive.Include);
            ajustes.FindProperty("som").objectReferenceValue = MontarPainelDoSom(m, dados.numeros, grupo, saida);
            ajustes.FindProperty("saida").objectReferenceValue = saida;
            ajustes.FindProperty("iconeDoSom").objectReferenceValue = som.transform.Find("Texto").GetComponent<Image>();
            ajustes.FindProperty("iconeComSom").objectReferenceValue = Imagem("som-efeitos");
            ajustes.FindProperty("iconeMudo").objectReferenceValue = ImportarArte.Imagem("Telas/tela-som-mudo");
            ajustes.FindProperty("tempoParaSumir").floatValue = dados.sumir.segundos;
            ajustes.FindProperty("subida").intValue = dados.sumir.sobe;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            return menu;
        }

        // Por cima do menu, centrado na área segura, como a loja.
        private static TelaDoSom MontarPainelDoSom(DadosDoMenuEDerrota m, DadosDoMenu.Numeros numeros, CanvasGroup menu,
            SaidaDeSom saida)
        {
            GameObject canvas = MontarCanvas("PainelDeSom");
            canvas.GetComponent<Canvas>().sortingOrder = OrdemDoPainel;
            AceitarToque(canvas);
            RectTransform raiz = MontarTelas.MontarTela(canvas.transform, "Tela", DadosDasTelas.Ler(), m.audio_altura,
                out RectTransform painel, true, m.audio_largura);

            Rect area = Area(m.audio_voltar_xywh);
            Image voltar = PecasDaInterface.Peca(painel, "Voltar", ImportarArte.Imagem("Telas/loja-voltar-normal"),
                Image.Type.Simple);
            PorNoCanto(voltar.rectTransform, area);
            AceitarToqueEm(voltar, area, Area(m.audio_voltar_toque));
            // O desenho pressionado já traz a seta mais baixa.
            Botao botao = Ligar(voltar, ImportarArte.Imagem("Telas/loja-voltar-pressionado"), null, 0);
            Image titulo = PecasDaInterface.Peca(painel, "Titulo", ImportarArte.Imagem("Telas/tela-titulo-som"),
                Image.Type.Simple);
            PorNoCanto(titulo.rectTransform, new Rect(new Vector2(m.audio_titulo_xy[0], m.audio_titulo_xy[1]),
                titulo.sprite.rect.size));
            Image divisa = Peca(painel, "Divisa", "divisa", Image.Type.Simple);
            PorNoCanto(divisa.rectTransform, Area(m.audio_divisa_xywh));
            MontarVolume(painel, "Efeitos", 0, Linha(m, 0, "efeitos"), numeros, saida);
            MontarVolume(painel, "Ambiente", 1, Linha(m, 1, "ambiente"), numeros, saida);

            var tela = Obter<TelaDoSom>(raiz.gameObject);
            var ajustes = new SerializedObject(tela);
            ajustes.FindProperty("tela").objectReferenceValue = raiz.GetComponent<PainelDaTela>();
            ajustes.FindProperty("menu").objectReferenceValue = menu;
            ajustes.FindProperty("voltar").objectReferenceValue = botao;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            return tela;
        }

        // As medidas de um volume, da linha dele para o painel.
        private static DadosDoMenu.Volume Linha(DadosDoMenuEDerrota m, int ordem, string peca)
        {
            int x = m.audio_linha_xywh[0];
            int y = m.audio_linha_xywh[1] + ordem * (m.audio_linha_xywh[3] + m.audio_entre);
            int[] NoPainel(int[] lugar, Vector2 tamanho) =>
                new[] { x + lugar[0], y + lugar[1], (int)tamanho.x, (int)tamanho.y };
            return new DadosDoMenu.Volume
            {
                trilho = NoPainel(m.audio_trilho_xywh, Area(m.audio_trilho_xywh).size),
                icone = NoPainel(m.audio_icone_xy, Imagem($"som-{peca}").rect.size),
                rotulo = NoPainel(m.audio_rotulo_xy, Imagem(peca).rect.size),
                numero_direita = new[] { x + m.audio_numero_direita, y + m.audio_numero_y },
                toque = NoPainel(m.audio_volume_toque, Area(m.audio_volume_toque).size),
            };
        }

        // peca: a base do nome do botão, sem -normal e -pressionado. conteudo: o texto ou o ícone, que desce com ele.
        private static Botao MontarBotao(RectTransform bloco, string nome, string peca, string conteudo, int[] xywh,
            int[] toque, int[] lugarDoConteudo, int desce)
        {
            Rect area = Area(xywh);
            Image imagem = PecasDaInterface.Peca(bloco, nome, ImportarArte.Imagem($"{peca}-normal"), Image.Type.Sliced);
            PorNoCanto(imagem.rectTransform, area);
            AceitarToqueEm(imagem, area, Area(toque));
            Image texto = PecasDaInterface.Peca(imagem.rectTransform, "Texto", ImportarArte.Imagem(conteudo),
                Image.Type.Simple);
            PorNoCanto(texto.rectTransform, new Rect(new Vector2(lugarDoConteudo[0], lugarDoConteudo[1]) - area.position,
                texto.sprite.rect.size));
            return Ligar(imagem, ImportarArte.Imagem($"{peca}-pressionado"), texto.rectTransform, desce);
        }

        private static Botao Ligar(Image imagem, Sprite pressionado, RectTransform conteudo, int desce)
        {
            var botao = Obter<Botao>(imagem.gameObject);
            var ajustes = new SerializedObject(botao);
            ajustes.FindProperty("normal").objectReferenceValue = imagem.sprite;
            ajustes.FindProperty("pressionado").objectReferenceValue = pressionado;
            ajustes.FindProperty("conteudo").objectReferenceValue = conteudo;
            ajustes.FindProperty("descida").floatValue = desce * Pixel;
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

        private static Image Peca(Transform pai, string nome, string sprite, Image.Type tipo)
        {
            return PecasDaInterface.Peca(pai, nome, Imagem(sprite), tipo);
        }

        private static Sprite Imagem(string nome) => ImportarArte.Imagem($"{Pasta}/{nome}");

        private static AudioClip Som(string nome) =>
            AssetDatabase.LoadAssetAtPath<AudioClip>($"{PastaDosSons}/{nome}.wav");
    }
}
