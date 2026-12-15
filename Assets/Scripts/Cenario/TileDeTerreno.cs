using UnityEngine;
using UnityEngine.Tilemaps;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Rule Tile da areia e da rocha. O chão e as paredes ficam em Tilemaps separados, por causa
    /// da colisão, e o Rule Tile comum só olha o próprio Tilemap. Este considera vizinho qualquer
    /// terreno da mesma grade: a borda só aparece virada para a água, e não abre fresta no encontro.
    /// </summary>
    [CreateAssetMenu(fileName = "TileDeTerreno", menuName = "DeepDiver/Tile de terreno")]
    public class TileDeTerreno : RuleTile
    {
        public override bool RuleMatches(TilingRule rule, Vector3Int position, ITilemap tilemap, ref Matrix4x4 transform)
        {
            transform = Matrix4x4.identity;
            Transform grade = tilemap.GetComponent<Tilemap>().transform.parent;
            int total = Mathf.Min(rule.m_Neighbors.Count, rule.m_NeighborPositions.Count);
            for (int i = 0; i < total; i++)
            {
                bool pedeTerreno = rule.m_Neighbors[i] == TilingRuleOutput.Neighbor.This;
                if (TemTerreno(grade, position + rule.m_NeighborPositions[i]) != pedeTerreno)
                {
                    return false;
                }
            }
            return true;
        }

        private static bool TemTerreno(Transform grade, Vector3Int celula)
        {
            foreach (Transform filho in grade)
            {
                if (filho.TryGetComponent(out Tilemap mapa) && mapa.GetTile(celula) is TileDeTerreno)
                {
                    return true;
                }
            }
            return false;
        }
    }
}
