using DeepDiver.Cenario;
using UnityEngine;
using UnityEngine.UI;

namespace DeepDiver.Hud
{
    /// <summary>
    /// Mostra o oxigênio do mergulhador embaixo dos corações: azul no normal, vermelho e piscando no alerta, e
    /// a bolha apagada com a barra vazia. O limite do alerta é o do socorro das bolhas, na ConfigRespiracao.
    /// </summary>
    [RequireComponent(typeof(Canvas))]
    public class OxigenioNaTela : MonoBehaviour
    {
        private enum Estado
        {
            SemDesenho,
            Normal,
            Alerta1,
            Alerta2,
            Vazia
        }

        [SerializeField] private Respiracao respiracao;

        [Tooltip("Segundos de cada um dos dois momentos do alerta, no tempo do jogo.")]
        [SerializeField, Min(0.05f)] private float tempoDoPisca = 0.25f;

        [Header("Peças")]
        [SerializeField] private Image aro;
        [SerializeField] private Image bolha;
        [SerializeField] private Image trilho;
        [SerializeField] private Image cheiaNormal;
        [SerializeField] private Image cheiaDoAlerta;
        [SerializeField] private Image risco;

        [Header("Desenhos")]
        [SerializeField] private Sprite bolhaCheia;
        [SerializeField] private Sprite bolhaVazia;
        [SerializeField] private Sprite trilhoNormal;
        [SerializeField] private Sprite trilhoDoAlerta;
        [SerializeField] private Sprite alerta1;
        [SerializeField] private Sprite alerta2;

        private Estado estado;
        private float inicioDoAlerta;
        private int pixelsMostrados = -1;

        private void Update()
        {
            Estado novo = LerEstado();
            if (novo != estado)
            {
                Vestir(novo);
            }
            if (estado != Estado.Vazia)
            {
                Encher(estado == Estado.Normal ? cheiaNormal : cheiaDoAlerta);
            }
        }

        private Estado LerEstado()
        {
            if (respiracao.Vazia)
            {
                return Estado.Vazia;
            }
            if (!respiracao.EmAlerta)
            {
                return Estado.Normal;
            }
            if (estado != Estado.Alerta1 && estado != Estado.Alerta2)
            {
                inicioDoAlerta = Time.time;
            }
            return (int)((Time.time - inicioDoAlerta) / tempoDoPisca) % 2 == 0 ? Estado.Alerta1 : Estado.Alerta2;
        }

        private void Vestir(Estado novo)
        {
            estado = novo;
            bool normal = novo == Estado.Normal;
            bolha.sprite = novo == Estado.Vazia ? bolhaVazia : bolhaCheia;
            trilho.sprite = normal ? trilhoNormal : trilhoDoAlerta;
            risco.enabled = normal;
            cheiaNormal.enabled = normal;
            cheiaDoAlerta.enabled = novo == Estado.Alerta1 || novo == Estado.Alerta2;
            cheiaDoAlerta.sprite = novo == Estado.Alerta2 ? alerta2 : alerta1;
            aro.enabled = novo == Estado.Alerta2;
            pixelsMostrados = -1;
        }

        // De pixel em pixel da arte, e só quando ele muda: cada mudança refaz o desenho deste Canvas.
        private void Encher(Image cheia)
        {
            float largura = cheia.sprite.rect.width;
            int pixels = Mathf.Max(1, Mathf.RoundToInt(respiracao.Fracao * largura));
            if (pixels != pixelsMostrados)
            {
                pixelsMostrados = pixels;
                cheia.fillAmount = pixels / largura;
            }
        }
    }
}
