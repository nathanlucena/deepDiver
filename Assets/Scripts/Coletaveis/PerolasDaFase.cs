using System;

namespace DeepDiver.Coletaveis
{
    /// <summary>
    /// Pérolas pegas nesta fase, separadas do total guardado. Elas só vão para o total no fim da fase, na
    /// vitória ou na derrota. Esta é a regra inteira: quem abandona a fase não passa pelo Guardar e perde
    /// as pérolas dela. Se abandonar também tiver de somar, basta quem sai chamar o Guardar.
    /// </summary>
    public class PerolasDaFase
    {
        private bool guardadas;

        /// <summary>Dispara a cada coleta, com a Quantidade já certa.</summary>
        public event Action AoColetar;

        public int Quantidade { get; private set; }

        /// <summary>Devolve falso se a fase já acabou: a pérola fica onde está.</summary>
        public bool Coletar(int valor)
        {
            if (guardadas)
            {
                return false;
            }
            Quantidade += valor;
            AoColetar?.Invoke();
            return true;
        }

        /// <summary>Põe as pérolas da fase no total guardado. Só a primeira chamada vale.</summary>
        public void Guardar()
        {
            if (guardadas)
            {
                return;
            }
            guardadas = true;
            CarteiraDePerolas.Somar(Quantidade);
        }
    }
}
