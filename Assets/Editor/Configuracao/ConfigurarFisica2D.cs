using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Camadas do jogo e matriz de colisão 2D (DIVE-6).
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.ConfigurarFisica2D.Configurar
    /// </summary>
    public static class ConfigurarFisica2D
    {
        public const int Mergulhador = 6;
        public const int Peixe = 7;
        public const int Chao = 8;
        public const int Parede = 9;
        public const int Ataque = 10;
        public const int Coletavel = 11;

        private static readonly string[] Nomes =
        {
            "Mergulhador", "Peixe", "Chao", "Parede", "Ataque", "Coletavel"
        };

        [MenuItem("DeepDiver/Configuração/Camadas e matriz de colisão 2D")]
        public static void Configurar()
        {
            if (!ConfigurarCamadas())
            {
                return;
            }
            ConfigurarMatriz();
            AssetDatabase.SaveAssets();
            Debug.Log("[DeepDiver] Camadas e matriz de colisão 2D configuradas.");
        }

        private static bool ConfigurarCamadas()
        {
            var tagManager = new SerializedObject(
                AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0]);
            SerializedProperty camadas = tagManager.FindProperty("layers");

            for (int i = 0; i < Nomes.Length; i++)
            {
                SerializedProperty camada = camadas.GetArrayElementAtIndex(Mergulhador + i);
                if (!string.IsNullOrEmpty(camada.stringValue) && camada.stringValue != Nomes[i])
                {
                    Debug.LogError($"[DeepDiver] A camada {Mergulhador + i} já se chama " +
                                   $"'{camada.stringValue}'. Nada foi alterado.");
                    return false;
                }
                camada.stringValue = Nomes[i];
            }

            tagManager.ApplyModifiedPropertiesWithoutUndo();
            return true;
        }

        private static void ConfigurarMatriz()
        {
            var fisica = new SerializedObject(
                AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/Physics2DSettings.asset")[0]);
            SerializedProperty matriz = fisica.FindProperty("m_LayerCollisionMatrix");

            for (int outra = 0; outra < 32; outra++)
            {
                // Ataque só colide com Peixe.
                Definir(matriz, Ataque, outra, outra == Peixe);
                // Coletavel só colide com Mergulhador.
                Definir(matriz, Coletavel, outra, outra == Mergulhador);
            }
            // Peixe não colide com Peixe.
            Definir(matriz, Peixe, Peixe, false);

            fisica.ApplyModifiedPropertiesWithoutUndo();
        }

        private static void Definir(SerializedProperty matriz, int a, int b, bool colide)
        {
            Marcar(matriz, a, b, colide);
            Marcar(matriz, b, a, colide);
        }

        private static void Marcar(SerializedProperty matriz, int linha, int coluna, bool colide)
        {
            SerializedProperty item = matriz.GetArrayElementAtIndex(linha);
            uint valor = (uint)item.longValue;
            uint bit = 1u << coluna;
            valor = colide ? valor | bit : valor & ~bit;
            item.longValue = valor;
        }
    }
}
