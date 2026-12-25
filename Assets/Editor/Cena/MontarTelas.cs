using System.IO;
using DeepDiver.Audio;
using DeepDiver.Cartas;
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
    /// HUD (DIVE-40), a vitória (DIVE-37), a derrota (DIVE-38), a escolha das cartas do baú (DIVE-77, pelo
    /// cartas.json) e a cortina que leva para fora da fase. Reaproveita os objetos que já existem e não mexe no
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
        private const string Claro = "#e8f4f2";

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
            var cartas = Object.FindAnyObjectByType<CartasDaPartida>();
            GameObject hud = GameObject.Find("Hud");
            RectTransform area = hud != null ? hud.transform.Find("AreaSegura") as RectTransform : null;
            if (gerenciador == null || fase == null || som == null || area == null || cartas == null)
            {
                Debug.LogError("[DeepDiver] Faltou o GerenciadorDaFase, a Fase, a SaidaDeSom, as CartasDaPartida ou " +
                               "o HUD na cena. Monte o HUD e ligue as cartas antes. Nada foi alterado.");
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
            MontarVitoria(canvas.transform, dados.telas.vitoria_A, dados, gerenciador, fase, saida);
            MontarDerrota(canvas.transform, dados, gerenciador, fase, saida);
            MontarCartas(canvas.transform, dados, gerenciador, cartas);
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
        /// Painel e véu ficam escondidos na cena: o PainelDaTela mostra os dois. Com naAreaSegura, o painel fica no
        /// centro da área segura, e não no da tela: para o painel quase da altura da tela. Sem largura, vale a das telas.
        /// </summary>
        internal static RectTransform MontarTela(Transform canvas, string nome, DadosDasTelas dados, int altura,
            out RectTransform painel, bool naAreaSegura = false, int largura = 0)
        {
            RectTransform raiz = Filho(canvas, nome);
            Esticar(raiz, 0f);

            var veu = Obter<Image>(Filho(raiz, "Veu").gameObject);
            Esticar(veu.rectTransform, 0f);
            veu.sprite = null;
            veu.color = Cor(dados.veu.cor);
            // Segura o dedo que cai fora dos botões: nada passa para o jogo com a tela aberta.
            veu.raycastTarget = true;

            RectTransform pai = raiz;
            if (naAreaSegura)
            {
                pai = Filho(raiz, "AreaSegura");
                Esticar(pai, 0f);
                Obter<AreaSegura>(pai.gameObject);
            }
            Image fundo = Peca(pai, "Painel", "painel", Image.Type.Sliced, "Menu");
            painel = fundo.rectTransform;
            painel.anchorMin = painel.anchorMax = painel.pivot = new Vector2(0.5f, 0.5f);
            painel.anchoredPosition = Vector2.zero;
            painel.sizeDelta = new Vector2(largura > 0 ? largura : dados.largura_do_painel, altura) * Pixel;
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

        private static void MontarVitoria(Transform canvas, DadosDasTelas.Tela desenho, DadosDasTelas dados,
            GerenciadorDaFase gerenciador, Fase fase, SaidaDaFase saida)
        {
            RectTransform raiz = MontarTela(canvas, "Vitoria", dados, desenho.altura, out RectTransform painel);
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

        // A derrota do DIVE-86, pelas medidas do menu-s12.json.
        private static void MontarDerrota(Transform canvas, DadosDasTelas dados, GerenciadorDaFase gerenciador,
            Fase fase, SaidaDaFase saida)
        {
            DadosDoMenuEDerrota m = DadosDoMenuEDerrota.Ler();
            // A tela de antes tinha outras peças: sai inteira.
            Transform antiga = canvas.Find("Derrota");
            if (antiga != null && antiga.GetComponent<TelaDaDerrota>() == null)
            {
                Object.DestroyImmediate(antiga.gameObject);
            }
            RectTransform raiz = MontarTela(canvas, "Derrota", dados, m.derrota_altura, out RectTransform painel);
            Posicionar(Peca(painel, "Frase", "tela-frase-chegou", Image.Type.Simple), m.derrota_frase_xy);
            Image divisa = Peca(painel, "Divisa", "divisa", Image.Type.Simple, "Menu");
            PorNoCanto(divisa.rectTransform, Area(m.derrota_divisa_xywh));

            var ajustes = new SerializedObject(Obter<TelaDaDerrota>(raiz.gameObject));
            ajustes.FindProperty("gerenciador").objectReferenceValue = gerenciador;
            ajustes.FindProperty("fase").objectReferenceValue = fase;
            ajustes.FindProperty("profundidade").objectReferenceValue = gerenciador.GetComponent<ProfundidadeDaPartida>();
            ajustes.FindProperty("saidaDaFase").objectReferenceValue = saida;
            ajustes.FindProperty("tela").objectReferenceValue = raiz.GetComponent<PainelDaTela>();
            ajustes.FindProperty("espera").floatValue = EsperaDaDerrota;
            ajustes.FindProperty("recomecar").objectReferenceValue = MontarBotao(painel, "Recomecar",
                Desenho("botao", "texto-recomecar-escuro", m.derrota_recomecar_xywh, m.derrota_recomecar_toque,
                    m.derrota_recomecar_texto_xy), dados);
            ajustes.FindProperty("loja").objectReferenceValue = MontarBotao(painel, "Loja",
                Desenho("botao-azul", "tela-texto-loja-claro", m.derrota_loja_xywh, m.derrota_loja_toque,
                    m.derrota_loja_texto_xy), dados);
            ajustes.FindProperty("menu").objectReferenceValue = MontarBotao(painel, "Menu",
                Desenho("botao-azul", "texto-menu-claro", m.derrota_menu_xywh, m.derrota_menu_toque,
                    m.derrota_menu_texto_xy), dados);

            int andares = Algarismos(m.derrota_limite_andar);
            MontarRotulo(ajustes.FindProperty("andar"), painel, "Andar", "tela-palavra-andar", "Hud/numeros-20px", andares,
                m.entre_algarismos_20, m.derrota_andar_y, m.derrota_andar_numero_y, m.derrota_andar_entre, dados);
            // Cada quadro dos números de 7 px já traz a coluna vazia da direita.
            MontarRotulo(ajustes.FindProperty("recorde"), painel, "Recorde", "tela-rotulo-recorde", "Menu/numeros-7px",
                andares, 0, m.derrota_recorde_y, m.derrota_recorde_numero_y, m.derrota_recorde_entre, dados);

            var numeros = new DadosDasTelas.Numeros { espaco = m.entre_algarismos_10 };
            int perolas = Algarismos(m.derrota_limite_perolas);
            MontarLinha(ajustes.FindProperty("guardadas"), painel, "Guardadas", Linha(m, "tela-rotulo-guardadas",
                m.derrota_guardadas_xy, m.derrota_guardadas_perola_y, m.derrota_guardadas_numero_y, Creme), numeros,
                perolas, false);
            MontarLinha(ajustes.FindProperty("perdidas"), painel, "Perdidas", Linha(m, "tela-rotulo-perdidas",
                m.derrota_perdidas_xy, m.derrota_perdidas_perola_y, m.derrota_perdidas_numero_y, Claro), numeros,
                perolas, false);
            painel.Find("Perdidas/Perola").GetComponent<Image>().sprite = Imagem("loja-perola-apagada");

            // Por último, por cima da borda do painel.
            Image selo = Peca(painel, "Selo", "tela-selo", Image.Type.Sliced);
            PorNoCanto(selo.rectTransform, Area(m.derrota_selo_xywh));
            selo.transform.SetAsLastSibling();
            Posicionar(Peca(selo.transform, "Texto", "tela-texto-novo-recorde", Image.Type.Simple), new[]
            {
                m.derrota_selo_texto_xy[0] - m.derrota_selo_xywh[0], m.derrota_selo_texto_xy[1] - m.derrota_selo_xywh[1],
            });
            ajustes.FindProperty("selo").objectReferenceValue = selo.gameObject;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        private static DadosDasTelas.Botao Desenho(string peca, string texto, int[] xywh, int[] toque, int[] textoXy) =>
            new DadosDasTelas.Botao { peca = peca, texto = texto, xywh = xywh, toque = toque, texto_xy = textoXy };

        private static DadosDasTelas.Linha Linha(DadosDoMenuEDerrota m, string rotulo, int[] xy, int yDaPerola,
            int yDoNumero, string cor)
        {
            Vector2 tamanho = Imagem(rotulo).rect.size;
            return new DadosDasTelas.Linha
            {
                rotulo_peca = rotulo,
                rotulo = new[] { xy[0], xy[1], (int)tamanho.x, (int)tamanho.y },
                perola_y = yDaPerola,
                numero_y = yDoNumero,
                numero_direita = m.derrota_numero_direita,
                numero_cor = cor,
                perola_ate_o_numero = m.derrota_perola_ate_o_numero,
            };
        }

        private static void MontarRotulo(SerializedProperty rotulo, RectTransform painel, string nome, string peca,
            string folha, int algarismos, int espaco, int yDoRotulo, int yDoNumero, int entre, DadosDasTelas dados)
        {
            RectTransform lugar = Filho(painel, nome);
            PorNoCanto(lugar, new Rect(Vector2.zero, painel.sizeDelta / Pixel));
            Image imagem = Peca(lugar, "Rotulo", peca, Image.Type.Simple);
            Posicionar(imagem, new[] { 0, yDoRotulo });
            PorNumero(rotulo.FindPropertyRelative("numero"), lugar, folha, algarismos, espaco,
                new Vector2(imagem.sprite.rect.width + entre, yDoNumero));
            rotulo.FindPropertyRelative("rotulo").objectReferenceValue = imagem;
            rotulo.FindPropertyRelative("cor").colorValue = Cor(Creme);
            rotulo.FindPropertyRelative("larguraDoPainel").intValue = dados.largura_do_painel;
            rotulo.FindPropertyRelative("yDoRotulo").intValue = yDoRotulo;
            rotulo.FindPropertyRelative("yDoNumero").intValue = yDoNumero;
            rotulo.FindPropertyRelative("entre").intValue = entre;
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

        // As medidas da tela das cartas, gravadas pelo design/telas/cartas.py.
        [System.Serializable]
        private class MedidasDasCartas
        {
            public int titulo_y;
            public int frase_y;
            public int[] carta_xywh;
            public int entre;
            public int embaixo;
            public int[] quadro_xy;
            public int[] icone_xy;
            public int[] nome_xy;
            public int[] nivel_xy;
            public int[] efeito_xy;
            public int entre_partes_do_nivel;
            public int pressionada_desce;
        }

        [System.Serializable]
        private class ArquivoDasCartas
        {
            public MedidasDasCartas unity;
        }

        // Na ordem do TipoDeCarta, como nas peças carta-nome-<carta> e carta-efeito-<carta>-<nível>.
        private static readonly string[] NomesDasCartas =
            { "coracao-de-coral", "mare-rapida", "concha-ima", "bolha-escudo", "guelras", "ostra-da-sorte" };

        private static void MontarCartas(Transform canvas, DadosDasTelas dados, GerenciadorDaFase gerenciador,
            CartasDaPartida cartas)
        {
            MedidasDasCartas m = JsonUtility.FromJson<ArquivoDasCartas>(
                File.ReadAllText("design/telas/pecas/cartas/cartas.json")).unity;
            int[] c = m.carta_xywh;
            int quantas = 3;
            int altura = c[1] + quantas * c[3] + (quantas - 1) * m.entre + m.embaixo;
            RectTransform raiz = MontarTela(canvas, "Cartas", dados, altura, out RectTransform painel);
            Centrar(Peca(painel, "Titulo", "titulo-tesouro", Image.Type.Simple), dados, m.titulo_y);
            Centrar(Peca(painel, "Frase", "carta-frase-escolha", Image.Type.Simple), dados, m.frase_y);

            var tela = Obter<TelaDasCartas>(raiz.gameObject);
            var ajustes = new SerializedObject(tela);
            SerializedProperty lugares = ajustes.FindProperty("lugares");
            lugares.arraySize = quantas;
            for (int i = 0; i < quantas; i++)
            {
                MontarCarta(lugares.GetArrayElementAtIndex(i), painel, i,
                    new Rect(c[0], c[1] + i * (c[3] + m.entre), c[2], c[3]), m);
            }
            ajustes.FindProperty("gerenciador").objectReferenceValue = gerenciador;
            ajustes.FindProperty("cartas").objectReferenceValue = cartas;
            ajustes.FindProperty("tela").objectReferenceValue = raiz.GetComponent<PainelDaTela>();
            ajustes.FindProperty("painel").objectReferenceValue = painel;
            Lista(ajustes.FindProperty("icones"), NomesDasCartas.Length,
                i => ImportarArte.Quadro($"{Pasta}/icones-das-cartas", i));
            Lista(ajustes.FindProperty("nomes"), NomesDasCartas.Length, i => Imagem($"carta-nome-{NomesDasCartas[i]}"));
            Lista(ajustes.FindProperty("efeitos"), NomesDasCartas.Length * ConfigCartas.NivelMaximo,
                i => Imagem($"carta-efeito-{NomesDasCartas[i / ConfigCartas.NivelMaximo]}-{i % ConfigCartas.NivelMaximo + 1}"));
            Lista(ajustes.FindProperty("numerais"), ConfigCartas.NivelMaximo, i => Imagem($"carta-nivel-{i + 1}"));
            ajustes.FindProperty("yDaPrimeira").intValue = c[1];
            ajustes.FindProperty("alturaDaCarta").intValue = c[3];
            ajustes.FindProperty("entreCartas").intValue = m.entre;
            ajustes.FindProperty("embaixo").intValue = m.embaixo;
            ajustes.FindProperty("lugarDoNivel").vector2IntValue = new Vector2Int(m.nivel_xy[0], m.nivel_xy[1]);
            ajustes.FindProperty("entrePartes").intValue = m.entre_partes_do_nivel;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        // Uma carta é o botão azul inteiro; o conteúdo desce com ele. Na cena, a carta i mostra a carta i, nível I.
        private static void MontarCarta(SerializedProperty lugar, RectTransform painel, int i, Rect area,
            MedidasDasCartas m)
        {
            Image fundo = Peca(painel, $"Carta{i + 1}", "botao-azul-normal", Image.Type.Sliced);
            PorNoCanto(fundo.rectTransform, area);
            AceitarToqueEm(fundo, area, area);
            RectTransform conteudo = Filho(fundo.rectTransform, "Conteudo");
            PorNoCanto(conteudo, new Rect(Vector2.zero, area.size));

            Image quadro = Peca(conteudo, "Quadro", "carta-quadro-do-icone", Image.Type.Simple);
            Posicionar(quadro, m.quadro_xy);
            Image icone = PecasDaInterface.Peca(conteudo, "Icone", ImportarArte.Quadro($"{Pasta}/icones-das-cartas", i),
                Image.Type.Simple);
            Posicionar(icone, m.icone_xy);
            Image nome = Peca(conteudo, "Nome", $"carta-nome-{NomesDasCartas[i]}", Image.Type.Simple);
            Posicionar(nome, m.nome_xy);
            Image palavra = Peca(conteudo, "Palavra", "carta-palavra-nivel", Image.Type.Simple);
            Posicionar(palavra, m.nivel_xy);
            int x = m.nivel_xy[0] + Mathf.RoundToInt(palavra.sprite.rect.width) + m.entre_partes_do_nivel;
            Image atual = Peca(conteudo, "Atual", "carta-nivel-1", Image.Type.Simple);
            Posicionar(atual, new[] { x, m.nivel_xy[1] });
            Image seta = Peca(conteudo, "Seta", "carta-seta", Image.Type.Simple);
            Posicionar(seta, new[] { x, m.nivel_xy[1] });
            Image novo = Peca(conteudo, "Novo", "carta-nivel-1", Image.Type.Simple);
            Posicionar(novo, new[] { x, m.nivel_xy[1] });
            atual.gameObject.SetActive(false);
            seta.gameObject.SetActive(false);
            Image efeito = Peca(conteudo, "Efeito", $"carta-efeito-{NomesDasCartas[i]}-1", Image.Type.Simple);
            Posicionar(efeito, m.efeito_xy);
            // Só o fundo da carta recebe o dedo.
            foreach (Image peca in conteudo.GetComponentsInChildren<Image>(true))
            {
                peca.raycastTarget = false;
            }

            var botao = Obter<Botao>(fundo.gameObject);
            var ajustes = new SerializedObject(botao);
            ajustes.FindProperty("normal").objectReferenceValue = fundo.sprite;
            ajustes.FindProperty("pressionado").objectReferenceValue = Imagem("botao-azul-pressionado");
            ajustes.FindProperty("conteudo").objectReferenceValue = conteudo;
            ajustes.FindProperty("descida").floatValue = m.pressionada_desce * Pixel;
            ajustes.ApplyModifiedPropertiesWithoutUndo();

            lugar.FindPropertyRelative("botao").objectReferenceValue = botao;
            lugar.FindPropertyRelative("icone").objectReferenceValue = icone;
            lugar.FindPropertyRelative("nome").objectReferenceValue = nome;
            lugar.FindPropertyRelative("palavra").objectReferenceValue = palavra;
            lugar.FindPropertyRelative("atual").objectReferenceValue = atual;
            lugar.FindPropertyRelative("seta").objectReferenceValue = seta;
            lugar.FindPropertyRelative("novo").objectReferenceValue = novo;
            lugar.FindPropertyRelative("efeito").objectReferenceValue = efeito;
        }

        private static void Posicionar(Image peca, int[] xy)
        {
            PorNoCanto(peca.rectTransform, new Rect(xy[0], xy[1], peca.sprite.rect.width, peca.sprite.rect.height));
        }

        private static void Centrar(Image peca, DadosDasTelas dados, int y)
        {
            Rect r = peca.sprite.rect;
            PorNoCanto(peca.rectTransform, new Rect(Mathf.Floor((dados.largura_do_painel - r.width) / 2f), y, r.width,
                r.height));
        }

        private static void Lista(SerializedProperty lista, int tamanho, System.Func<int, Sprite> sprite)
        {
            lista.arraySize = tamanho;
            for (int i = 0; i < tamanho; i++)
            {
                Sprite s = sprite(i);
                if (s == null)
                {
                    Debug.LogError($"[DeepDiver] Faltou o desenho {i} de {lista.name}. Rode o Configurar importação.");
                }
                lista.GetArrayElementAtIndex(i).objectReferenceValue = s;
            }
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
