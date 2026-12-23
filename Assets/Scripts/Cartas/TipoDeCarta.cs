namespace DeepDiver.Cartas
{
    /// <summary>As seis cartas do mar do baú, na ordem dos ícones de Sprites/Telas/icones-das-cartas.png.</summary>
    public enum TipoDeCarta
    {
        CoracaoDeCoral,
        MareRapida,
        ConchaIma,
        BolhaEscudo,
        Guelras,
        OstraDaSorte
    }

    /// <summary>Uma carta oferecida no baú: o nível que o jogador tem dela (0 = não tem) e o que ela dá.</summary>
    public readonly struct CartaOferecida
    {
        public readonly TipoDeCarta Tipo;
        public readonly int NivelAtual;

        public CartaOferecida(TipoDeCarta tipo, int nivelAtual)
        {
            Tipo = tipo;
            NivelAtual = nivelAtual;
        }

        /// <summary>O nível que a carta passa a ter se for escolhida.</summary>
        public int NivelNovo => NivelAtual + 1;

        public override string ToString() => NivelAtual == 0 ? $"{Tipo} {NivelNovo}" : $"{Tipo} {NivelAtual}>{NivelNovo}";
    }
}
