using System.Collections.Generic;
using DeepDiver.Cartas;
using DeepDiver.Cenario;
using DeepDiver.Coletaveis;
using DeepDiver.Combate;
using DeepDiver.Jogador;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Cria a ConfigCartas se ela não existir e põe as CartasDaPartida (DIVE-76) e os EfeitosDasCartas (DIVE-78) na
    /// Fase_Teste, no objeto do GerenciadorDaFase. Pode rodar de novo: só acerta as referências, e os valores da config ficam como estão. O Conferir
    /// testa as regras do sorteio sem abrir a cena.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.LigarCartas.LigarNaFaseTeste
    /// -executeMethod DeepDiver.EditorTools.LigarCartas.Conferir
    /// </summary>
    public static class LigarCartas
    {
        private const string CaminhoConfig = "Assets/Settings/ConfigCartas.asset";

        [MenuItem("DeepDiver/Cena/Ligar cartas do baú")]
        public static void LigarNaFaseTeste()
        {
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out _, out _))
            {
                return;
            }
            var gerenciador = Object.FindAnyObjectByType<GerenciadorDaFase>();
            var mergulhador = Object.FindAnyObjectByType<Mergulhador>();
            var respiracao = Object.FindAnyObjectByType<Respiracao>();
            var drops = Object.FindAnyObjectByType<DropsDaFase>();
            Arma arma = mergulhador != null ? mergulhador.GetComponentInChildren<Arma>(true) : null;
            if (gerenciador == null || mergulhador == null || respiracao == null || drops == null || arma == null)
            {
                Debug.LogError("[DeepDiver] Faltou na cena o GerenciadorDaFase, o Mergulhador com a Arma, a Respiracao " +
                               "ou o DropsDaFase. Nada foi alterado.");
                return;
            }
            var config = CriarConfig();
            var cartas = new SerializedObject(PecasDaInterface.Obter<CartasDaPartida>(gerenciador.gameObject));
            cartas.FindProperty("config").objectReferenceValue = config;
            cartas.ApplyModifiedPropertiesWithoutUndo();

            var efeitos = new SerializedObject(PecasDaInterface.Obter<EfeitosDasCartas>(gerenciador.gameObject));
            efeitos.FindProperty("cartas").objectReferenceValue = cartas.targetObject;
            efeitos.FindProperty("vidaDoMergulhador").objectReferenceValue = mergulhador.GetComponent<Vida>();
            efeitos.FindProperty("arma").objectReferenceValue = arma;
            efeitos.FindProperty("respiracao").objectReferenceValue = respiracao;
            efeitos.FindProperty("drops").objectReferenceValue = drops;
            efeitos.ApplyModifiedPropertiesWithoutUndo();

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Cartas do baú ligadas na Fase_Teste.");
        }

        private static ConfigCartas CriarConfig()
        {
            if (AssetDatabase.LoadAssetAtPath<ConfigCartas>(CaminhoConfig) == null)
            {
                AssetDatabase.CreateAsset(ScriptableObject.CreateInstance<ConfigCartas>(), CaminhoConfig);
                AssetDatabase.SaveAssets();
                AssetDatabase.ImportAsset(CaminhoConfig, ImportAssetOptions.ForceSynchronousImport);
            }
            // Recarrega do disco: a instância em memória pode ser trocada na importação.
            return AssetDatabase.LoadAssetAtPath<ConfigCartas>(CaminhoConfig);
        }

        /// <summary>Os critérios de pronto do DIVE-76, com mil sorteios cada. Escreve ok ou FALHA no log.</summary>
        [MenuItem("DeepDiver/Cartas/Conferir sorteio")]
        public static void Conferir()
        {
            var config = CriarConfig();
            var saida = new List<CartaOferecida>();
            var aleatorio = new System.Random(7);
            int falhas = 0;
            void Ok(string nome, bool certo)
            {
                Debug.Log($"[Cartas] {(certo ? "ok   " : "FALHA")} {nome}");
                falhas += certo ? 0 : 1;
            }
            int[] Niveis(params (TipoDeCarta tipo, int nivel)[] tem)
            {
                var n = new int[6];
                foreach (var (tipo, nivel) in tem) n[(int)tipo] = nivel;
                return n;
            }
            bool Sempre(int[] niveis, int profundidade, System.Func<List<CartaOferecida>, bool> regra)
            {
                for (int i = 0; i < 1000; i++)
                {
                    SorteioDeCartas.Sortear(niveis, config.TetoDoBau(profundidade), config.CartasPorBau, aleatorio.Next, saida);
                    if (!regra(saida)) return false;
                }
                return true;
            }
            bool Diferentes(List<CartaOferecida> l)
            {
                var vistos = new HashSet<TipoDeCarta>();
                foreach (var c in l) if (!vistos.Add(c.Tipo)) return false;
                return true;
            }

            Ok("andar 4: 3 cartas diferentes, todas de nível I",
                Sempre(new int[6], 4, l => l.Count == 3 && Diferentes(l) && l.TrueForAll(c => c.NivelNovo == 1)));
            var mareI = Niveis((TipoDeCarta.MareRapida, 1));
            bool apareceII = false;
            Ok("andar 8 com Maré Rápida I: se ela sai, é I para II",
                Sempre(mareI, 8, l => l.TrueForAll(c => c.Tipo != TipoDeCarta.MareRapida || (apareceII = c.NivelNovo == 2))));
            Ok("andar 8 com Maré Rápida I: ela aparece em algum sorteio", apareceII);
            Ok("andar 4 com Maré Rápida I: ela não aparece",
                Sempre(mareI, 4, l => l.Count == 3 && l.TrueForAll(c => c.Tipo != TipoDeCarta.MareRapida)));
            var quaseTudo = Niveis((TipoDeCarta.CoracaoDeCoral, 5), (TipoDeCarta.MareRapida, 5), (TipoDeCarta.ConchaIma, 5),
                (TipoDeCarta.BolhaEscudo, 5), (TipoDeCarta.Guelras, 4), (TipoDeCarta.OstraDaSorte, 3));
            Ok("andar 40, quase tudo em V: só as 2 possíveis, sem as em V",
                Sempre(quaseTudo, 40, l => l.Count == 2 && Diferentes(l) && l.TrueForAll(c => c.NivelAtual < 5)));
            Ok("teto: andar 4 é I, 8 é II, 12 é III, 20 é V, 40 continua V",
                config.TetoDoBau(4) == 1 && config.TetoDoBau(8) == 2 && config.TetoDoBau(12) == 3 && config.TetoDoBau(20) == 5
                && config.TetoDoBau(40) == 5);

            // DIVE-78: os números das cartas que só mudam valores.
            var drops = AssetDatabase.LoadAssetAtPath<ConfigDrops>("Assets/Settings/ConfigDrops.asset");
            var arma = AssetDatabase.LoadAssetAtPath<ConfigArma>("Assets/Settings/ConfigFaca.asset");
            var vida = AssetDatabase.LoadAssetAtPath<ConfigVida>("Assets/Settings/VidaMergulhador.asset");
            Ok("Maré Rápida II: recarga de 0,5 s vira 0,4 s",
                arma != null && Mathf.Approximately(arma.TempoDeRecarga * (1f - config.RecargaAMenos(2)), 0.4f));
            Ok("Ostra da Sorte V com o combo nível 3 (30%): a dupla dá 75%",
                drops != null && Mathf.Approximately(SorteioDeDrops.ChanceDaDupla(0.3f, config.DuplaAMais(5),
                    drops.TetoDaDupla), 0.75f));
            Ok("Coração de Coral I com 3 de vida: máxima 4",
                vida != null && vida.VidaMaxima + Mathf.Min(config.VidaAMais(1), config.TetoDeVida - vida.VidaMaxima) == 4);
            Ok("Coração de Coral V no teto: máxima não passa de 10",
                vida != null && vida.VidaMaxima + Mathf.Min(config.VidaAMais(5) + 5, config.TetoDeVida - vida.VidaMaxima) == 10);
            Ok("Guelras I: o oxigênio dura 15% a mais", Mathf.Approximately(1f / (1f / (1f + config.OxigenioAMais(1))), 1.15f));
            Debug.Log(falhas == 0 ? "[Cartas] Sorteio conferido." : $"[Cartas] {falhas} conferência(s) falharam.");
        }
    }
}
