using System;
using DeepDiver.Coletaveis;
using DeepDiver.Combate;
using DeepDiver.Loja;
using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Cria o catálogo da loja (DIVE-83): a ConfigLoja e a ConfigArma de cada arma, com os valores aprovados em
    /// 23/12/2026. O que já existe fica como está. O Conferir cria o que faltar, testa o catálogo e as regras de
    /// compra, e devolve as pérolas e as compras deste computador ao terminar.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.CriarLoja.Criar
    /// -executeMethod DeepDiver.EditorTools.CriarLoja.Conferir
    /// </summary>
    public static class CriarLoja
    {
        private const string Pasta = "Assets/Settings/";
        private const string CaminhoLoja = Pasta + "ConfigLoja.asset";

        private static readonly int[] Precos = { 100, 300, 800 };

        private static readonly (ItemDaLoja tipo, int inicial, float sem, string[] nomes, float[] valores)[] Itens =
        {
            (ItemDaLoja.Roupa, 1, 3f, new[] { "Roupa de Lona", "Neoprene", "Traje Abissal" }, new[] { 3f, 4f, 5f }),
            (ItemDaLoja.Respirador, 0, 100f, new[] { "Snorkel", "Cilindro de Ar", "Pulmão de Coral" },
                new[] { 120f, 140f, 160f }),
            (ItemDaLoja.Mascara, 0, 0f, new[] { "Máscara Embaçada", "Máscara de Vidro", "Máscara de Cristal" },
                new[] { 0.25f, 0.5f, 0.75f }),
            (ItemDaLoja.Lanterna, 0, 0f, new[] { "Vela no Pote", "Lanterna de Mão", "Farol Abissal" },
                new[] { 0.25f, 0.5f, 0.75f }),
            (ItemDaLoja.PesDePato, 0, 2.5f,
                new[] { "Pé de Pato Remendado", "Nadadeira de Competição", "Nadadeira de Arraia" },
                new[] { 2.65f, 2.8f, 2.95f }),
        };

        private static readonly (string chave, string nome, int preco, string config, Vector2 tamanho, float recarga,
            int rapidez, int alcance)[] Armas =
        {
            ("arpao-de-madeira", "Arpão de Madeira", 0, "ConfigArpaoDeMadeira", new Vector2(1.3f, 0.9f), 0.5f, 2, 2),
            ("arpao-de-ferro", "Arpão de Ferro", 300, "ConfigArpaoDeFerro", new Vector2(1.3f, 0.9f), 0.35f, 4, 2),
            ("tridente-de-netuno", "Tridente de Netuno", 800, "ConfigTridenteDeNetuno", new Vector2(1.9f, 1.3f), 0.5f,
                2, 4),
        };

        [MenuItem("DeepDiver/Loja/Criar catálogo")]
        public static void Criar()
        {
            var configs = new ConfigArma[Armas.Length];
            for (int i = 0; i < Armas.Length; i++)
            {
                configs[i] = CriarArma(Armas[i].config, Armas[i].tamanho, Armas[i].recarga);
            }
            if (AssetDatabase.LoadAssetAtPath<ConfigLoja>(CaminhoLoja) != null)
            {
                Debug.Log("[Loja] A ConfigLoja já existe: ficou como está.");
                return;
            }
            var loja = ScriptableObject.CreateInstance<ConfigLoja>();
            var dados = new SerializedObject(loja);
            SerializedProperty itens = dados.FindProperty("itens");
            itens.arraySize = Itens.Length;
            for (int i = 0; i < Itens.Length; i++)
            {
                SerializedProperty item = itens.GetArrayElementAtIndex(i);
                item.FindPropertyRelative("tipo").enumValueIndex = (int)Itens[i].tipo;
                item.FindPropertyRelative("nivelInicial").intValue = Itens[i].inicial;
                item.FindPropertyRelative("valorSemNivel").floatValue = Itens[i].sem;
                SerializedProperty niveis = item.FindPropertyRelative("niveis");
                niveis.arraySize = Precos.Length;
                for (int n = 0; n < Precos.Length; n++)
                {
                    SerializedProperty nivel = niveis.GetArrayElementAtIndex(n);
                    nivel.FindPropertyRelative("nome").stringValue = Itens[i].nomes[n];
                    // O nível com que o jogador começa não tem preço.
                    nivel.FindPropertyRelative("preco").intValue = n < Itens[i].inicial ? 0 : Precos[n];
                    nivel.FindPropertyRelative("valor").floatValue = Itens[i].valores[n];
                }
            }
            SerializedProperty armas = dados.FindProperty("armas");
            armas.arraySize = Armas.Length;
            for (int i = 0; i < Armas.Length; i++)
            {
                SerializedProperty arma = armas.GetArrayElementAtIndex(i);
                arma.FindPropertyRelative("chave").stringValue = Armas[i].chave;
                arma.FindPropertyRelative("nome").stringValue = Armas[i].nome;
                arma.FindPropertyRelative("preco").intValue = Armas[i].preco;
                arma.FindPropertyRelative("config").objectReferenceValue = configs[i];
                arma.FindPropertyRelative("rapidez").intValue = Armas[i].rapidez;
                arma.FindPropertyRelative("alcance").intValue = Armas[i].alcance;
            }
            dados.ApplyModifiedPropertiesWithoutUndo();
            AssetDatabase.CreateAsset(loja, CaminhoLoja);
            AssetDatabase.SaveAssets();
            Debug.Log("[Loja] ConfigLoja criada.");
        }

        // O golpe começa no meio do mergulhador e vai para a frente, na altura da mão.
        private static ConfigArma CriarArma(string nome, Vector2 tamanho, float recarga)
        {
            string caminho = Pasta + nome + ".asset";
            var config = AssetDatabase.LoadAssetAtPath<ConfigArma>(caminho);
            if (config != null)
            {
                return config;
            }
            config = ScriptableObject.CreateInstance<ConfigArma>();
            var dados = new SerializedObject(config);
            dados.FindProperty("tamanhoDoGolpe").vector2Value = tamanho;
            dados.FindProperty("centroDoGolpe").vector2Value = new Vector2(tamanho.x / 2f, 0.125f);
            dados.FindProperty("tempoDeRecarga").floatValue = recarga;
            dados.ApplyModifiedPropertiesWithoutUndo();
            AssetDatabase.CreateAsset(config, caminho);
            return config;
        }

        /// <summary>Catálogo e regras de compra do DIVE-83. Escreve ok ou FALHA no log.</summary>
        [MenuItem("DeepDiver/Loja/Conferir catálogo e compras")]
        public static void Conferir()
        {
            var loja = AssetDatabase.LoadAssetAtPath<ConfigLoja>(CaminhoLoja);
            if (loja == null)
            {
                Criar();
                loja = AssetDatabase.LoadAssetAtPath<ConfigLoja>(CaminhoLoja);
            }
            if (loja == null)
            {
                Debug.LogError($"[Loja] FALHA achar {CaminhoLoja}");
                return;
            }
            int falhas = 0;
            void Ok(string nome, bool certo)
            {
                Debug.Log($"[Loja] {(certo ? "ok   " : "FALHA")} {nome}");
                falhas += certo ? 0 : 1;
            }
            bool Perto(float a, float b) => Mathf.Abs(a - b) < 0.0001f;

            var chaves = new System.Collections.Generic.List<string> { "DeepDiver.Perolas", "DeepDiver.Loja.ArmaEmUso" };
            foreach (ItemDaLoja tipo in Enum.GetValues(typeof(ItemDaLoja)))
            {
                chaves.Add("DeepDiver.Loja.Item." + tipo);
            }
            foreach (ConfigLoja.ArmaDaLoja arma in loja.Armas)
            {
                chaves.Add("DeepDiver.Loja.Arma." + arma.Chave);
            }
            var antes = new (bool tem, int numero, string texto)[chaves.Count];
            for (int i = 0; i < chaves.Count; i++)
            {
                antes[i] = (PlayerPrefs.HasKey(chaves[i]), PlayerPrefs.GetInt(chaves[i], 0),
                    PlayerPrefs.GetString(chaves[i], string.Empty));
            }
            Debug.Log($"[Loja] Pérolas antes do teste: {CarteiraDePerolas.Total}");
            void Zerar(int perolas)
            {
                chaves.ForEach(PlayerPrefs.DeleteKey);
                CarteiraDePerolas.Somar(perolas);
            }

            try
            {
                ConfigLoja.ArmaDaLoja madeira = loja.Armas[0], ferro = loja.Armas[1], tridente = loja.Armas[2];

                Zerar(0);
                Ok("jogador novo: Roupa no nível 1", ComprasDaLoja.Nivel(loja, ItemDaLoja.Roupa) == 1);
                foreach (ItemDaLoja tipo in new[]
                             { ItemDaLoja.Respirador, ItemDaLoja.Mascara, ItemDaLoja.Lanterna, ItemDaLoja.PesDePato })
                {
                    Ok($"jogador novo: {tipo} sem nível", ComprasDaLoja.Nivel(loja, tipo) == 0);
                }
                Ok("jogador novo: só o Arpão de Madeira, em uso", ComprasDaLoja.ArmaEmUso(loja) == madeira &&
                    ComprasDaLoja.Tem(loja, madeira) && !ComprasDaLoja.Tem(loja, ferro) && !ComprasDaLoja.Tem(loja, tridente));
                Ok("sem itens, os valores de hoje", ComprasDaLoja.Valor(loja, ItemDaLoja.Roupa) == 3f &&
                    ComprasDaLoja.Valor(loja, ItemDaLoja.Respirador) == 100f && ComprasDaLoja.Valor(loja, ItemDaLoja.Mascara) == 0f &&
                    ComprasDaLoja.Valor(loja, ItemDaLoja.Lanterna) == 0f && Perto(ComprasDaLoja.Valor(loja, ItemDaLoja.PesDePato), 2.5f));

                Zerar(150);
                Ok("150 pérolas: compra o Snorkel por 100", ComprasDaLoja.ComprarNivel(loja, ItemDaLoja.Respirador));
                Ok("sobram 50 e o Respirador fica no nível 1, com 120", CarteiraDePerolas.Total == 50 &&
                    ComprasDaLoja.Nivel(loja, ItemDaLoja.Respirador) == 1 && ComprasDaLoja.Valor(loja, ItemDaLoja.Respirador) == 120f);

                Zerar(99);
                Ok("99 pérolas: não compra a Vela de 100", !ComprasDaLoja.ComprarNivel(loja, ItemDaLoja.Lanterna) &&
                    CarteiraDePerolas.Total == 99 && ComprasDaLoja.Nivel(loja, ItemDaLoja.Lanterna) == 0);
                Ok("99 pérolas: não compra o Arpão de Ferro", !ComprasDaLoja.ComprarArma(loja, ferro) &&
                    CarteiraDePerolas.Total == 99 && !ComprasDaLoja.Tem(loja, ferro) && ComprasDaLoja.ArmaEmUso(loja) == madeira);

                Zerar(1100);
                Ok("Roupa: 1.100 pagam os níveis 2 e 3", ComprasDaLoja.ComprarNivel(loja, ItemDaLoja.Roupa) &&
                    ComprasDaLoja.ComprarNivel(loja, ItemDaLoja.Roupa) && CarteiraDePerolas.Total == 0 &&
                    ComprasDaLoja.Valor(loja, ItemDaLoja.Roupa) == 5f);
                Zerar(9999);
                foreach (ItemDaLoja tipo in Enum.GetValues(typeof(ItemDaLoja)))
                {
                    int compras = 0;
                    while (compras < 10 && ComprasDaLoja.ComprarNivel(loja, tipo))
                    {
                        compras++;
                    }
                    int total = CarteiraDePerolas.Total;
                    Ok($"{tipo}: para no nível 3 e não cobra depois", ComprasDaLoja.Nivel(loja, tipo) == 3 &&
                        compras == 3 - loja.DoTipo(tipo).NivelInicial && !ComprasDaLoja.ComprarNivel(loja, tipo) &&
                        CarteiraDePerolas.Total == total);
                }
                Ok("tudo comprado custa 5.900", CarteiraDePerolas.Total == 9999 - 5900);

                Zerar(1200);
                int avisos = 0;
                void Contar() => avisos++;
                ComprasDaLoja.AoMudar += Contar;
                Ok("Tridente antes do Ferro: compra e entra em uso", ComprasDaLoja.ComprarArma(loja, tridente) &&
                    CarteiraDePerolas.Total == 400 && ComprasDaLoja.ArmaEmUso(loja) == tridente && !ComprasDaLoja.Tem(loja, ferro));
                Ok("não usa arma que não tem", !ComprasDaLoja.Usar(loja, ferro) && ComprasDaLoja.ArmaEmUso(loja) == tridente);
                Ok("Ferro entra em uso e o Tridente continua comprado", ComprasDaLoja.ComprarArma(loja, ferro) &&
                    CarteiraDePerolas.Total == 100 && ComprasDaLoja.ArmaEmUso(loja) == ferro && ComprasDaLoja.Tem(loja, tridente));
                Ok("não paga duas vezes pela mesma arma", !ComprasDaLoja.ComprarArma(loja, tridente) && CarteiraDePerolas.Total == 100);
                Ok("trocar é de graça, também para a inicial", ComprasDaLoja.Usar(loja, tridente) &&
                    ComprasDaLoja.ArmaEmUso(loja) == tridente && ComprasDaLoja.Usar(loja, madeira) &&
                    ComprasDaLoja.ArmaEmUso(loja) == madeira && CarteiraDePerolas.Total == 100);
                ComprasDaLoja.AoMudar -= Contar;
                Ok("avisa a tela só quando algo muda", avisos == 4);

                Ok("Madeira: recarga 0,5 e golpe 1,3 x 0,9", Perto(madeira.Config.TempoDeRecarga, 0.5f) &&
                    madeira.Config.TamanhoDoGolpe == new Vector2(1.3f, 0.9f));
                Ok("Ferro: recarga 0,35 e golpe 1,3 x 0,9", Perto(ferro.Config.TempoDeRecarga, 0.35f) &&
                    ferro.Config.TamanhoDoGolpe == new Vector2(1.3f, 0.9f));
                Ok("Tridente: recarga 0,5 e golpe 1,9 x 1,3, do corpo para a frente",
                    Perto(tridente.Config.TempoDeRecarga, 0.5f) && tridente.Config.TamanhoDoGolpe == new Vector2(1.9f, 1.3f) &&
                    Perto(tridente.Config.CentroDoGolpe(1).x, 0.95f));
            }
            catch (Exception erro)
            {
                Ok($"terminar sem erro: {erro}", false);
            }
            finally
            {
                for (int i = 0; i < chaves.Count; i++)
                {
                    PlayerPrefs.DeleteKey(chaves[i]);
                    if (antes[i].tem && antes[i].texto.Length > 0)
                    {
                        PlayerPrefs.SetString(chaves[i], antes[i].texto);
                    }
                    else if (antes[i].tem)
                    {
                        PlayerPrefs.SetInt(chaves[i], antes[i].numero);
                    }
                }
                PlayerPrefs.Save();
            }
            Debug.Log($"[Loja] Pérolas depois do teste: {CarteiraDePerolas.Total}");
            Debug.Log(falhas == 0 ? "[Loja] Catálogo e compras conferidos." : $"[Loja] {falhas} falha(s).");
        }
    }
}
