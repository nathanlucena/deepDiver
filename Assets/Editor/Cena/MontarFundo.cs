using DeepDiver.Cenario;
using DeepDiver.Tela;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta o fundo em degradê, um tom por andar, os raios de luz do andar 1 (DIVE-31) e a rocha
    /// embaixo da fase, a partir da lista de alturas do componente Fase. Apaga e refaz o objeto Fase/Fundo.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarFundo.MontarNaFaseTeste
    /// </summary>
    public static class MontarFundo
    {
        private const string Nome = "Fundo";
        private const string CaminhoQuadrado = "Assets/Sprites/Quadrado.png";
        private const int QuantidadeDeFaixas = 4;

        // Atrás de tudo: os Tilemaps ficam na ordem 0.
        private const int OrdemDoFundo = -20;
        private const int OrdemDosRaios = -19;

        // Na frente das paredes, que descem até o fim da fase, e atrás do piso.
        private const int OrdemDaBase = MontarAndares.OrdemDasParedes + 1;

        // Primeiro e último tom do degradê (TONS, em pixel-art/ferramentas/cenario.py). Em telas mais
        // altas que a fase, o primeiro continua acima dela. O último é a cor da câmera.
        private static readonly Color TomDoTopo = new Color32(0x63, 0xBD, 0xE0, 255);
        private static readonly Color TomDoFundo = new Color32(0x10, 0x26, 0x54, 255);

        // Imagem e distância do centro da fase, em unidades.
        private static readonly (string imagem, float x)[] Raios =
        {
            ("Cenario/raio-fino", -2.9375f), ("Cenario/raio-largo", 0.3125f), ("Cenario/raio-fino", 3.1875f),
        };

        [MenuItem("DeepDiver/Cena/Montar fundo")]
        public static void MontarNaFaseTeste()
        {
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out GameObject raiz, out ConfiguracaoFase configuracao))
            {
                return;
            }
            Montar(raiz, configuracao);
            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Fundo montado.");
        }

        public static void Montar(GameObject raiz, ConfiguracaoFase configuracao)
        {
            Transform antigo = raiz.transform.Find(Nome);
            if (antigo != null)
            {
                Object.DestroyImmediate(antigo.gameObject);
            }
            Transform fundo = new GameObject(Nome).transform;
            fundo.SetParent(raiz.transform, false);

            var fase = raiz.GetComponent<Fase>();
            float origem = raiz.transform.position.y;
            float meiaAltura = configuracao.AlturaEmUnidades * 0.5f;
            float largura = configuracao.LarguraEmUnidades + 2f * MontarAndares.SobraDosLados;

            // O tom do topo cobre a faixa do HUD e a sobra acima da fase. As faixas dos andares vêm abaixo.
            float topo = configuracao.TopoDaAgua - origem;
            float alturaAcima = meiaAltura + MontarAndares.SobraVertical - topo;

            SpriteRenderer acima = Criar(fundo, "Acima", AssetDatabase.LoadAssetAtPath<Sprite>(CaminhoQuadrado),
                new Vector2(0f, topo + alturaAcima * 0.5f), OrdemDoFundo);
            acima.transform.localScale = new Vector3(largura, alturaAcima, 1f);
            acima.color = TomDoTopo;

            foreach ((string imagem, float x) in Raios)
            {
                Sprite raio = ImportarArte.Imagem(imagem);
                SpriteRenderer desenho = Criar(fundo, "Raio", raio, new Vector2(x, meiaAltura - raio.bounds.extents.y), OrdemDosRaios);
                desenho.gameObject.AddComponent<BalancoDaLuz>();
            }

            // Cada faixa vai do topo do andar até a base do piso dele.
            for (int andar = 1; andar <= fase.QuantidadeDeAndares; andar++)
            {
                float baseDaFaixa = fase.AlturaDoAndar(andar) - origem - MontarAndares.AlturaDoPiso;
                Sprite faixa = ImportarArte.Imagem($"Cenario/fundo-andar-{Mathf.Min(andar, QuantidadeDeFaixas)}");
                SpriteRenderer desenho = Criar(fundo, $"Fundo_Andar_{andar}", faixa,
                    new Vector2(0f, (topo + baseDaFaixa) * 0.5f), OrdemDoFundo);
                RepetirNaHorizontal(desenho, largura);
                // Na vertical só estica se o andar não tiver a altura da imagem.
                desenho.transform.localScale = new Vector3(1f, (topo - baseDaFaixa) / faixa.bounds.size.y, 1f);
                topo = baseDaFaixa;
            }

            Sprite rocha = ImportarArte.Imagem("Cenario/base-rocha");
            RepetirNaHorizontal(Criar(fundo, "Base", rocha,
                new Vector2(0f, -meiaAltura - rocha.bounds.extents.y), OrdemDaBase), largura);

            if (Camera.main != null)
            {
                Camera.main.backgroundColor = TomDoFundo;
                EditorUtility.SetDirty(Camera.main);
            }
        }

        private static void RepetirNaHorizontal(SpriteRenderer desenho, float largura)
        {
            desenho.drawMode = SpriteDrawMode.Tiled;
            desenho.size = new Vector2(largura, desenho.sprite.bounds.size.y);
        }

        private static SpriteRenderer Criar(Transform pai, string nome, Sprite sprite, Vector2 posicao, int ordem)
        {
            var objeto = new GameObject(nome);
            objeto.transform.SetParent(pai, false);
            objeto.transform.localPosition = posicao;
            var desenho = objeto.AddComponent<SpriteRenderer>();
            desenho.sprite = sprite;
            desenho.sortingOrder = ordem;
            return desenho;
        }
    }
}
