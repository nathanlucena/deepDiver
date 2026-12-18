using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Lista de cenas do build: o app abre na primeira, a praia, e depois vem a fase. Outras cenas que já
    /// estejam na lista continuam, no fim.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.ConfigurarCenasDoBuild.Configurar
    /// </summary>
    public static class ConfigurarCenasDoBuild
    {
        private static readonly string[] EmOrdem = { MontarPraia.CaminhoCena, CriarFaseTeste.CaminhoCena };

        [MenuItem("DeepDiver/Configuração/Cenas do build")]
        public static void Configurar()
        {
            List<EditorBuildSettingsScene> cenas = EmOrdem
                .Where(caminho => AssetDatabase.LoadAssetAtPath<SceneAsset>(caminho) != null)
                .Select(caminho => new EditorBuildSettingsScene(caminho, true)).ToList();
            cenas.AddRange(EditorBuildSettings.scenes.Where(cena => !EmOrdem.Contains(cena.path)));
            EditorBuildSettings.scenes = cenas.ToArray();
            AssetDatabase.SaveAssets();
            Debug.Log($"[DeepDiver] Cenas do build: {string.Join(", ", cenas.Select(cena => cena.path))}");
        }
    }
}
