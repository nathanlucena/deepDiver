using DeepDiver.Cenario;
using DeepDiver.Hud;
using DeepDiver.Jogador;
using DeepDiver.Tela;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Tilemaps;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Põe na Fase_Teste a profundidade da partida (DIVE-65) e a descida infinita (DIVE-66), no objeto do
    /// GerenciadorDaFase, e liga quem as usa, inclusive o baú a cada 4 andares (DIVE-67). Rode depois do Montar andares e paredes e do Montar fundo, que
    /// recriam as peças que a descida leva. Pode rodar de novo: só acerta as referências.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.LigarDescida.LigarNaFaseTeste
    /// </summary>
    public static class LigarDescida
    {
        [MenuItem("DeepDiver/Cena/Ligar profundidade e descida")]
        public static void LigarNaFaseTeste()
        {
            if (!MontarAndares.AbrirFaseTeste(out Scene cena, out GameObject raiz, out _))
            {
                return;
            }
            var gerenciador = Object.FindAnyObjectByType<GerenciadorDaFase>();
            var peixes = Object.FindAnyObjectByType<PosicionadorDePeixes>();
            var peixesNaTela = Object.FindAnyObjectByType<PeixesNaTela>();
            var fase = raiz.GetComponent<Fase>();
            var mergulhador = Object.FindAnyObjectByType<Mergulhador>();
            var cameraDaFase = Object.FindAnyObjectByType<CameraVerticalFixa>();
            Transform grade = raiz.transform.Find("Grade");
            Transform paredes = raiz.transform.Find("Paredes");
            Transform fundo = raiz.transform.Find("Fundo");
            Transform superficie = raiz.transform.Find("Superficie");
            if (gerenciador == null || peixes == null || peixesNaTela == null || fase == null || mergulhador == null
                || cameraDaFase == null || grade == null || paredes == null || fundo == null || superficie == null)
            {
                Debug.LogError("[DeepDiver] Faltou na cena o GerenciadorDaFase, o PosicionadorDePeixes, o PeixesNaTela, " +
                               "o Mergulhador, a CameraVerticalFixa ou, dentro da Fase, a Grade, as Paredes, o Fundo ou " +
                               "a Superficie. Nada foi alterado.");
                return;
            }

            Object config = new SerializedObject(peixes).FindProperty("config").objectReferenceValue;
            ProfundidadeDaPartida profundidade = Obter<ProfundidadeDaPartida>(gerenciador.gameObject);
            Ligar(profundidade, ("config", config), ("fase", fase));
            Ligar(peixes, ("profundidade", profundidade));
            Ligar(peixesNaTela, ("profundidade", profundidade));
            Ligar(gerenciador, ("profundidade", profundidade));
            if (gerenciador.TryGetComponent(out ChegadaAoBau chegada))
            {
                Ligar(chegada, ("config", config));
            }
            else
            {
                Debug.LogWarning("[DeepDiver] Sem o ChegadaAoBau na cena, o baú não aparece. Rode o Montar navio.");
            }

            var chaos = new Object[fase.QuantidadeDeAndares];
            for (int andar = 1; andar <= chaos.Length; andar++)
            {
                chaos[andar - 1] = Mapa(grade, $"Chao_Andar_{andar}");
            }
            DescidaDosAndares descida = Obter<DescidaDosAndares>(gerenciador.gameObject);
            Ligar(descida, ("gerenciador", gerenciador), ("profundidade", profundidade), ("config", config),
                ("fase", fase), ("peixes", peixes), ("mergulhador", mergulhador), ("cameraDaFase", cameraDaFase),
                ("enfeites", Mapa(grade, "Enfeites")), ("fundo", fundo));
            LigarLista(descida, "chaos", chaos);
            LigarLista(descida, "paredes", Mapa(paredes, "Parede_Esquerda"), Mapa(paredes, "Parede_Direita"));
            Transform topo = fundo.Find("Acima");
            LigarLista(descida, "presosATela", fundo.Find("Base"), superficie, topo);
            Ligar(descida, ("topo", topo != null ? topo.GetComponent<SpriteRenderer>() : null));
            LigarCores(descida, "aguaDosCenarios", MontarFundo.AguaDosCenarios);

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Debug.Log("[DeepDiver] Profundidade da partida e descida ligadas na Fase_Teste.");
        }

        private static Tilemap Mapa(Transform pai, string nome)
        {
            Transform filho = pai.Find(nome);
            return filho != null ? filho.GetComponent<Tilemap>() : null;
        }

        private static void LigarLista(Object alvo, string campo, params Object[] valores)
        {
            var ajustes = new SerializedObject(alvo);
            SerializedProperty lista = ajustes.FindProperty(campo);
            lista.arraySize = valores.Length;
            for (int i = 0; i < valores.Length; i++)
            {
                if (valores[i] == null)
                {
                    Debug.LogError($"[DeepDiver] {alvo.GetType().Name}: faltou o item {i + 1} de {campo}.", alvo);
                }
                lista.GetArrayElementAtIndex(i).objectReferenceValue = valores[i];
            }
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        private static void LigarCores(Object alvo, string campo, Color[] cores)
        {
            var ajustes = new SerializedObject(alvo);
            SerializedProperty lista = ajustes.FindProperty(campo);
            lista.arraySize = cores.Length;
            for (int i = 0; i < cores.Length; i++)
            {
                lista.GetArrayElementAtIndex(i).colorValue = cores[i];
            }
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }

        private static T Obter<T>(GameObject objeto) where T : Component
        {
            return objeto.TryGetComponent(out T componente) ? componente : objeto.AddComponent<T>();
        }

        private static void Ligar(Object alvo, params (string campo, Object valor)[] campos)
        {
            var ajustes = new SerializedObject(alvo);
            foreach ((string campo, Object valor) in campos)
            {
                SerializedProperty propriedade = ajustes.FindProperty(campo);
                if (propriedade == null || valor == null)
                {
                    Debug.LogError($"[DeepDiver] {alvo.GetType().Name}: não consegui ligar o campo {campo}.", alvo);
                    continue;
                }
                propriedade.objectReferenceValue = valor;
            }
            ajustes.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
