using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Configura a importação dos WAV de Assets/Audio: os efeitos ficam descomprimidos na memória,
    /// para tocarem sem atraso. Rode depois de acrescentar um som.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.ImportarSons.Importar
    /// </summary>
    public static class ImportarSons
    {
        private const string Pasta = "Assets/Audio";

        [MenuItem("DeepDiver/Arte/Configurar sons")]
        public static void Importar()
        {
            string[] sons = AssetDatabase.FindAssets("t:AudioClip", new[] { Pasta });
            foreach (string som in sons)
            {
                var importador = (AudioImporter)AssetImporter.GetAtPath(AssetDatabase.GUIDToAssetPath(som));
                AudioImporterSampleSettings ajustes = importador.defaultSampleSettings;
                ajustes.loadType = AudioClipLoadType.DecompressOnLoad;
                ajustes.compressionFormat = AudioCompressionFormat.PCM;
                ajustes.preloadAudioData = true;
                importador.defaultSampleSettings = ajustes;
                importador.SaveAndReimport();
            }
            Debug.Log($"[DeepDiver] Importação configurada: {sons.Length} sons.");
        }
    }
}
