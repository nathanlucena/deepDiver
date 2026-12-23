using UnityEngine;

namespace DeepDiver.Combate
{
    /// <summary>
    /// Mostra a recarga no próprio desenho da arma: do cabo até onde a carga chegou, o sprite normal; dali até a
    /// ponta, o mesmo sprite escurecido. A carga anda uma coluna de pixels por vez, da esquerda do sprite (o cabo)
    /// para a direita (a ponta); virado para a esquerda, o pai espelhado leva o desenho junto.
    /// O cabo, antes da coluna de início, fica sempre aceso: a carga anda dali até a ponta.
    /// Usa só o sprite que já existe: as partes são recortes dele, criados uma vez ao montar, e ficam em dois
    /// filhos do desenho. Durante a recarga o desenho original fica transparente, sem ser desligado, porque
    /// quem liga e desliga os sprites é a Vida, ao piscar, e os filhos copiam isso.
    /// </summary>
    public class PreenchimentoDaArma
    {
        private readonly SpriteRenderer desenho;
        private readonly SpriteRenderer carregada;
        private readonly SpriteRenderer descarregada;
        private readonly Color corOriginal;
        private readonly Color corInvisivel;
        private readonly float pixelsPorUnidade;
        private readonly float pivoX;
        private readonly int largura;
        private readonly int inicio;

        // Índice = colunas carregadas. As duas listas vão do início até largura - 1; sem cabo (início 0), a carregada 0 não existe.
        private readonly Sprite[] partesCarregadas;
        private readonly Sprite[] partesDescarregadas;

        private int colunas;

        public PreenchimentoDaArma(SpriteRenderer desenho, Color corDescarregada, int inicioDaCarga)
        {
            this.desenho = desenho;
            corOriginal = desenho.color;
            corInvisivel = new Color(corOriginal.r, corOriginal.g, corOriginal.b, 0f);

            Sprite original = desenho.sprite;
            Rect area = original.packed ? original.textureRect : original.rect;
            pixelsPorUnidade = original.pixelsPerUnit;
            pivoX = original.pivot.x;
            largura = Mathf.Max(1, Mathf.RoundToInt(area.width));
            inicio = Mathf.Clamp(inicioDaCarga, 0, largura - 1);
            var pivo = new Vector2(0f, original.pivot.y / area.height);

            partesCarregadas = new Sprite[largura];
            partesDescarregadas = new Sprite[largura];
            for (int coluna = inicio; coluna < largura; coluna++)
            {
                if (coluna > 0)
                {
                    partesCarregadas[coluna] = Recortar(original.texture, area, 0, coluna, pivo);
                }
                partesDescarregadas[coluna] = Recortar(original.texture, area, coluna, largura - coluna, pivo);
            }

            carregada = CriarParte(desenho, "Carregada", corOriginal);
            descarregada = CriarParte(desenho, "Descarregada", corDescarregada * corOriginal);
            colunas = largura;
            Aplicar();
        }

        /// <summary>Tira as partes e os recortes e devolve o desenho como estava. Depois disto, não use mais.</summary>
        public void Desfazer()
        {
            if (desenho != null)
            {
                desenho.color = corOriginal;
            }
            foreach (SpriteRenderer parte in new[] { carregada, descarregada })
            {
                if (parte != null)
                {
                    parte.enabled = false;
                    Object.Destroy(parte.gameObject);
                }
            }
            for (int i = inicio; i < largura; i++)
            {
                Object.Destroy(partesCarregadas[i]);
                Object.Destroy(partesDescarregadas[i]);
            }
        }

        /// <summary>
        /// Atualiza o desenho. Chame no LateUpdate, depois da Vida. Cheia só com <paramref name="pronta"/>: até lá,
        /// a última coluna espera, para a arma nunca parecer pronta antes de poder golpear.
        /// </summary>
        /// <param name="carga">Quanto da recarga já passou, de 0 a 1.</param>
        public void Mostrar(float carga, bool pronta)
        {
            int novas = pronta ? largura : Mathf.Clamp(inicio + Mathf.FloorToInt(carga * (largura - inicio)), inicio, largura - 1);
            if (novas != colunas)
            {
                colunas = novas;
                Aplicar();
            }
            // A Vida pisca o desenho ligando e desligando o renderer: as partes acompanham.
            bool visivel = desenho.enabled && colunas < largura;
            carregada.enabled = visivel && colunas > 0;
            descarregada.enabled = visivel;
        }

        private void Aplicar()
        {
            bool cheia = colunas >= largura;
            desenho.color = cheia ? corOriginal : corInvisivel;
            if (cheia)
            {
                carregada.enabled = false;
                descarregada.enabled = false;
                return;
            }
            carregada.sprite = partesCarregadas[colunas];
            carregada.transform.localPosition = new Vector3(-pivoX / pixelsPorUnidade, 0f, 0f);
            descarregada.sprite = partesDescarregadas[colunas];
            descarregada.transform.localPosition = new Vector3((colunas - pivoX) / pixelsPorUnidade, 0f, 0f);
        }

        private Sprite Recortar(Texture2D textura, Rect area, int inicio, int colunasDoRecorte, Vector2 pivo)
        {
            var recorte = new Rect(area.x + inicio, area.y, colunasDoRecorte, area.height);
            return Sprite.Create(textura, recorte, pivo, pixelsPorUnidade, 0, SpriteMeshType.FullRect);
        }

        // As duas partes não se sobrepõem: dividem as colunas. Por isso a mesma ordem de desenho serve.
        private static SpriteRenderer CriarParte(SpriteRenderer desenho, string nome, Color cor)
        {
            var objeto = new GameObject(nome) { layer = desenho.gameObject.layer };
            objeto.transform.SetParent(desenho.transform, false);
            var parte = objeto.AddComponent<SpriteRenderer>();
            parte.sharedMaterial = desenho.sharedMaterial;
            parte.sortingLayerID = desenho.sortingLayerID;
            parte.sortingOrder = desenho.sortingOrder;
            parte.maskInteraction = desenho.maskInteraction;
            parte.color = cor;
            parte.enabled = false;
            return parte;
        }
    }
}
