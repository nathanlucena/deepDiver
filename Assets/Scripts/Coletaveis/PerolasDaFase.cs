using System;

namespace DeepDiver.Coletaveis
{
    /// <summary>
    /// Pérolas pegas na partida, em duas partes: as guardadas, que já foram para o total salvo num baú, e as em
    /// risco, pegas desde o último baú. Cada baú aberto guarda as em risco (Guardar), várias vezes por partida.
    /// Na morte ou na saída pela pausa, as em risco se perdem: quem sai não passa pelo Guardar. Depois do fim
    /// (Encerrar), nenhuma pérola é pega.
    /// </summary>
    public class PerolasDaFase
    {
        private bool encerrada;

        /// <summary>Dispara a cada coleta, com os números já certos.</summary>
        public event Action AoColetar;

        /// <summary>Pegas desde o último baú. Elas se perdem se a partida acabar antes do próximo.</summary>
        public int EmRisco { get; private set; }

        /// <summary>Pegas na partida que já foram para o total salvo.</summary>
        public int GuardadasNaPartida { get; private set; }

        /// <summary>Todas as pegas na partida, guardadas ou não.</summary>
        public int Quantidade => GuardadasNaPartida + EmRisco;

        /// <summary>Devolve falso se a partida já acabou: a pérola fica onde está.</summary>
        public bool Coletar(int valor)
        {
            if (encerrada)
            {
                return false;
            }
            EmRisco += valor;
            AoColetar?.Invoke();
            return true;
        }

        /// <summary>Põe as pérolas em risco no total salvo. Pode ser chamado a cada baú.</summary>
        public void Guardar()
        {
            if (encerrada || EmRisco == 0)
            {
                return;
            }
            CarteiraDePerolas.Somar(EmRisco);
            GuardadasNaPartida += EmRisco;
            EmRisco = 0;
        }

        /// <summary>Fim da partida: as em risco ficam de fora do total, e mais nenhuma é pega.</summary>
        public void Encerrar() => encerrada = true;
    }
}
