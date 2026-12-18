using DeepDiver.Audio;
using DeepDiver.Cenario;
using DeepDiver.Hud;
using DeepDiver.Interface;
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
    /// Monta na fase de teste as telas por cima do jogo, pelas medidas do telas.json: a pausa e o botão dela no
    /// HUD (DIVE-40), a vitória (DIVE-37), a derrota (DIVE-38) e a cortina que leva para fora da fase. Reaproveita os objetos que já existem e não mexe no
    /// que não é dele.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarTelas.MontarNaFaseTeste
    /// </summary>
    public static class MontarTelas
    {
        private const string Pasta = "Telas";
        private const float Pixel = PixelDaArte.Unidades;

        // Por cima do HUD e por baixo da cortina.
        private const int OrdemDasTelas = 10;

        // A tela de derrota abre depois da animação de morte da Topete (1 s), com ela já parada.
        private const float EsperaDaDerrota = 1.2f;

        // O creme dos números de destaque, o mesmo do título.
        private const string Creme = "#f9e6a6";

        // O desenho mistura o véu com a fase em sRGB (72%); a Unity, com o projeto em espaço linear, mistura de
        // outro jeito e o véu fica mais claro. Com 86% a tela fica mais perto do desenho: na fase de teste, a
        // diferença média caiu de 16 para 5 (de 255) em cada cor.
        private const float OpacidadeDoVeuNaUnity = 0.86f;

        [MenuItem("DeepDiver/Cena/Montar telas")]
        public static void MontarNaFaseTeste()
        {
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out _, out _))
            {
                return;
            }
            var gerenciador = Object.FindAnyObjectByType<GerenciadorDaFase>();
            var fase = Object.FindAnyObjectByType<Fase>();
            var som = Object.FindAnyObjectByType<SaidaDeSom>();
            GameObject hud = GameObject.Find("Hud");
            RectTransform area = hud != null ? hud.transform.Find("AreaSegura") as RectTransform : null;
            if (gerenciador == null || fase == null || som == null || area == null)
            {
                Debug.LogError("[DeepDiver] Faltou o GerenciadorDaFase, a Fase, a SaidaDeSom ou o HUD na cena. " +
                               "Monte o HUD antes. Nada foi alterado.");
                return;
            }
            DadosDasTelas dados = DadosDasTelas.Ler();

            SaidaDaFase saida = MontarSaida(som);
            AceitarToque(hud);
            Botao pausa = MontarBotaoDePausa(area, dados.pausa_no_hud);

            GameObject canvas = MontarCanvas("Telas");
            canvas.GetComponent<Canvas>().sortingOrder = OrdemDasTelas;
            AceitarToque(canvas);
            MontarPausa(canvas.transform, dados, pausa, gerenciador, fase, saida, som);
            MontarFim(canvas.transform, "Vitoria", dados.telas.vitoria_A, dados, gerenciador, fase, saida, 0, 0f);
            MontarFim(canvas.transform, "Derrota", dados.telas.derrota_A, dados, gerenciador, fase, saida, 1,
                EsperaDaDerrota);
            // Com a tela de derrota, a fase não recomeça sozinha: quem decide é o jogador.
            var ajustesDaFase = new SerializedObject(gerenciador);
            ajustesDaFase.FindProperty("tempoParaRecomecar").floatValue = 0f;
            ajustesDaFase.ApplyModifiedPropertiesWithoutUndo();

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Telas montadas.");
        }

        private static SaidaDaFase MontarSaida(SaidaDeSom som)
        {
            GameObject canvas = MontarCanvas("Passagem");
            Cortina cortina = MontarCortina(canvas);
            var saida = Obter<SaidaDaFase>(canvas);
            var ajustes = new SerializedObject(saida);
            ajustes.FindProperty("cortina").objectReferenceValue = cortina;
            ajustes.FindProperty("saida").objectReferenceValue = som;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            return saida;
        }

        // Preso ao canto de cima, à direita, da área segura. O desenho pressionado já traz o ícone mais baixo.
        private static Botao MontarBotaoDePausa(RectTransform area, DadosDasTelas.PausaNoHud desenho)
        {
            Rect lugar = Area(desenho.xywh_na_area_segura);
            Image imagem = Peca(area, "Pausa", desenho.peca_normal, Image.Type.Simple);
            RectTransform canto = imagem.rectTransform;
            canto.anchorMin = canto.anchorMax = canto.pivot = Vector2.one;
            canto.anchoredPosition = new Vector2(lugar.xMax - LarguraDoHud, -lugar.y) * Pixel;
            canto.sizeDelta = lugar.size * Pixel;
            AceitarToqueEm(imagem, lugar, Area(desenho.toque));

            var botao = Obter<Botao>(imagem.gameObject);
            var ajustes = new SerializedObject(botao);
            ajustes.FindProperty("normal").objectReferenceValue = imagem.sprite;
            ajustes.FindProperty("pressionado").objectReferenceValue = Imagem(desenho.peca_pressionado);
            ajustes.FindProperty("conteudo").objectReferenceValue = null;
            ajustes.FindProperty("descida").floatValue = 0f;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            return botao;
        }

        // A largura da área segura em pixels da arte, a mesma do HUD.
        private const float LarguraDoHud = 180f;

        private static void MontarPausa(Transform canvas, DadosDasTelas dados, Botao pausa,
            GerenciadorDaFase gerenciador, Fase fase, SaidaDaFase saida, SaidaDeSom som)
        {
            DadosDasTelas.Tela sem = dados.telas.pausa_sem_perolas;
            DadosDasTelas.Tela com = dados.telas.pausa_com_aviso;
            RectTransform raiz = MontarTela(canvas, "Pausa", dados, sem.altura, out RectTransform painel);
            MontarPeca(painel, "Titulo", com.titulo);
            Botao continuar = MontarBotao(painel, "Continuar", com.botoes[0], dados);

            // Recomeçar e Menu descem juntos quando o aviso aparece.
            int ySemAviso = sem.botoes[1].xywh[1];
            int yComAviso = com.botoes[1].xywh[1];
            RectTransform saidas = Filho(painel, "Saidas");
            PorNoCanto(saidas, new Rect(0f, ySemAviso, dados.largura_do_painel, sem.altura - ySemAviso));
            Botao recomecar = MontarBotao(saidas, "Recomecar", com.botoes[1], dados, yComAviso);
            Botao menu = MontarBotao(saidas, "Menu", com.botoes[2], dados, yComAviso);

            DadosDasTelas.Aviso desenho = com.aviso;
            RectTransform aviso = Filho(painel, "Aviso");
            PorNoCanto(aviso, new Rect(0f, 0f, dados.largura_do_painel, com.altura));
            Image perola = PecasDaInterface.Peca(aviso, "Perola", ImportarArte.Imagem("Hud/perola"), Image.Type.Simple);
            PorNoCanto(perola.rectTransform, Area(desenho.perola));
            Image linha1 = Peca(aviso, "Linha1", "aviso-1", Image.Type.Simple);
            PorNoCanto(linha1.rectTransform, Area(desenho.linha1));
            Image resto = Peca(aviso, "Resto", desenho.linha2_plural, Image.Type.Simple);
            PorNoCanto(resto.rectTransform, new Rect(new Vector2(desenho.numero_x, desenho.linha2_y), resto.sprite.rect.size));

            var tela = Obter<TelaDaPausa>(raiz.gameObject);
            var ajustes = new SerializedObject(tela);
            ajustes.FindProperty("gerenciador").objectReferenceValue = gerenciador;
            ajustes.FindProperty("fase").objectReferenceValue = fase;
            ajustes.FindProperty("saidaDaFase").objectReferenceValue = saida;
            ajustes.FindProperty("som").objectReferenceValue = som;
            ajustes.FindProperty("tela").objectReferenceValue = raiz.GetComponent<PainelDaTela>();
            ajustes.FindProperty("pausa").objectReferenceValue = pausa;
            ajustes.FindProperty("continuar").objectReferenceValue = continuar;
            ajustes.FindProperty("recomecar").objectReferenceValue = recomecar;
            ajustes.FindProperty("menu").objectReferenceValue = menu;
            ajustes.FindProperty("aviso").objectReferenceValue = aviso.gameObject;
            PorNumero(ajustes.FindProperty("numero"), aviso, "Menu/numeros-7px", 3, 0,
                new Vector2(desenho.numero_x, desenho.numero_y));
            ajustes.FindProperty("corDoNumero").colorValue = Cor(Creme);
            ajustes.FindProperty("lugarDoNumero").vector2IntValue = new Vector2Int(desenho.numero_x, desenho.numero_y);
            ajustes.FindProperty("resto").objectReferenceValue = resto;
            ajustes.FindProperty("restoNoPlural").objectReferenceValue = Imagem(desenho.linha2_plural);
            ajustes.FindProperty("restoNoSingular").objectReferenceValue = Imagem(desenho.linha2_singular);
            ajustes.FindProperty("yDoResto").intValue = desenho.linha2_y;
            // Cada quadro dos números de 7 px já traz a coluna vazia da direita.
            ajustes.FindProperty("espacoAteOResto").intValue = desenho.linha2_depois_do_numero - 1;
            ajustes.FindProperty("painel").objectReferenceValue = painel;
            ajustes.FindProperty("saidas").objectReferenceValue = saidas;
            ajustes.FindProperty("alturaSemEComAviso").vector2IntValue = new Vector2Int(sem.altura, com.altura);
            ajustes.FindProperty("saidasSemEComAviso").vector2IntValue = new Vector2Int(ySemAviso, yComAviso);
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            aviso.gameObject.SetActive(false);
        }

        /// <summary>
        /// A base de toda tela: a raiz do tamanho da tela, o véu e o painel no centro, com a entrada e a saída.
        /// Painel e véu ficam escondidos na cena: o PainelDaTela mostra os dois.
        /// </summary>
        private static RectTransform MontarTela(Transform canvas, string nome, DadosDasTelas dados, int altura,
            out RectTransform painel)
        {
            RectTransform raiz = Filho(canvas, nome);
            Esticar(raiz, 0f);

            var veu = Obter<Image>(Filho(raiz, "Veu").gameObject);
            Esticar(veu.rectTransform, 0f);
            veu.sprite = null;
            veu.color = Cor(dados.veu.cor);
            // Segura o dedo que cai fora dos botões: nada passa para o jogo com a tela aberta.
            veu.raycastTarget = true;

            Image fundo = Peca(raiz, "Painel", "painel", Image.Type.Sliced, "Menu");
            painel = fundo.rectTransform;
            painel.anchorMin = painel.anchorMax = painel.pivot = new Vector2(0.5f, 0.5f);
            painel.anchoredPosition = Vector2.zero;
            painel.sizeDelta = new Vector2(dados.largura_do_painel, altura) * Pixel;
            var grupo = Obter<CanvasGroup>(painel.gameObject);
            grupo.blocksRaycasts = false;

            var componente = Obter<PainelDaTela>(raiz.gameObject);
            var ajustes = new SerializedObject(componente);
            ajustes.FindProperty("veu").objectReferenceValue = veu;
            ajustes.FindProperty("painel").objectReferenceValue = grupo;
            ajustes.FindProperty("opacidadeDoVeu").floatValue = OpacidadeDoVeuNaUnity;
            ajustes.FindProperty("tempoDoVeu").floatValue = dados.entrar.veu_segundos;
            ajustes.FindProperty("tempoParaEntrar").floatValue = dados.entrar.segundos;
            ajustes.FindProperty("subida").intValue = dados.entrar.sobe;
            ajustes.FindProperty("tempoParaSair").floatValue = dados.sair.segundos;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            veu.gameObject.SetActive(false);
            painel.gameObject.SetActive(false);
            return raiz;
        }

        // fim: a ordem do enum do TelaDoFim (0 vitória, 1 derrota).
        private static void MontarFim(Transform canvas, string nome, DadosDasTelas.Tela desenho, DadosDasTelas dados,
            GerenciadorDaFase gerenciador, Fase fase, SaidaDaFase saida, int fim, float espera)
        {
            RectTransform raiz = MontarTela(canvas, nome, dados, desenho.altura, out RectTransform painel);
            MontarPeca(painel, "Titulo", desenho.titulo);
            MontarPeca(painel, "Frase", desenho.frase);
            // A peça de 1 pixel do menu, na cor da luz da borda do painel. Uma cor escura pintada pelo componente
            // perderia um pouco no espaço linear.
            Image divisa = Peca(painel, "Divisa", "divisa", Image.Type.Simple, "Menu");
            divisa.color = Color.white;
            PorNoCanto(divisa.rectTransform, Area(desenho.contas.divisa));
            Botao principal = MontarBotao(painel, "Principal", desenho.botoes[0], dados);
            Botao menu = MontarBotao(painel, "Menu", desenho.botoes[1], dados);

            var tela = Obter<TelaDoFim>(raiz.gameObject);
            var ajustes = new SerializedObject(tela);
            ajustes.FindProperty("fim").enumValueIndex = fim;
            ajustes.FindProperty("espera").floatValue = espera;
            ajustes.FindProperty("gerenciador").objectReferenceValue = gerenciador;
            ajustes.FindProperty("fase").objectReferenceValue = fase;
            ajustes.FindProperty("saidaDaFase").objectReferenceValue = saida;
            ajustes.FindProperty("tela").objectReferenceValue = raiz.GetComponent<PainelDaTela>();
            ajustes.FindProperty("principal").objectReferenceValue = principal;
            ajustes.FindProperty("menu").objectReferenceValue = menu;
            MontarLinha(ajustes.FindProperty("daFase"), painel, "DaFase", desenho.contas.fase, dados.numeros,
                Algarismos(dados.numeros.limite_fase), true);
            MontarLinha(ajustes.FindProperty("guardadas"), painel, "Guardadas", desenho.contas.total, dados.numeros,
                Algarismos(dados.numeros.limite_total), false);
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        // Cada linha num objeto só dela, do tamanho do painel, para os algarismos das duas não se misturarem.
        private static void MontarLinha(SerializedProperty linha, RectTransform painel, string nome,
            DadosDasTelas.Linha desenho, DadosDasTelas.Numeros numeros, int algarismos, bool comSinal)
        {
            RectTransform lugar = Filho(painel, nome);
            PorNoCanto(lugar, new Rect(0f, 0f, painel.sizeDelta.x / Pixel, painel.sizeDelta.y / Pixel));
            Image rotulo = Peca(lugar, "Rotulo", desenho.rotulo_peca, Image.Type.Simple);
            PorNoCanto(rotulo.rectTransform, Area(desenho.rotulo));
            Image perola = PecasDaInterface.Peca(lugar, "Perola", ImportarArte.Imagem("Hud/perola"), Image.Type.Simple);
            PorNoCanto(perola.rectTransform, new Rect(0f, desenho.perola_y, 16f, 16f));
            Image sinal = null;
            if (comSinal)
            {
                sinal = Peca(lugar, "Mais", "mais-10px", Image.Type.Simple);
                PorNoCanto(sinal.rectTransform, new Rect(new Vector2(0f, desenho.numero_y), sinal.sprite.rect.size));
            }
            PorNumero(linha.FindPropertyRelative("numero"), lugar, $"{Pasta}/numeros-10px", algarismos, numeros.espaco,
                new Vector2(desenho.numero_direita, desenho.numero_y));
            linha.FindPropertyRelative("cor").colorValue = Cor(desenho.numero_cor);
            linha.FindPropertyRelative("perola").objectReferenceValue = perola;
            linha.FindPropertyRelative("sinal").objectReferenceValue = sinal;
            linha.FindPropertyRelative("direita").intValue = desenho.numero_direita;
            linha.FindPropertyRelative("yDoNumero").intValue = desenho.numero_y;
            linha.FindPropertyRelative("yDaPerola").intValue = desenho.perola_y;
            linha.FindPropertyRelative("espaco").intValue = numeros.espaco;
            linha.FindPropertyRelative("perolaAteONumero").intValue = desenho.perola_ate_o_numero;
        }

        private static int Algarismos(int limite) => limite.ToString().Length;

        private static void MontarPeca(RectTransform painel, string nome, DadosDasTelas.Peca desenho)
        {
            Image peca = Peca(painel, nome, desenho.peca, Image.Type.Simple);
            PorNoCanto(peca.rectTransform, Area(desenho.xywh));
        }

        // O laranja é o botão do menu; o azul, o das telas. acima: o y do pai, no painel.
        private static Botao MontarBotao(RectTransform pai, string nome, DadosDasTelas.Botao desenho,
            DadosDasTelas dados, int acima = 0)
        {
            bool laranja = desenho.peca == "botao";
            string pasta = laranja ? "Menu" : Pasta;
            Rect area = Area(desenho.xywh);
            area.y -= acima;
            Image imagem = Peca(pai, nome, $"{desenho.peca}-normal", Image.Type.Sliced, pasta);
            PorNoCanto(imagem.rectTransform, area);
            Rect toque = Area(desenho.toque);
            toque.y -= acima;
            AceitarToqueEm(imagem, area, toque);

            Image texto = Peca(imagem.rectTransform, "Texto", desenho.texto, Image.Type.Simple);
            PorNoCanto(texto.rectTransform, new Rect(new Vector2(desenho.texto_xy[0] - desenho.xywh[0],
                desenho.texto_xy[1] - desenho.xywh[1]), texto.sprite.rect.size));

            var botao = Obter<Botao>(imagem.gameObject);
            var ajustes = new SerializedObject(botao);
            ajustes.FindProperty("normal").objectReferenceValue = imagem.sprite;
            ajustes.FindProperty("pressionado").objectReferenceValue = Imagem($"{desenho.peca}-pressionado", pasta);
            ajustes.FindProperty("conteudo").objectReferenceValue = texto.rectTransform;
            ajustes.FindProperty("descida").floatValue = dados.pressionado_desce * Pixel;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            return botao;
        }

        private static Image Peca(Transform pai, string nome, string sprite, Image.Type tipo, string pasta = Pasta)
        {
            return PecasDaInterface.Peca(pai, nome, Imagem(sprite, pasta), tipo);
        }

        private static Sprite Imagem(string nome, string pasta = Pasta) => ImportarArte.Imagem($"{pasta}/{nome}");
    }
}
