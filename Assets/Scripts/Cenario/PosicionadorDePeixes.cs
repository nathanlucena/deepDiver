using System;
using System.Collections.Generic;
using DeepDiver.Jogador;
using DeepDiver.Peixes;
using UnityEngine;
using Random = UnityEngine.Random;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Cria os peixes da ConfigFase: alguns já na água no começo e os outros sem fim, um de cada vez, no
    /// ritmo da config. Bolhas avisam o lugar antes. Se ele deixar de ser seguro durante o aviso, sorteia
    /// outro e avisa de novo. Quantos derrotar em cada profundidade fica com o ProfundidadeDaPartida.
    /// Cada tipo pode ter um andar mínimo e um limite de vivos próprios, na linha dele da config.
    /// </summary>
    public class PosicionadorDePeixes : MonoBehaviour
    {
        // Espera até procurar de novo, quando nenhum lugar é seguro.
        private const float TempoEntreTentativas = 0.2f;

        // Cópia de trabalho de uma linha da config, com os andares que servem.
        private class Grupo
        {
            public Peixe tipo;
            public int peso;
            public int[] andares;
            public int andarMinimo;
            public int limiteDeVivos;
        }

        [SerializeField] private ConfigFase config;
        [SerializeField] private Fase fase;

        [Tooltip("Diz a profundidade atual, de que depende o máximo de peixes ao mesmo tempo.")]
        [SerializeField] private ProfundidadeDaPartida profundidade;

        [SerializeField] private Mergulhador mergulhador;
        [SerializeField] private LayerMask camadaParede;

        [Tooltip("Bolhas que aparecem onde o peixe vai nascer.")]
        [SerializeField] private AvisoDePeixe prefabDoAviso;

        private readonly List<Grupo> grupos = new List<Grupo>();
        private readonly List<Peixe> vivos = new List<Peixe>();

        // Linha da config de cada peixe criado aqui, para contar os vivos de cada tipo.
        private readonly Dictionary<Peixe, Grupo> grupoDoPeixe = new Dictionary<Peixe, Grupo>();

        // Andares do grupo que servem agora, pelo andar mínimo. O sorteio embaralha esta lista.
        private readonly List<int> andaresLiberados = new List<int>();
        private int[] andaresDaVez = Array.Empty<int>();
        private SorteioDeLugar sorteio;
        private AvisoDePeixe aviso;
        private LugarDeNascimento lugar;
        private Grupo grupoEmAviso;
        private Grupo grupoSorteado;
        private float fimDoAviso;
        private float proximoAviso;
        private int somaDosPesos;

        /// <summary>Dispara quando um peixe entra em aviso, nasce ou morre, com as contagens já certas.</summary>
        public event Action AoMudarContagem;

        /// <summary>Peixes na água agora.</summary>
        public int Vivos => vivos.Count;

        /// <summary>Peixes anunciados pelas bolhas que ainda não apareceram: 0 ou 1.</summary>
        public int EmAviso => grupoEmAviso != null ? 1 : 0;

        private int MaximoDeVivos => config.MaximoDeVivosNaProfundidade(profundidade.Profundidade);

        /// <summary>
        /// O andar mais fundo a que o mergulhador já chegou na partida: a posição na tela mais as descidas. O andar
        /// do topo no começo é o 1.
        /// </summary>
        public int AndarMaisFundo { get; private set; } = 1;

        /// <summary>
        /// Com verdadeiro, não nasce peixe novo e o aviso em andamento é cancelado. Os que estão na água seguem.
        /// </summary>
        public bool Suspenso { get; set; }

        private void OnEnable()
        {
            fase.AoPeixeNascer += ContarPeixe;
            fase.AoPeixeMorrer += DescontarPeixe;
            fase.AoPeixeSair += DescontarPeixe;
        }

        private void OnDisable()
        {
            fase.AoPeixeNascer -= ContarPeixe;
            fase.AoPeixeMorrer -= DescontarPeixe;
            fase.AoPeixeSair -= DescontarPeixe;
        }

        private void Start()
        {
            sorteio = new SorteioDeLugar(config, fase, mergulhador, camadaParede, vivos);
            aviso = Instantiate(prefabDoAviso, transform);
            MontarGrupos();
            int noInicio = Mathf.Min(config.PeixesNoInicio, MaximoDeVivos);
            for (int i = 0; i < noInicio && SortearPeixe(0f, false); i++)
            {
                Criar(grupoSorteado);
            }
            MarcarProximoAviso();
        }

        // Com o jogo pausado o FixedUpdate não roda: o aviso espera junto.
        private void FixedUpdate()
        {
            AndarMaisFundo = Mathf.Max(AndarMaisFundo, mergulhador.AndarAtual + fase.Descidas);
            if (mergulhador.Estado == EstadoMergulhador.Morto || Suspenso)
            {
                CancelarAviso();
                return;
            }
            if (grupoEmAviso != null)
            {
                SeguirAviso();
            }
            else if (somaDosPesos > 0 && Vivos < MaximoDeVivos && Time.time >= proximoAviso)
            {
                Avisar(false);
            }
        }

        private void MontarGrupos()
        {
            foreach (ConfigFase.GrupoDePeixes linha in config.Peixes)
            {
                int[] andares = Array.FindAll(linha.andares, sorteio.AndarServe);
                if (linha.tipo == null || andares.Length < linha.andares.Length || andares.Length == 0)
                {
                    Debug.LogWarning($"[Fase] Linha incompleta na {config.name}: falta o tipo de peixe, ou um " +
                                     "andar não existe ou não tem parede dos dois lados.", config);
                }
                if (linha.tipo == null || andares.Length == 0 || linha.peso <= 0)
                {
                    continue;
                }
                grupos.Add(new Grupo
                {
                    tipo = linha.tipo, peso = linha.peso, andares = andares, andarMinimo = linha.andarMinimo,
                    limiteDeVivos = linha.limiteDeVivos
                });
                somaDosPesos += linha.peso;
            }
        }

        private void Avisar(bool longe)
        {
            if (!SortearPeixe(config.TempoDeAviso, longe))
            {
                proximoAviso = Time.time + TempoEntreTentativas;
                return;
            }
            if (lugar.Tipo.VemDeFora)
            {
                // Quem entra pela borda tem o próprio aviso: nasce já, sem as bolhas.
                Criar(grupoSorteado);
                MarcarProximoAviso();
                return;
            }
            grupoEmAviso = grupoSorteado;
            fimDoAviso = Time.time + config.TempoDeAviso;
            aviso.Comecar(lugar.Posicao, fase.EspacoLivre(lugar.Andar) - lugar.Altura);
            AoMudarContagem?.Invoke();
        }

        private void SeguirAviso()
        {
            if (!sorteio.EhSeguro(lugar, 0f))
            {
                CancelarAviso();
                Avisar(true);
            }
            else if (Time.time >= fimDoAviso)
            {
                aviso.Parar();
                Grupo nascendo = grupoEmAviso;
                grupoEmAviso = null;
                Criar(nascendo).Surgir(config.TempoParaSurgir);
                MarcarProximoAviso();
            }
        }

        private void CancelarAviso()
        {
            if (grupoEmAviso == null)
            {
                return;
            }
            aviso.Parar();
            grupoEmAviso = null;
            AoMudarContagem?.Invoke();
        }

        private void MarcarProximoAviso()
        {
            proximoAviso = Time.time + config.IntervaloEntreNascimentos - config.TempoDeAviso;
        }

        // Quem tem mais peso tem mais chance, contando só os tipos que o andar já liberou: um tipo de andar mais
        // fundo não muda a chance dos outros antes de aparecer. Se o tipo sorteado não tem lugar, tenta os
        // outros. O tipo e o lugar achados ficam no grupoSorteado e no lugar.
        private bool SortearPeixe(float espera, bool longe)
        {
            int soma = 0;
            foreach (Grupo grupo in grupos)
            {
                soma += LiberadoPeloAndar(grupo) ? grupo.peso : 0;
            }
            if (soma == 0)
            {
                grupoSorteado = null;
                return false;
            }
            int primeiro = 0;
            int sorteado = Random.Range(0, soma);
            for (; primeiro < grupos.Count - 1; primeiro++)
            {
                int peso = LiberadoPeloAndar(grupos[primeiro]) ? grupos[primeiro].peso : 0;
                if (sorteado < peso)
                {
                    break;
                }
                sorteado -= peso;
            }
            for (int i = 0; i < grupos.Count; i++)
            {
                Grupo grupo = grupos[(primeiro + i) % grupos.Count];
                if (!PodeNascer(grupo))
                {
                    continue;
                }
                if (sorteio.Sortear(grupo.tipo, andaresDaVez, espera, longe, out lugar))
                {
                    grupoSorteado = grupo;
                    return true;
                }
            }
            grupoSorteado = null;
            return false;
        }

        // Liberado pelo andar mínimo e abaixo do limite do tipo. Deixa no andaresDaVez as posições que servem.
        private bool LiberadoPeloAndar(Grupo grupo) => AndarMaisFundo >= grupo.andarMinimo;

        private bool PodeNascer(Grupo grupo)
        {
            if (!LiberadoPeloAndar(grupo))
            {
                return false;
            }
            if (grupo.limiteDeVivos > 0 && ContarDoGrupo(grupo) >= grupo.limiteDeVivos)
            {
                return false;
            }
            andaresLiberados.Clear();
            foreach (int posicao in grupo.andares)
            {
                // A posição na tela vira o andar da partida somando as descidas.
                if (posicao + fase.Descidas >= grupo.andarMinimo)
                {
                    andaresLiberados.Add(posicao);
                }
            }
            if (andaresLiberados.Count == 0)
            {
                return false;
            }
            if (andaresDaVez.Length != andaresLiberados.Count)
            {
                andaresDaVez = new int[andaresLiberados.Count];
            }
            andaresLiberados.CopyTo(andaresDaVez);
            return true;
        }

        // Vivos do tipo, mais o que está em aviso.
        private int ContarDoGrupo(Grupo grupo)
        {
            int total = grupoEmAviso == grupo ? 1 : 0;
            foreach (Peixe peixe in vivos)
            {
                if (grupoDoPeixe.TryGetValue(peixe, out Grupo dele) && dele == grupo)
                {
                    total++;
                }
            }
            return total;
        }

        private Peixe Criar(Grupo grupo)
        {
            Peixe peixe = Instantiate(lugar.Tipo, transform);
            grupoDoPeixe[peixe] = grupo;
            peixe.Nascer(fase, mergulhador, lugar.Andar, lugar.Posicao.x, lugar.Altura, Random.value < 0.5f ? -1 : 1);
            return peixe;
        }

        /// <summary>
        /// O cenário subiu um andar: cancela o aviso, sobe o andar dos peixes e tira da contagem os do andar 1, que
        /// saem da tela. Os tirados vão para a lista, já retirados do jogo, para quem chamou apagar.
        /// </summary>
        public void SubirUmAndar(List<Peixe> retirados)
        {
            CancelarAviso();
            for (int i = vivos.Count - 1; i >= 0; i--)
            {
                Peixe peixe = vivos[i];
                if (peixe.Andar <= 1)
                {
                    vivos.RemoveAt(i);
                    grupoDoPeixe.Remove(peixe);
                    peixe.Retirar();
                    retirados.Add(peixe);
                }
                else
                {
                    peixe.SubirUmAndar();
                }
            }
            // O próximo nasce no ritmo normal, contado a partir da volta do jogo.
            MarcarProximoAviso();
            AoMudarContagem?.Invoke();
        }

        private void ContarPeixe(Peixe peixe)
        {
            vivos.Add(peixe);
            AoMudarContagem?.Invoke();
        }

        private void DescontarPeixe(Peixe peixe)
        {
            vivos.Remove(peixe);
            grupoDoPeixe.Remove(peixe);
            AoMudarContagem?.Invoke();
        }
    }
}
