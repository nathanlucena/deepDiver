using UnityEngine;

namespace DeepDiver.Jogador
{
    /// <summary>Física da água aplicada ao Rigidbody2D de quem está nela.</summary>
    [CreateAssetMenu(fileName = "ConfigAgua", menuName = "DeepDiver/Config da água")]
    public class ConfigAgua : ScriptableObject
    {
        [Tooltip("Gravity Scale do corpo na água. 1 é a gravidade normal.")]
        [SerializeField, Min(0f)] private float escalaGravidade = 0.5f;

        [Tooltip("Linear Damping do corpo. Quanto maior, mais devagar ele afunda e mais cedo o impulso acaba.")]
        [SerializeField, Min(0f)] private float resistencia = 2f;

        public void AplicarEm(Rigidbody2D corpo)
        {
            corpo.gravityScale = escalaGravidade;
            corpo.linearDamping = resistencia;
        }
    }
}
