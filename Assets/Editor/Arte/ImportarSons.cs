using System.IO;
using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Configura a importação dos WAV de Assets/Audio: os efeitos ficam descomprimidos na memória,
    /// para tocarem sem atraso, e o ambiente, que é longo, fica em Vorbis na memória. Rode depois de acrescentar um som.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.ImportarSons.Importar
    /// </summary>
    public static class ImportarSons
    {
        private const string Pasta = "Assets/Audio";
        private const string Ambiente = "ambiente";

        private const float QualidadeDoVorbis = 0.6f;

        [MenuItem("DeepDiver/Arte/Configurar sons")]
        public static void Importar()
        {
            string[] sons = AssetDatabase.FindAssets("t:AudioClip", new[] { Pasta });
            foreach (string som in sons)
            {
                var importador = (AudioImporter)AssetImporter.GetAtPath(AssetDatabase.GUIDToAssetPath(som));
                AudioImporterSampleSettings ajustes = importador.defaultSampleSettings;
                bool longo = Path.GetFileNameWithoutExtension(importador.assetPath) == Ambiente;
                ajustes.loadType = longo ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad;
                ajustes.compressionFormat = longo ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.PCM;
                ajustes.quality = longo ? QualidadeDoVorbis : 1f;
                ajustes.preloadAudioData = true;
                importador.defaultSampleSettings = ajustes;
                importador.SaveAndReimport();
            }
            Debug.Log($"[DeepDiver] Importação configurada: {sons.Length} sons.");
        }
    }
}
