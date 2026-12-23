namespace DeepDiver.Loja
{
    /// <summary>
    /// Itens com nível da loja. O nome de cada um faz parte da chave salva no aparelho: não mude, ou quem já comprou
    /// perde o nível. A ordem pode mudar. As armas não entram aqui: são linhas da ConfigLoja.
    /// </summary>
    public enum ItemDaLoja
    {
        Roupa,
        Respirador,
        Mascara,
        Lanterna,
        PesDePato,
    }
}
