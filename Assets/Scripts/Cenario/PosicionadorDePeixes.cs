using System;
using System.Collections.Generic;
using DeepDiver.Jogador;
using DeepDiver.Peixes;
using UnityEngine;
using Random = UnityEngine.Random;

namespace DeepDiver.Cenario
{
    /// <summary>
    /// Cria os peixes da ConfigFase: alguns já na água no começo e os outros ao longo da fase, um de
    /// cada vez. Bolhas avisam o lugar antes. Se ele deixar de ser seguro durante o aviso, sorteia
    /// outro e avisa de novo. Também conta quantos peixes ainda faltam.
    /// </summary>
    public class PosicionadorDePeixes : MonoBehaviour
    {
        // Espera até procurar de novo, quando nenhum lugar é seguro.
        private const float TempoEntreTentativas = 0.2f;

        // Cópia de trabalho de uma linha da config: a quantidade vai diminuindo.
        private class Grupo
        {
            public Peixe tipo;
            public int porNascer;
            public int[] andares;
        }

        [SerializeField] private ConfigFase config;
        [SerializeField] private Fase fase;
        [SerializeField] private Mergulhador mergulhador;
        [SerializeField] private LayerMask camadaParede;

        [Tooltip("Bolhas que aparecem onde o peixe vai nascer.")]
        [SerializeField] private AvisoDePeixe prefabDoAviso;

        private readonly List<Grupo> grupos = new List<Grupo>();
        private readonly List<Peixe> vivos = new List<Peixe>();
        private SorteioDeLugar sorteio;
        private AvisoDePeixe aviso;
        private LugarDeNascimento lugar;
        private Grupo grupoEmAviso;
        private float fimDoAviso;
        private float proximoAviso;

        /// <summary>Dispara quando um peixe entra em aviso, nasce ou morre, com as contagens já certas.</summary>
        public event Action AoMudarContagem;

        /// <summary>Peixes na água agora.</summary>
        public int Vivos => vivos.Count;

        /// <summary>Peixes anunciados pelas bolhas que ainda não apareceram: 0 ou 1.</summary>
        public int EmAviso => grupoEmAviso != null ? 1 : 0;

        /// <summary>Peixes da fase que ainda não nasceram nem estão em aviso.</summary>
        public int PorNascer { get; private set; }

        /// <summary>Quantos faltam derrotar. Zero é vitória.</summary>
        public int Restantes => Vivos + EmAviso + PorNascer;

        private void OnEnable()
        {
            fase.AoPeixeNascer += ContarPeixe;
            fase.AoPeixeMorrer += DescontarPeixe;
        }

        private void OnDisable()
        {
            fase.AoPeixeNascer -= ContarPeixe;
            fase.AoPeixeMorrer -= DescontarPeixe;
        }

        private void Start()
        {
            sorteio = new SorteioDeLugar(config, fase, mergulhador, camadaParede, vivos);
            aviso = Instantiate(prefabDoAviso, transform);
            MontarGrupos();
            int noInicio = Mathf.Min(config.PeixesNoInicio, config.MaximoDeVivos);
            for (int i = 0; i < noInicio && SortearPeixe(0f, false, out Grupo grupo); i++)
            {
                TirarDosQueFaltam(grupo);
                Criar();
            }
            MarcarProximoAviso();
        }

        // Com o jogo pausado o FixedUpdate não roda: o aviso espera junto.
        private void FixedUpdate()
        {
            if (mergulhador.Estado == EstadoMergulhador.Morto)
            {
                CancelarAviso();
                return;
            }
            if (grupoEmAviso != null)
            {
                SeguirAviso();
            }
            else if (PorNascer > 0 && Vivos < config.MaximoDeVivos && Time.time >= proximoAviso)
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
                if (linha.tipo == null || andares.Length == 0)
                {
                    continue;
                }
                grupos.Add(new Grupo { tipo = linha.tipo, porNascer = linha.quantidade, andares = andares });
                PorNascer += linha.quantidade;
            }
        }

        private void Avisar(bool longe)
        {
            if (!SortearPeixe(config.TempoDeAviso, longe, out Grupo grupo))
            {
                proximoAviso = Time.time + TempoEntreTentativas;
                return;
            }
            TirarDosQueFaltam(grupo);
            grupoEmAviso = grupo;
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
                grupoEmAviso = null;
                Criar().Surgir(config.TempoParaSurgir);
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
            grupoEmAviso.porNascer++;
            PorNascer++;
            grupoEmAviso = null;
            AoMudarContagem?.Invoke();
        }

        private void MarcarProximoAviso()
        {
            proximoAviso = Time.time + config.IntervaloEntreNascimentos - config.TempoDeAviso;
        }

        // Quem tem mais peixes por nascer tem mais chance. Se o tipo sorteado não tem lugar, tenta os outros.
        private bool SortearPeixe(float espera, bool longe, out Grupo grupo)
        {
            int primeiro = 0;
            int sorteado = Random.Range(0, PorNascer);
            while (primeiro < grupos.Count - 1 && sorteado >= grupos[primeiro].porNascer)
            {
                sorteado -= grupos[primeiro].porNascer;
                primeiro++;
            }
            for (int i = 0; i < grupos.Count; i++)
            {
                grupo = grupos[(primeiro + i) % grupos.Count];
                if (grupo.porNascer > 0 && sorteio.Sortear(grupo.tipo, grupo.andares, espera, longe, out lugar))
                {
                    return true;
                }
            }
            grupo = null;
            return false;
        }

        private void TirarDosQueFaltam(Grupo grupo)
        {
            grupo.porNascer--;
            PorNascer--;
        }

        private Peixe Criar()
        {
            Peixe peixe = Instantiate(lugar.Tipo, transform);
            peixe.Nascer(fase, mergulhador, lugar.Andar, lugar.Posicao.x, lugar.Altura, Random.value < 0.5f ? -1 : 1);
            return peixe;
        }

        private void ContarPeixe(Peixe peixe)
        {
            vivos.Add(peixe);
            AoMudarContagem?.Invoke();
        }

        private void DescontarPeixe(Peixe peixe)
        {
            vivos.Remove(peixe);
            AoMudarContagem?.Invoke();
        }
    }
}
