using System;
using System.Collections.Generic;
using System.IO;
using DeepDiver.Hud;
using DeepDiver.Interface;
using DeepDiver.Loja;
using DeepDiver.Menu;
using DeepDiver.Telas;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using static DeepDiver.EditorTools.PecasDaInterface;
using Object = UnityEngine.Object;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta a loja na praia (DIVE-84), por cima do menu, pelas medidas do loja.json e com as armas da ConfigLoja.
    /// Reaproveita os objetos que já existem e, no menu, só liga o botão Loja a ela. Arma nova: refaça as peças (loja.py e para_unity.py),
    /// importe e rode de novo.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarLoja.Montar
    /// </summary>
    public static class MontarLoja
    {
        private const string CaminhoLoja = "Assets/Settings/ConfigLoja.asset";
        private const string CaminhoMedidas = "design/telas/pecas/loja/loja.json";
        private const string Icones = "Telas/itens-da-loja";
        private const float Pixel = PixelDaArte.Unidades;
        private const int Niveis = 3;

        // Por cima do menu e por baixo da cortina da abertura.
        private const int OrdemDaLoja = 10;

        private const string Creme = "#f9e6a6";
        private const string Escuro = "#1b1a33";
        private const string Apagado = "#8fa3b8";

        // Na ordem do ItemDaLoja, como nas peças loja-nome-<item>-<nível>.
        private static readonly string[] NomesDosItens = { "roupa", "respirador", "mascara", "lanterna", "pes-de-pato" };

        // Os nomes dos campos são os do JSON.
        [Serializable]
        private class Comum
        {
            public int largura;
            public int altura;
            public int[] voltar_xywh;
            public int[] voltar_toque;
            public int[] titulo_xy;
            public int total_direita;
            public int total_perola_y;
            public int total_numero_y;
            public int total_perola_ate_o_numero;
            public int compra_perola_y;
            public int compra_numero_y;
            public int compra_perola_ate_o_numero;
            public int entre_algarismos;
            public int pressionado_desce;
        }

        [Serializable]
        private class Abas
        {
            public int[] itens_xywh;
            public int[] armas_xywh;
            public int[] itens_toque;
            public int[] armas_toque;
            public int[] faixa_xywh;
            public int parada_desce;
            public int texto_y_ativa;
            public int texto_y_parada;
        }

        [Serializable]
        private class Itens
        {
            public int[] linha_xywh;
            public int entre;
            public int[] quadro_xy;
            public int[] icone_xy;
            public int[] pinos_xy;
            public int pino_passo;
            public int[] nome_xy;
            public int[] rotulo_xy;
            public int[] valor_xy;
            public int entre_partes_do_valor;
            public int[] compra_xywh;
            public int[] compra_toque;
            public int maximo_y;
        }

        [Serializable]
        private class Armas
        {
            public int[] cartao_xywh;
            public int entre;
            public int[] lista_xywh;
            public int[] quadro_xy;
            public int[] icone_xy;
            public int[] nome_xy;
            public int[] rotulo_xy;
            public int[] barra_xy;
            public int barra_passo_x;
            public int barra_passo_y;
            public int partes_da_barra;
            public int[] botao_xywh;
            public int[] botao_toque;
            public int usar_y;
            public int certo_y;
            public int em_uso_y;
            public int certo_ate_o_texto;
            public int[] rolagem_xywh;
        }

        [Serializable]
        private class Medidas
        {
            public Comum comum;
            public Abas abas;
            public Itens itens;
            public Armas armas;
        }

        [Serializable]
        private class DesenhoDoItem
        {
            public string chave;
            public int linha_na_folha;
        }

        [Serializable]
        private class DesenhoDaArma
        {
            public string chave;
            public int quadro_na_folha;
        }

        [Serializable]
        private class Arquivo
        {
            public Medidas unity;
            public DesenhoDoItem[] itens;
            public DesenhoDaArma[] armas;
        }

        [MenuItem("DeepDiver/Loja/Montar loja na praia")]
        public static void Montar()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
            {
                return;
            }
            Scene cena = EditorSceneManager.OpenScene(MontarPraia.CaminhoCena, OpenSceneMode.Single);
            var loja = AssetDatabase.LoadAssetAtPath<ConfigLoja>(CaminhoLoja);
            var menu = Object.FindAnyObjectByType<MenuInicial>(FindObjectsInactive.Include);
            if (loja == null || menu == null)
            {
                Debug.LogError("[DeepDiver] Faltou a ConfigLoja (Loja > Criar catálogo) ou o menu na praia (Cena > " +
                               "Montar menu). Nada foi alterado.");
                return;
            }
            var arquivo = JsonUtility.FromJson<Arquivo>(File.ReadAllText(CaminhoMedidas));
            Medidas m = arquivo.unity;

            GameObject canvas = MontarCanvas("Loja");
            canvas.GetComponent<Canvas>().sortingOrder = OrdemDaLoja;
            AceitarToque(canvas);
            RectTransform raiz = MontarTelas.MontarTela(canvas.transform, "Tela", DadosDasTelas.Ler(), m.comum.altura,
                out RectTransform painel, true, m.comum.largura);
            var ajustes = new SerializedObject(Obter<TelaDaLoja>(raiz.gameObject));
            ajustes.FindProperty("loja").objectReferenceValue = loja;
            ajustes.FindProperty("tela").objectReferenceValue = raiz.GetComponent<PainelDaTela>();
            ajustes.FindProperty("painel").objectReferenceValue = painel;
            ajustes.FindProperty("menu").objectReferenceValue = menu.GetComponent<CanvasGroup>();
            MontarCabecalho(ajustes, painel, m.comum);
            MontarAbas(ajustes, painel, m);
            MontarItens(ajustes.FindProperty("itens"), (RectTransform)painel.Find("Itens"), arquivo);
            MontarArmas(ajustes, (RectTransform)painel.Find("Armas"), arquivo, loja);

            foreach ((string campo, string peca) in new[]
                     {
                         ("pinoTem", "pino-tem"), ("pinoCompra", "pino-compra"), ("pinoFalta", "pino-falta"),
                         ("barraCheia", "barra-cheia"), ("barraVazia", "barra-vazia"), ("cartao", "linha"),
                         ("cartaoEmUso", "cartao-em-uso"),
                     })
            {
                ajustes.FindProperty(campo).objectReferenceValue = Imagem(peca);
            }
            ajustes.FindProperty("lugarDoValor").vector2IntValue =
                new Vector2Int(m.itens.valor_xy[0], m.itens.valor_xy[1]);
            ajustes.FindProperty("entrePartesDoValor").intValue = m.itens.entre_partes_do_valor;
            ajustes.ApplyModifiedPropertiesWithoutUndo();

            var botoes = new SerializedObject(menu);
            botoes.FindProperty("loja").objectReferenceValue = ajustes.targetObject;
            botoes.ApplyModifiedPropertiesWithoutUndo();

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log($"[DeepDiver] Loja montada na praia, com {loja.Armas.Count} armas.");
        }

        private static void MontarCabecalho(SerializedObject ajustes, RectTransform painel, Comum m)
        {
            Rect area = Area(m.voltar_xywh);
            Image voltar = Peca(painel, "Voltar", "voltar-normal");
            PorNoCanto(voltar.rectTransform, area);
            AceitarToqueEm(voltar, area, Area(m.voltar_toque));
            // O desenho pressionado já traz a seta mais baixa.
            ajustes.FindProperty("voltar").objectReferenceValue =
                Ligar(voltar, Imagem("voltar-pressionado"), null, 0);
            Posicionar(Peca(painel, "Titulo", "titulo-loja"), m.titulo_xy[0], m.titulo_xy[1]);

            RectTransform lugar = Filho(painel, "Total");
            PorNoCanto(lugar, new Rect(Vector2.zero, painel.sizeDelta / Pixel));
            Image perola = PecasDaInterface.Peca(lugar, "Perola", ImportarArte.Imagem("Hud/perola"), Image.Type.Simple);
            PorNoCanto(perola.rectTransform, new Rect(Vector2.zero, perola.sprite.rect.size));
            SerializedProperty total = ajustes.FindProperty("total");
            PorNumero(total.FindPropertyRelative("numero"), lugar, "Telas/numeros-10px", 5, m.entre_algarismos,
                new Vector2(m.total_direita, m.total_numero_y));
            total.FindPropertyRelative("cor").colorValue = Cor(Creme);
            total.FindPropertyRelative("perola").objectReferenceValue = perola;
            total.FindPropertyRelative("sinal").objectReferenceValue = null;
            total.FindPropertyRelative("direita").intValue = m.total_direita;
            total.FindPropertyRelative("yDoNumero").intValue = m.total_numero_y;
            total.FindPropertyRelative("yDaPerola").intValue = m.total_perola_y;
            total.FindPropertyRelative("perolaAteONumero").intValue = m.total_perola_ate_o_numero;
        }

        private static void MontarAbas(SerializedObject ajustes, RectTransform painel, Medidas m)
        {
            Image faixa = Peca(painel, "Faixa", "aba-faixa");
            PorNoCanto(faixa.rectTransform, Area(m.abas.faixa_xywh));
            SerializedProperty abas = ajustes.FindProperty("abas");
            abas.arraySize = 2;
            MontarAba(abas.GetArrayElementAtIndex(0), painel, "Itens", m.abas.itens_xywh, m.abas.itens_toque, m);
            MontarAba(abas.GetArrayElementAtIndex(1), painel, "Armas", m.abas.armas_xywh, m.abas.armas_toque, m);
        }

        private static void MontarAba(SerializedProperty aba, RectTransform painel, string nome, int[] xywh, int[] toque,
            Medidas m)
        {
            string peca = nome.ToLowerInvariant();
            Rect area = Area(xywh);
            Image ativa = Peca(painel, $"Aba{nome}Ativa", "aba-ativa", Image.Type.Sliced);
            PorNoCanto(ativa.rectTransform, area);
            Centrar(Peca(ativa.transform, "Texto", $"aba-{peca}-escuro"), xywh[2], m.abas.texto_y_ativa);

            Rect parada = area;
            parada.yMin += m.abas.parada_desce;
            Image fundo = Peca(painel, $"Aba{nome}", "aba-parada", Image.Type.Sliced);
            PorNoCanto(fundo.rectTransform, parada);
            AceitarToqueEm(fundo, parada, Area(toque));
            Image texto = Peca(fundo.transform, "Texto", $"aba-{peca}-claro");
            Centrar(texto, xywh[2], m.abas.texto_y_parada - m.abas.parada_desce);

            RectTransform conteudo = Filho(painel, nome);
            PorNoCanto(conteudo, new Rect(Vector2.zero, painel.sizeDelta / Pixel));
            aba.FindPropertyRelative("botao").objectReferenceValue =
                Ligar(fundo, Imagem("aba-pressionada"), texto.rectTransform, m.comum.pressionado_desce);
            aba.FindPropertyRelative("ativa").objectReferenceValue = ativa.gameObject;
            aba.FindPropertyRelative("conteudo").objectReferenceValue = conteudo.gameObject;
        }

        private static void MontarItens(SerializedProperty itens, RectTransform lugar, Arquivo arquivo)
        {
            Itens m = arquivo.unity.itens;
            itens.arraySize = NomesDosItens.Length;
            for (int i = 0; i < NomesDosItens.Length; i++)
            {
                string chave = NomesDosItens[i];
                int folha = Array.Find(arquivo.itens, item => item.chave == chave).linha_na_folha * Niveis;
                SerializedProperty item = itens.GetArrayElementAtIndex(i);
                Rect area = Area(m.linha_xywh);
                area.y += i * (area.height + m.entre);
                Image fundo = Peca(lugar, ((ItemDaLoja)i).ToString(), "linha", Image.Type.Sliced);
                PorNoCanto(fundo.rectTransform, area);
                Transform linha = fundo.transform;

                Posicionar(PecasDaInterface.Peca(linha, "Quadro", ImportarArte.Imagem("Telas/carta-quadro-do-icone"),
                    Image.Type.Simple), m.quadro_xy[0], m.quadro_xy[1]);
                Image icone = PecasDaInterface.Peca(linha, "Icone", ImportarArte.Quadro(Icones, folha), Image.Type.Simple);
                Posicionar(icone, m.icone_xy[0], m.icone_xy[1]);
                Image nome = Peca(linha, "Nome", $"nome-{chave}-1");
                Posicionar(nome, m.nome_xy[0], m.nome_xy[1]);
                Posicionar(Peca(linha, "Rotulo", $"rotulo-{chave}"), m.rotulo_xy[0], m.rotulo_xy[1]);
                var pinos = new Object[Niveis];
                for (int n = 0; n < Niveis; n++)
                {
                    Image pino = Peca(linha, $"Pino{n + 1}", "pino-falta");
                    Posicionar(pino, m.pinos_xy[0] + n * m.pino_passo, m.pinos_xy[1]);
                    pinos[n] = pino;
                }
                Image depois = Peca(linha, "Depois", $"depois-{chave}-3");
                Posicionar(depois, m.valor_xy[0], m.valor_xy[1]);
                Image agora = Peca(linha, "Agora", $"agora-{chave}-1");
                Posicionar(agora, m.valor_xy[0], m.valor_xy[1]);
                Image seta = Peca(linha, "Seta", "seta");
                Posicionar(seta, m.valor_xy[0], m.valor_xy[1]);

                item.FindPropertyRelative("tipo").enumValueIndex = i;
                item.FindPropertyRelative("icone").objectReferenceValue = icone;
                item.FindPropertyRelative("nome").objectReferenceValue = nome;
                PorLista(item.FindPropertyRelative("pinos"), pinos);
                item.FindPropertyRelative("agora").objectReferenceValue = agora;
                item.FindPropertyRelative("seta").objectReferenceValue = seta;
                item.FindPropertyRelative("depois").objectReferenceValue = depois;
                PorLista(item.FindPropertyRelative("icones"), Tres(n => ImportarArte.Quadro(Icones, folha + n)));
                PorLista(item.FindPropertyRelative("nomes"), Tres(n => Imagem($"nome-{chave}-{n + 1}")));
                // O valor que não existe (a roupa começa no nível 1) fica vazio.
                PorLista(item.FindPropertyRelative("valoresDeAgora"), Tres(n => Imagem($"agora-{chave}-{n}", false)));
                PorLista(item.FindPropertyRelative("valoresDeDepois"),
                    Tres(n => Imagem($"depois-{chave}-{n + 1}", false)));

                MontarCompra(item, linha, m.compra_xywh, m.compra_toque, arquivo.unity.comum);
                RectTransform maximo = Filho(linha, "Maximo");
                PorNoCanto(maximo, Area(m.compra_xywh));
                Centrar(Peca(maximo, "Texto", "maximo"), m.compra_xywh[2], m.maximo_y);
                item.FindPropertyRelative("maximo").objectReferenceValue = maximo.gameObject;
            }
        }

        private static void MontarArmas(SerializedObject ajustes, RectTransform lugar, Arquivo arquivo, ConfigLoja loja)
        {
            Armas m = arquivo.unity.armas;
            Rect cartao = Area(m.cartao_xywh);
            Rect janela = Area(m.lista_xywh);
            RectTransform visor = Filho(lugar, "Lista");
            PorNoCanto(visor, janela);
            Obter<RectMask2D>(visor.gameObject);
            RectTransform conteudo = Filho(visor, "Conteudo");
            int quantas = loja.Armas.Count;
            PorNoCanto(conteudo, new Rect(0f, 0f, janela.width, quantas * (cartao.height + m.entre) - m.entre));
            var rolagem = Obter<ScrollRect>(visor.gameObject);
            rolagem.content = conteudo;
            rolagem.viewport = visor;
            rolagem.horizontal = false;
            rolagem.vertical = true;
            rolagem.movementType = ScrollRect.MovementType.Clamped;
            Image trilho = Peca(lugar, "Trilho", "rolagem-trilho", Image.Type.Simple);
            PorNoCanto(trilho.rectTransform, Area(m.rolagem_xywh));
            Image punho = Peca(lugar, "Punho", "rolagem-punho", Image.Type.Simple);
            PorNoCanto(punho.rectTransform, Area(m.rolagem_xywh));
            ajustes.FindProperty("lista").objectReferenceValue = rolagem;
            ajustes.FindProperty("trilho").objectReferenceValue = trilho.rectTransform;
            ajustes.FindProperty("punho").objectReferenceValue = punho.rectTransform;

            // O cartão de uma arma que saiu da ConfigLoja sai da cena.
            var chaves = new HashSet<string>();
            foreach (ConfigLoja.ArmaDaLoja arma in loja.Armas)
            {
                chaves.Add(arma.Chave);
            }
            for (int i = conteudo.childCount - 1; i >= 0; i--)
            {
                if (!chaves.Contains(conteudo.GetChild(i).name))
                {
                    Object.DestroyImmediate(conteudo.GetChild(i).gameObject);
                }
            }

            SerializedProperty armas = ajustes.FindProperty("armas");
            armas.arraySize = quantas;
            for (int i = 0; i < quantas; i++)
            {
                MontarArma(armas.GetArrayElementAtIndex(i), conteudo, loja.Armas[i].Chave,
                    new Rect(0f, i * (cartao.height + m.entre), cartao.width, cartao.height), arquivo);
            }
        }

        private static void MontarArma(SerializedProperty arma, RectTransform conteudo, string chave, Rect area,
            Arquivo arquivo)
        {
            Armas m = arquivo.unity.armas;
            Comum comum = arquivo.unity.comum;
            DesenhoDaArma desenho = Array.Find(arquivo.armas, a => a.chave == chave);
            if (desenho == null)
            {
                Debug.LogError($"[DeepDiver] A arma {chave} não está no loja.json: ponha em ARMAS no loja.py.");
                return;
            }
            Image fundo = Peca(conteudo, chave, "linha", Image.Type.Sliced);
            PorNoCanto(fundo.rectTransform, area);
            // Recebe o dedo para a lista rolar também fora dos botões.
            fundo.raycastTarget = true;
            Transform cartao = fundo.transform;
            Posicionar(Peca(cartao, "Quadro", "quadro-da-arma"), m.quadro_xy[0], m.quadro_xy[1]);
            Posicionar(PecasDaInterface.Peca(cartao, "Icone", ImportarArte.Quadro(Icones, desenho.quadro_na_folha),
                Image.Type.Simple), m.icone_xy[0], m.icone_xy[1]);
            Posicionar(Peca(cartao, "Nome", $"nome-{chave}"), m.nome_xy[0], m.nome_xy[1]);
            MontarBarra(arma.FindPropertyRelative("rapidez"), cartao, "Rapidez", 0, m);
            MontarBarra(arma.FindPropertyRelative("alcance"), cartao, "Alcance", 1, m);

            Rect botao = Area(m.botao_xywh);
            Image usar = PecasDaInterface.Peca(cartao, "Usar", ImportarArte.Imagem("Telas/botao-azul-normal"),
                Image.Type.Sliced);
            PorNoCanto(usar.rectTransform, botao);
            AceitarToqueEm(usar, botao, Area(m.botao_toque));
            Image texto = Peca(usar.transform, "Texto", "texto-usar");
            Centrar(texto, m.botao_xywh[2], m.usar_y);

            RectTransform emUso = Filho(cartao, "EmUso");
            PorNoCanto(emUso, botao);
            Image certo = Peca(emUso, "Certo", "certo");
            Image frase = Peca(emUso, "Texto", "em-uso");
            int larguraDoCerto = (int)certo.sprite.rect.width + m.certo_ate_o_texto;
            int x = (m.botao_xywh[2] - larguraDoCerto - (int)frase.sprite.rect.width) / 2;
            Posicionar(certo, x, m.certo_y);
            Posicionar(frase, x + larguraDoCerto, m.em_uso_y);

            arma.FindPropertyRelative("fundo").objectReferenceValue = fundo;
            arma.FindPropertyRelative("usar").objectReferenceValue = Ligar(usar,
                ImportarArte.Imagem("Telas/botao-azul-pressionado"), texto.rectTransform, comum.pressionado_desce);
            arma.FindPropertyRelative("emUso").objectReferenceValue = emUso.gameObject;
            MontarCompra(arma, cartao, m.botao_xywh, m.botao_toque, comum);
        }

        private static void MontarBarra(SerializedProperty barra, Transform cartao, string nome, int ordem, Armas m)
        {
            Posicionar(Peca(cartao, nome, $"rotulo-{nome.ToLowerInvariant()}"), m.rotulo_xy[0],
                m.rotulo_xy[1] + ordem * m.barra_passo_y);
            var partes = new Object[m.partes_da_barra];
            for (int i = 0; i < partes.Length; i++)
            {
                Image parte = Peca(cartao, $"{nome}{i + 1}", "barra-vazia");
                Posicionar(parte, m.barra_xy[0] + i * m.barra_passo_x, m.barra_xy[1] + ordem * m.barra_passo_y);
                partes[i] = parte;
            }
            PorLista(barra, partes);
        }

        // Os dois estados do preço, no mesmo lugar: o botão laranja e o apagado, que não recebe o dedo.
        private static void MontarCompra(SerializedProperty dono, Transform pai, int[] xywh, int[] toque, Comum m)
        {
            Rect area = Area(xywh);
            Image botao = PecasDaInterface.Peca(pai, "Comprar", ImportarArte.Imagem("Menu/botao-normal"),
                Image.Type.Sliced);
            PorNoCanto(botao.rectTransform, area);
            AceitarToqueEm(botao, area, Area(toque));
            RectTransform conteudo = Filho(botao.transform, "Conteudo");
            PorNoCanto(conteudo, new Rect(Vector2.zero, area.size));
            dono.FindPropertyRelative("botao").objectReferenceValue = Ligar(botao,
                ImportarArte.Imagem("Menu/botao-pressionado"), conteudo, m.pressionado_desce);
            MontarPreco(dono.FindPropertyRelative("comprar"), botao.gameObject, conteudo,
                ImportarArte.Imagem("Hud/perola"), Escuro, xywh[2], m);

            Image apagado = Peca(pai, "SemPerolas", "compra-desabilitada", Image.Type.Sliced);
            PorNoCanto(apagado.rectTransform, area);
            MontarPreco(dono.FindPropertyRelative("semPerolas"), apagado.gameObject, apagado.rectTransform,
                Imagem("perola-apagada"), Apagado, xywh[2], m);
        }

        private static void MontarPreco(SerializedProperty preco, GameObject botao, RectTransform lugar, Sprite desenho,
            string cor, int largura, Comum m)
        {
            Image perola = PecasDaInterface.Peca(lugar, "Perola", desenho, Image.Type.Simple);
            Posicionar(perola, 0, m.compra_perola_y);
            preco.FindPropertyRelative("botao").objectReferenceValue = botao;
            preco.FindPropertyRelative("perola").objectReferenceValue = perola;
            PorNumero(preco.FindPropertyRelative("numero"), lugar, "Telas/numeros-10px", 4, m.entre_algarismos,
                new Vector2(0f, m.compra_numero_y));
            preco.FindPropertyRelative("cor").colorValue = Cor(cor);
            preco.FindPropertyRelative("larguraDoBotao").intValue = largura;
            preco.FindPropertyRelative("yDaPerola").intValue = m.compra_perola_y;
            preco.FindPropertyRelative("yDoNumero").intValue = m.compra_numero_y;
            preco.FindPropertyRelative("perolaAteONumero").intValue = m.compra_perola_ate_o_numero;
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

        private static Object[] Tres(Func<int, Sprite> desenho)
        {
            var sprites = new Object[Niveis];
            for (int n = 0; n < Niveis; n++)
            {
                sprites[n] = desenho(n);
            }
            return sprites;
        }

        private static void Posicionar(Image peca, int x, int y) =>
            PorNoCanto(peca.rectTransform, new Rect(new Vector2(x, y), peca.sprite.rect.size));

        private static void Centrar(Image peca, int largura, int y) =>
            Posicionar(peca, (largura - (int)peca.sprite.rect.width) / 2, y);

        private static Image Peca(Transform pai, string nome, string sprite, Image.Type tipo = Image.Type.Simple) =>
            PecasDaInterface.Peca(pai, nome, Imagem(sprite), tipo);

        private static Sprite Imagem(string nome, bool obrigatoria = true)
        {
            Sprite sprite = ImportarArte.Imagem($"Telas/loja-{nome}");
            if (sprite == null && obrigatoria)
            {
                Debug.LogError($"[DeepDiver] Faltou a peça loja-{nome}. Rode o para_unity.py e o Configurar importação.");
            }
            return sprite;
        }
    }
}
