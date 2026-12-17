using System;
using System.IO;
using DeepDiver.Tela;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Monta o prefab do navio naufragado com o baú (DIVE-46), pelo navio.json. A origem do prefab é o meio
    /// da fase, na altura do chão do andar. É só desenho: sem colisor e sem regra de vitória.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarNavio.Montar
    /// </summary>
    public static class MontarNavio
    {
        private const string CaminhoPrefab = "Assets/Prefabs/NavioComBau.prefab";
        private const string CaminhoDados = "pixel-art/navio/pecas/navio.json";
        private const float PixelsPorUnidade = 16f;

        // O navio fica entre o fundo e as paredes. O baú, na frente das plantas do piso e atrás dos peixes.
        private const int OrdemDoNavio = MontarAndares.OrdemDasParedes - 1;
        private const int OrdemDoBau = 2;

        // Os nomes dos campos são os do JSON.
        [Serializable]
        private class Dados
        {
            public Navio navio;
            public Bau bau;
        }

        [Serializable]
        private class Navio
        {
            public int x_na_fase;
            public int base_no_chao;
            public Surgir surgir;
        }

        [Serializable]
        private class Surgir
        {
            public int quadros;
            public float fps;
        }

        [Serializable]
        private class Bau
        {
            public int[] tamanho;
            public int x_na_fase;
            public Brilho brilho;
        }

        [Serializable]
        private class Brilho
        {
            public int[] canto_do_bau_no_quadro;
            public float fps;
            public int[] quadros;
        }

        [MenuItem("DeepDiver/Cena/Montar navio e baú")]
        public static void Montar()
        {
            var dados = JsonUtility.FromJson<Dados>(File.ReadAllText(CaminhoDados));
            var configuracao = AssetDatabase.LoadAssetAtPath<ConfiguracaoFase>(CriarFaseTeste.CaminhoConfiguracao);
            float esquerda = -configuracao.LarguraEmUnidades * 0.5f;

            // Ajusta o prefab que já existe, para não quebrar quem aponta para os objetos dele.
            bool existe = AssetDatabase.LoadAssetAtPath<GameObject>(CaminhoPrefab) != null;
            GameObject raiz = existe ? PrefabUtility.LoadPrefabContents(CaminhoPrefab) : new GameObject("NavioComBau");

            // Os quadros do navio já vêm escurecidos: o desenho fica em branco, sem a cor do andar.
            var surgindo = new Sprite[dados.navio.surgir.quadros];
            for (int i = 0; i < surgindo.Length; i++)
            {
                surgindo[i] = ImportarArte.Quadro("Navio/navio-surgindo-folha", i);
            }
            Vector3 meia = surgindo[0].bounds.extents;
            GameObject navio = ObterPeca(raiz.transform, "Navio", surgindo[0], OrdemDoNavio, new Vector2(
                esquerda + dados.navio.x_na_fase / PixelsPorUnidade + meia.x,
                dados.navio.base_no_chao / PixelsPorUnidade + meia.y));
            MontarPraia.AnimarUmaVez(navio, surgindo, dados.navio.surgir.fps, Array.Empty<Vector2>(), true, false);

            // O quadro do brilho é maior que o baú: o canto do baú dentro dele acerta o lugar.
            Brilho brilho = dados.bau.brilho;
            Sprite[] brilhando = Array.ConvertAll(brilho.quadros, numero => ImportarArte.Quadro("Navio/bau-brilho-folha", numero));
            meia = brilhando[0].bounds.extents;
            GameObject bau = ObterPeca(raiz.transform, "Bau", brilhando[0], OrdemDoBau, new Vector2(
                esquerda + (dados.bau.x_na_fase - brilho.canto_do_bau_no_quadro[0]) / PixelsPorUnidade + meia.x,
                (dados.bau.tamanho[1] + brilho.canto_do_bau_no_quadro[1]) / PixelsPorUnidade - meia.y));
            MontarFundo.Animar(bau, brilhando, brilho.fps, 0);

            PrefabUtility.SaveAsPrefabAsset(raiz, CaminhoPrefab);
            if (existe)
            {
                PrefabUtility.UnloadPrefabContents(raiz);
            }
            else
            {
                Object.DestroyImmediate(raiz);
            }
            Debug.Log("[DeepDiver] Prefab do navio montado.");
        }

        private static GameObject ObterPeca(Transform raiz, string nome, Sprite sprite, int ordem, Vector2 posicao)
        {
            Transform peca = raiz.Find(nome);
            if (peca == null)
            {
                return MontarFundo.Criar(raiz, nome, sprite, posicao, ordem).gameObject;
            }
            peca.localPosition = posicao;
            var desenho = peca.GetComponent<SpriteRenderer>();
            desenho.sprite = sprite;
            desenho.sortingOrder = ordem;
            return peca.gameObject;
        }
    }
}
