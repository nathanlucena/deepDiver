using DeepDiver.Cenario;
using DeepDiver.Tela;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta o fundo em degradê, um tom por andar, e os raios de luz do andar 1 (DIVE-31), a partir
    /// da lista de alturas do componente Fase. Apaga e refaz o objeto Fase/Fundo.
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

        // Primeiro e último tom do degradê (TONS, em pixel-art/ferramentas/cenario.py). Em telas mais
        // altas que a fase, o primeiro continua acima dela e o último, que é a cor da câmera, abaixo.
        private static readonly Color TomDoTopo = new Color32(0x63, 0xBD, 0xE0, 255);
        private static readonly Color TomDoFundo = new Color32(0x10, 0x26, 0x54, 255);

        // Quanto o tom do topo sobe além da fase, em unidades. Cobre telas de até 9:24.
        private const float AlturaAcima = 5f;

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
            float topo = configuracao.AlturaEmUnidades * 0.5f;
            // Cobre também as colunas de sobra das paredes, que aparecem em 16:9.
            float largura = configuracao.LarguraEmUnidades + 2 * MontarAndares.ColunasDeSobra;

            SpriteRenderer acima = Criar(fundo, "Acima", AssetDatabase.LoadAssetAtPath<Sprite>(CaminhoQuadrado),
                new Vector2(0f, topo + AlturaAcima * 0.5f), OrdemDoFundo);
            acima.transform.localScale = new Vector3(largura, AlturaAcima, 1f);
            acima.color = TomDoTopo;

            foreach ((string imagem, float x) in Raios)
            {
                Sprite raio = ImportarArte.Imagem(imagem);
                SpriteRenderer desenho = Criar(fundo, "Raio", raio, new Vector2(x, topo - raio.bounds.extents.y), OrdemDosRaios);
                desenho.gameObject.AddComponent<BalancoDaLuz>();
            }

            // Cada faixa vai do topo do andar até a base do tile de chão dele, que tem 1 unidade.
            for (int andar = 1; andar <= fase.QuantidadeDeAndares; andar++)
            {
                float baseDaFaixa = fase.AlturaDoAndar(andar) - origem - 1f;
                Sprite faixa = ImportarArte.Imagem($"Cenario/fundo-andar-{Mathf.Min(andar, QuantidadeDeFaixas)}");
                SpriteRenderer desenho = Criar(fundo, $"Fundo_Andar_{andar}", faixa,
                    new Vector2(0f, (topo + baseDaFaixa) * 0.5f), OrdemDoFundo);
                // Repete na horizontal. Na vertical só estica se o andar não tiver a altura da imagem.
                desenho.drawMode = SpriteDrawMode.Tiled;
                desenho.size = new Vector2(largura, faixa.bounds.size.y);
                desenho.transform.localScale = new Vector3(1f, (topo - baseDaFaixa) / faixa.bounds.size.y, 1f);
                topo = baseDaFaixa;
            }

            if (Camera.main != null)
            {
                Camera.main.backgroundColor = TomDoFundo;
                EditorUtility.SetDirty(Camera.main);
            }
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
