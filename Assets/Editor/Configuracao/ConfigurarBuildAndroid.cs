using UnityEditor;
using UnityEditor.Build;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Player Settings do Android (DIVE-3). Não troca a plataforma ativa nem gera build:
    /// isso precisa do módulo Android Build Support instalado no Unity Hub.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.ConfigurarBuildAndroid.Configurar
    /// </summary>
    public static class ConfigurarBuildAndroid
    {
        public const string NomeDoJogo = "DeepDiver";
        public const string Empresa = "nathanlucena";
        public const string Pacote = "com.nathanlucena.deepdiver";

        [MenuItem("DeepDiver/Configuração/Player Settings do Android")]
        public static void Configurar()
        {
            PlayerSettings.companyName = Empresa;
            PlayerSettings.productName = NomeDoJogo;
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android, Pacote);
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Standalone, Pacote);

            // Só retrato: o jogo é vertical.
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.Portrait;
            PlayerSettings.allowedAutorotateToPortrait = true;
            PlayerSettings.allowedAutorotateToPortraitUpsideDown = false;
            PlayerSettings.allowedAutorotateToLandscapeLeft = false;
            PlayerSettings.allowedAutorotateToLandscapeRight = false;

            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            // Unity 6.7 aceita Android 8.0 (API 26) ou mais novo.
            PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel26;

            AssetDatabase.SaveAssets();

            Debug.Log($"[DeepDiver] Player Settings: {PlayerSettings.productName}, " +
                      $"{PlayerSettings.GetApplicationIdentifier(NamedBuildTarget.Android)}, " +
                      $"{PlayerSettings.defaultInterfaceOrientation}, " +
                      $"{PlayerSettings.GetScriptingBackend(NamedBuildTarget.Android)}, " +
                      $"{PlayerSettings.Android.targetArchitectures}, " +
                      $"min {PlayerSettings.Android.minSdkVersion}");
        }
    }
}
