using System;
using DeepDiver.Cenario;
using DeepDiver.Tela;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta a praia da abertura (DIVE-44) numa cena própria, pelas camadas do praia.json. Na primeira vez
    /// cria a cena, com câmera e luz. Depois refaz só o objeto Praia/Cenario e ajusta a personagem no lugar:
    /// o resto da cena fica como está. Não põe a cena na lista do build.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarPraia.Montar
    /// </summary>
    public static class MontarPraia
    {
        private const string CaminhoCena = "Assets/Scenes/Praia.unity";
        private const string CaminhoConfiguracao = "Assets/Settings/ConfiguracaoPraia.asset";
        private const string Folha = "Personagens/mergulhador-praia";
        private const float PixelsPorUnidade = 16f;

        // Céu liso acima do cenário, para telas mais altas que ele: cobre até 9:24.
        private const int SobraDeCeu = 80;

        // A primeira camada do cenário fica nesta ordem, e cada uma das outras, uma à frente.
        private const int OrdemDoCenario = -30;
        private const int OrdemDaPersonagem = 0;

        // Céu do alto (CEU, em pixel-art/praia/praia.py).
        private static readonly Color TomDoCeu = new Color32(0x7C, 0xC4, 0xE0, 255);

        [MenuItem("DeepDiver/Cena/Montar praia")]
        public static void Montar()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
            {
                return;
            }
            var dados = new DadosDaPraia();
            Scene cena = AbrirOuCriarCena(dados);
            GameObject raiz = GameObject.Find("Praia");
            if (raiz == null)
            {
                raiz = new GameObject("Praia");
            }

            MontarCenario(raiz.transform, dados);
            MontarPersonagem(raiz.transform, dados);
            Camera.main.backgroundColor = TomDoCeu;

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena, CaminhoCena);
            Debug.Log("[DeepDiver] Praia montada.");
        }

        private static Scene AbrirOuCriarCena(DadosDaPraia dados)
        {
            if (AssetDatabase.LoadAssetAtPath<SceneAsset>(CaminhoCena) != null)
            {
                return EditorSceneManager.OpenScene(CaminhoCena, OpenSceneMode.Single);
            }
            Scene cena = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            ConfiguracaoFase configuracao = CriarFaseTeste.ObterConfiguracao(CaminhoConfiguracao);
            // A câmera mostra a mesma área da fase, no meio do cenário, e para no fim da areia.
            var ajustes = new SerializedObject(configuracao);
            ajustes.FindProperty("sobraEmbaixoEmPixels").intValue =
                (dados.Altura - Mathf.RoundToInt(configuracao.AlturaEmUnidades * PixelsPorUnidade)) / 2;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
            AssetDatabase.SaveAssetIfDirty(configuracao);
            CriarFaseTeste.CriarCamera(configuracao);
            CriarFaseTeste.CriarLuzGlobal();
            return cena;
        }

        private static void MontarCenario(Transform raiz, DadosDaPraia dados)
        {
            Transform antigo = raiz.Find("Cenario");
            if (antigo != null)
            {
                Object.DestroyImmediate(antigo.gameObject);
            }
            Transform cenario = new GameObject("Cenario").transform;
            cenario.SetParent(raiz, false);

            SpriteRenderer acima = MontarFundo.Criar(cenario, "Acima",
                AssetDatabase.LoadAssetAtPath<Sprite>(MontarFundo.CaminhoQuadrado),
                Posicao(dados, 0f, -SobraDeCeu, dados.Largura, SobraDeCeu), OrdemDoCenario);
            acima.transform.localScale = new Vector3(dados.Largura / PixelsPorUnidade, SobraDeCeu / PixelsPorUnidade, 1f);
            acima.color = TomDoCeu;

            for (int i = 0; i < dados.Camadas.Length; i++)
            {
                MontarCamada(cenario, dados, dados.Camadas[i], OrdemDoCenario + i);
            }
        }

        private static void MontarCamada(Transform cenario, DadosDaPraia dados, DadosDaPraia.Camada camada, int ordem)
        {
            // A peça do fundo com corte tem uma cópia já cortada na pasta da praia (cenario.py).
            string caminho = (camada.do_fundo && camada.corte == 0 ? "Fundo/" : "Praia/") + camada.peca;
            bool animada = camada.fps > 0f;
            Sprite[] quadros = animada
                ? Array.ConvertAll(camada.quadros, numero => ImportarArte.Quadro(caminho, numero))
                : new[] { ImportarArte.Imagem(caminho) };
            Vector2 tamanho = quadros[0].bounds.size * PixelsPorUnidade;
            SpriteRenderer desenho = MontarFundo.Criar(cenario, camada.peca, quadros[0],
                Posicao(dados, camada.xy[0], camada.xy[1], tamanho.x, tamanho.y), ordem);

            if (animada)
            {
                MontarFundo.Animar(desenho.gameObject, quadros, camada.fps, 0);
            }
            if (camada.peca.StartsWith("raio-"))
            {
                desenho.gameObject.AddComponent<BalancoDaLuz>();
            }
            if (camada.repete > 0)
            {
                // Duas voltas da faixa lado a lado: enquanto uma sai da tela, a outra entra.
                MontarFundo.RepetirNaHorizontal(desenho, 2f * camada.repete / PixelsPorUnidade);
                PorParaPassear(desenho, dados, camada.px_por_segundo, 2f * camada.repete,
                    camada.xy[0] - camada.repete, -camada.repete, camada.repete);
            }
            else if (camada.volta > 0)
            {
                PorParaPassear(desenho, dados, camada.px_por_segundo, tamanho.x, camada.xy[0], camada.desde, camada.volta);
            }
        }

        // O lado esquerdo da peça anda de "desde" até "desde + volta", e recomeça. O NadoDoCardume dá a volta
        // à mesma distância dos dois lados da origem, então a peça ganha um pai no meio do caminho.
        private static void PorParaPassear(SpriteRenderer desenho, DadosDaPraia dados, float velocidade,
            float largura, int partida, int desde, int volta)
        {
            Transform peca = desenho.transform;
            Transform meio = new GameObject($"{desenho.name} (caminho)").transform;
            meio.SetParent(peca.parent, false);
            meio.localPosition = new Vector3(Posicao(dados, desde + volta * 0.5f, 0f, largura, 0f).x, 0f, 0f);
            peca.SetParent(meio, false);
            peca.localPosition = new Vector3((partida - desde - volta * 0.5f) / PixelsPorUnidade, peca.localPosition.y, 0f);
            MontarFundo.PorParaNadar(desenho.gameObject, velocidade, 0f, volta * 0.5f);
        }

        private static void MontarPersonagem(Transform raiz, DadosDaPraia dados)
        {
            Transform personagem = raiz.Find("Topete");
            if (personagem == null)
            {
                personagem = new GameObject("Topete", typeof(SpriteRenderer)).transform;
                personagem.SetParent(raiz, false);
            }
            Sprite[] dePe = Array.ConvertAll(dados.DePe.quadros, numero => ImportarArte.Quadro(Folha, numero));
            Sprite[] entrada = Array.ConvertAll(dados.EntradaNaAgua.quadros, numero => ImportarArte.Quadro(Folha, numero));
            Vector2 tamanho = dePe[0].bounds.size * PixelsPorUnidade;
            Vector2 Lugar(Vector2Int canto) => Posicao(dados, canto.x, canto.y, tamanho.x, tamanho.y);

            personagem.localPosition = Lugar(dados.LugarDePe);
            var desenho = personagem.GetComponent<SpriteRenderer>();
            desenho.sprite = dePe[0];
            desenho.sortingOrder = OrdemDaPersonagem;
            MontarFundo.Animar(personagem.gameObject, dePe, dados.DePe.fps, 0);
            AnimarUmaVez(personagem.gameObject, entrada, dados.EntradaNaAgua.fps,
                Array.ConvertAll(dados.Caminho(), Lugar), false, true);
        }

        /// <summary>Põe ou ajusta o QuadrosUmaVez do objeto.</summary>
        public static void AnimarUmaVez(GameObject objeto, Sprite[] quadros, float ritmo, Vector2[] posicoes,
            bool tocarAoLigar, bool sumirNoFim)
        {
            if (!objeto.TryGetComponent(out QuadrosUmaVez animacao))
            {
                animacao = objeto.AddComponent<QuadrosUmaVez>();
            }
            var ajustes = new SerializedObject(animacao);
            MontarFundo.PreencherQuadros(ajustes, quadros, ritmo);
            SerializedProperty lista = ajustes.FindProperty("posicoes");
            lista.arraySize = posicoes.Length;
            for (int i = 0; i < posicoes.Length; i++)
            {
                lista.GetArrayElementAtIndex(i).vector2Value = posicoes[i];
            }
            ajustes.FindProperty("tocarAoLigar").boolValue = tocarAoLigar;
            ajustes.FindProperty("sumirNoFim").boolValue = sumirNoFim;
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        // Do canto de cima à esquerda, em pixels do cenário, para o centro da peça, em unidades.
        private static Vector2 Posicao(DadosDaPraia dados, float x, float y, float largura, float altura)
        {
            return new Vector2(x + (largura - dados.Largura) * 0.5f, (dados.Altura - altura) * 0.5f - y) / PixelsPorUnidade;
        }
    }
}
