using System;
using System.IO;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Lê o bloco "unity" do menu-s12.json (gravado pelo design/telas/menu_e_derrota.py): o menu com a loja, o painel
    /// de som e a derrota. Medidas em pixels da arte; os nomes dos campos são os do JSON.
    /// </summary>
    [Serializable]
    public class DadosDoMenuEDerrota
    {
        private const string Caminho = "design/telas/pecas/menu-s12/menu-s12.json";

        [Serializable]
        private class Arquivo
        {
            public DadosDoMenuEDerrota unity;
        }

        // Do canto de cima à esquerda do bloco do menu.
        public int menu_largura;
        public int menu_altura;
        public int menu_base_abaixo_do_centro;
        public int[] menu_logo_xywh;
        public int[] menu_jogar_xywh;
        public int[] menu_jogar_toque;
        public int[] menu_jogar_texto_xy;
        public int[] menu_loja_xywh;
        public int[] menu_loja_toque;
        public int[] menu_loja_texto_xy;
        public int[] menu_som_xywh;
        public int[] menu_som_toque;
        public int[] menu_som_icone_xy;
        public int menu_pressionado_desce;

        // Do canto do painel; de audio_icone_xy a audio_volume_toque, do canto da linha.
        public int audio_largura;
        public int audio_altura;
        public int[] audio_voltar_xywh;
        public int[] audio_voltar_toque;
        public int[] audio_titulo_xy;
        public int[] audio_linha_xywh;
        public int audio_entre;
        public int[] audio_divisa_xywh;
        public int[] audio_icone_xy;
        public int[] audio_rotulo_xy;
        public int audio_numero_direita;
        public int audio_numero_y;
        public int[] audio_trilho_xywh;
        public int[] audio_volume_toque;

        // Do canto do painel. O selo passa da borda de cima.
        public int derrota_altura;
        public int[] derrota_selo_xywh;
        public int[] derrota_selo_texto_xy;
        public int[] derrota_frase_xy;
        public int derrota_andar_y;
        public int derrota_andar_numero_y;
        public int derrota_andar_entre;
        public int derrota_recorde_y;
        public int derrota_recorde_numero_y;
        public int derrota_recorde_entre;
        public int[] derrota_guardadas_xy;
        public int derrota_guardadas_perola_y;
        public int derrota_guardadas_numero_y;
        public int[] derrota_divisa_xywh;
        public int[] derrota_perdidas_xy;
        public int derrota_perdidas_perola_y;
        public int derrota_perdidas_numero_y;
        public int derrota_numero_direita;
        public int derrota_perola_ate_o_numero;
        public int[] derrota_recomecar_xywh;
        public int[] derrota_recomecar_toque;
        public int[] derrota_recomecar_texto_xy;
        public int[] derrota_loja_xywh;
        public int[] derrota_loja_toque;
        public int[] derrota_loja_texto_xy;
        public int[] derrota_menu_xywh;
        public int[] derrota_menu_toque;
        public int[] derrota_menu_texto_xy;
        public int derrota_limite_andar;
        public int derrota_limite_perolas;
        public int entre_algarismos_20;
        public int entre_algarismos_10;

        public static DadosDoMenuEDerrota Ler() => JsonUtility.FromJson<Arquivo>(File.ReadAllText(Caminho)).unity;
    }
}
