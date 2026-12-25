using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text.RegularExpressions;
using DeepDiver.Jogador;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace DeepDiver.EditorTools
{
    /// <summary>
    /// Cria os clips e os Animator Controllers a partir do pixel-art/animacoes.json, gerado junto com
    /// os quadros. Rodar de novo atualiza os clips no lugar. Um Controller que já existe não muda:
    /// depois de criado, ele é editado na janela Animator. A exceção é o estado Perseguindo, que entra se faltar.
    /// Rodar pelo menu ou em batchmode:
    /// -executeMethod DeepDiver.EditorTools.MontarAnimacoes.Montar
    /// </summary>
    public static class MontarAnimacoes
    {
        public const string Pasta = "Assets/Animacoes";
        // O desenho da arma na mão guardou o nome de quando só havia a faca: os clips acham o objeto por ele.
        public const string NomeDaFaca = "DesenhoDaFaca";
        private const string CaminhoDados = "pixel-art/animacoes.json";
        private const float PixelsPorUnidade = 16f;

        private class Animacao
        {
            public string Nome;
            public float QuadrosPorSegundo;
            public bool Repete;
            public int[] Quadros;

            /// <summary>Centro da faca em cada quadro, em pixels do jogo (16 por unidade), com decimais quando o desenho é mais fino. Vazio para quem não tem faca, e nulo no quadro sem ela.</summary>
            public Vector2?[] Faca;
        }

        [MenuItem("DeepDiver/Arte/Montar animações")]
        public static void Montar()
        {
            MontarMergulhador(CriarClips("mergulhador", "Mergulhador"));
            MontarPeixe("PeixePassivo", CriarClips("peixe-passivo", "PeixePassivo"));
            MontarPeixe("PeixeAgressivo", CriarClips("peixe-agressivo", "PeixeAgressivo"));
            MontarPeixe("PeixeEspada", CriarClips("peixe-espada", "PeixeEspada"));
            MontarAlga(CriarClips("alga-que-puxa", "AlgaQuePuxa"));
            MontarBaiacu(CriarClips("baiacu", "Baiacu"));
            MontarEnguia(CriarClips("enguia", "Enguia"));
            MontarLaco("ChoqueDaEnguia", CriarClips("choque-da-enguia", "ChoqueDaEnguia")["choque"]);
            MontarLaco("Tubarao", CriarClips("tubarao", "Tubarao")["nadando"]);
            MontarLaco("RostoDoTubarao", CriarClips("rosto-do-tubarao", "RostoDoTubarao")["aviso"]);
            AssetDatabase.SaveAssets();
            Debug.Log("[DeepDiver] Animações montadas.");
        }

        private static void MontarMergulhador(Dictionary<string, AnimationClip> clips)
        {
            string caminho = $"{Pasta}/Mergulhador/Mergulhador.controller";
            if (AssetDatabase.LoadAssetAtPath<AnimatorController>(caminho) != null)
            {
                return;
            }
            AnimatorController controller = AnimatorController.CreateAnimatorControllerAtPath(caminho);
            controller.AddParameter("Movimento", AnimatorControllerParameterType.Int);
            controller.AddParameter("Ataque", AnimatorControllerParameterType.Trigger);
            controller.AddParameter("Dano", AnimatorControllerParameterType.Trigger);

            AnimatorStateMachine maquina = controller.layers[0].stateMachine;
            AnimatorState Estado(string nome, string clip)
            {
                AnimatorState estado = maquina.AddState(nome);
                estado.motion = clips[clip];
                return estado;
            }

            var movimentos = new Dictionary<MovimentoAnimado, AnimatorState>
            {
                { MovimentoAnimado.Parado, Estado("Parado", "parado") },
                { MovimentoAnimado.Nadando, Estado("Nadando", "nadando") },
                { MovimentoAnimado.Bracada, Estado("Bracada", "bracada") },
                { MovimentoAnimado.Mergulho, Estado("Mergulho", "mergulho") },
            };
            AnimatorState ataque = Estado("Ataque", "ataque");
            AnimatorState dano = Estado("Dano", "dano");
            AnimatorState morto = Estado("Morto", "morto");
            maquina.defaultState = movimentos[MovimentoAnimado.Nadando];

            // De qualquer estado, nesta ordem: morto vence dano, e dano vence o resto.
            AnimatorStateTransition morrer = Configurar(maquina.AddAnyStateTransition(morto), false);
            morrer.AddCondition(AnimatorConditionMode.Equals, (int)MovimentoAnimado.Morto, "Movimento");
            AnimatorStateTransition levarDano = Configurar(maquina.AddAnyStateTransition(dano), false);
            levarDano.AddCondition(AnimatorConditionMode.If, 0f, "Dano");

            foreach ((MovimentoAnimado destino, AnimatorState estado) in movimentos)
            {
                Configurar(estado.AddTransition(ataque), false).AddCondition(AnimatorConditionMode.If, 0f, "Ataque");
                foreach ((MovimentoAnimado origem, AnimatorState anterior) in movimentos)
                {
                    if (origem != destino)
                    {
                        Configurar(anterior.AddTransition(estado), false)
                            .AddCondition(AnimatorConditionMode.Equals, (int)destino, "Movimento");
                    }
                }
                // O ataque e o dano tocam inteiros e voltam para o movimento da hora.
                Configurar(ataque.AddTransition(estado), true)
                    .AddCondition(AnimatorConditionMode.Equals, (int)destino, "Movimento");
                Configurar(dano.AddTransition(estado), true)
                    .AddCondition(AnimatorConditionMode.Equals, (int)destino, "Movimento");
            }
        }

        // Sem transições: o EfeitoDeDerrota começa direto no Dano, e o PeixeAgressivo troca entre Nadando e
        // Perseguindo pelo código, para a cauda continuar de onde estava.
        private static void MontarPeixe(string nome, Dictionary<string, AnimationClip> clips)
        {
            string caminho = $"{Pasta}/{nome}/{nome}.controller";
            var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>(caminho);
            if (controller == null)
            {
                controller = AnimatorController.CreateAnimatorControllerAtPath(caminho);
                AnimatorStateMachine maquina = controller.layers[0].stateMachine;
                AnimatorState nadando = maquina.AddState("Nadando");
                nadando.motion = clips["nadando"];
                maquina.AddState("Dano").motion = clips["dano"];
                maquina.defaultState = nadando;
            }
            if (clips.TryGetValue("perseguindo", out AnimationClip perseguindo))
            {
                AcrescentarEstado(controller, "Perseguindo", perseguindo);
            }
        }

        // Também num Controller que já existe. Com o estado lá, não muda nada.
        private static void AcrescentarEstado(AnimatorController controller, string nome, AnimationClip clip)
        {
            AnimatorStateMachine maquina = controller.layers[0].stateMachine;
            if (Array.Exists(maquina.states, filho => filho.state.name == nome))
            {
                return;
            }
            maquina.AddState(nome).motion = clip;
            EditorUtility.SetDirty(controller);
        }

        // Repouso até o Puxando ligar: o bote toca uma vez e fica segurando até ele desligar. O EfeitoDeDerrota
        // começa direto no Dano.
        private static void MontarAlga(Dictionary<string, AnimationClip> clips)
        {
            const string nome = "AlgaQuePuxa";
            string caminho = $"{Pasta}/{nome}/{nome}.controller";
            if (AssetDatabase.LoadAssetAtPath<AnimatorController>(caminho) != null)
            {
                return;
            }
            AnimatorController controller = AnimatorController.CreateAnimatorControllerAtPath(caminho);
            controller.AddParameter("Puxando", AnimatorControllerParameterType.Bool);
            AnimatorStateMachine maquina = controller.layers[0].stateMachine;
            AnimatorState Estado(string estado, string clip)
            {
                AnimatorState novo = maquina.AddState(estado);
                novo.motion = clips[clip];
                return novo;
            }
            AnimatorState repouso = Estado("Repouso", "repouso");
            AnimatorState bote = Estado("Bote", "bote");
            AnimatorState segurando = Estado("Segurando", "segurando");
            Estado("Dano", "dano");
            maquina.defaultState = repouso;
            Configurar(repouso.AddTransition(bote), false).AddCondition(AnimatorConditionMode.If, 0f, "Puxando");
            Configurar(bote.AddTransition(segurando), true).AddCondition(AnimatorConditionMode.If, 0f, "Puxando");
            Configurar(bote.AddTransition(repouso), false).AddCondition(AnimatorConditionMode.IfNot, 0f, "Puxando");
            Configurar(segurando.AddTransition(repouso), false).AddCondition(AnimatorConditionMode.IfNot, 0f, "Puxando");
        }

        // O Estado vem do Baiacu: 0 pequeno, 1 aviso, 2 grande. O inflar e o murchar tocam uma vez entre eles. O
        // EfeitoDeDerrota começa direto no Dano.
        private static void MontarBaiacu(Dictionary<string, AnimationClip> clips)
        {
            const string nome = "Baiacu";
            string caminho = $"{Pasta}/{nome}/{nome}.controller";
            if (AssetDatabase.LoadAssetAtPath<AnimatorController>(caminho) != null)
            {
                return;
            }
            AnimatorController controller = AnimatorController.CreateAnimatorControllerAtPath(caminho);
            controller.AddParameter("Estado", AnimatorControllerParameterType.Int);
            AnimatorStateMachine maquina = controller.layers[0].stateMachine;
            AnimatorState Estado(string estado, string clip)
            {
                AnimatorState novo = maquina.AddState(estado);
                novo.motion = clips[clip];
                return novo;
            }
            AnimatorState pequeno = Estado("Pequeno", "pequeno");
            AnimatorState aviso = Estado("Aviso", "aviso");
            AnimatorState inflar = Estado("Inflar", "inflar");
            AnimatorState grande = Estado("Grande", "grande");
            AnimatorState murchar = Estado("Murchar", "murchar");
            Estado("Dano", "dano");
            maquina.defaultState = pequeno;
            void Quando(AnimatorState de, AnimatorState para, int estado) =>
                Configurar(de.AddTransition(para), false).AddCondition(AnimatorConditionMode.Equals, estado, "Estado");
            Quando(pequeno, aviso, 1);
            Quando(aviso, inflar, 2);
            Quando(aviso, pequeno, 0);
            Configurar(inflar.AddTransition(grande), true);
            Quando(inflar, murchar, 0);
            Quando(grande, murchar, 0);
            Configurar(murchar.AddTransition(pequeno), true);
        }

        // O Estado vem da Enguia: 0 nadando, 1 aviso, 2 choque. O EfeitoDeDerrota começa direto no Dano.
        private static void MontarEnguia(Dictionary<string, AnimationClip> clips)
        {
            const string nome = "Enguia";
            string caminho = $"{Pasta}/{nome}/{nome}.controller";
            if (AssetDatabase.LoadAssetAtPath<AnimatorController>(caminho) != null)
            {
                return;
            }
            AnimatorController controller = AnimatorController.CreateAnimatorControllerAtPath(caminho);
            controller.AddParameter("Estado", AnimatorControllerParameterType.Int);
            AnimatorStateMachine maquina = controller.layers[0].stateMachine;
            var estados = new[] { "Nadando", "Aviso", "Choque" };
            var clipes = new[] { "nadando", "aviso", "choque" };
            var lista = new AnimatorState[estados.Length];
            for (int i = 0; i < estados.Length; i++)
            {
                lista[i] = maquina.AddState(estados[i]);
                lista[i].motion = clips[clipes[i]];
            }
            maquina.AddState("Dano").motion = clips["dano"];
            maquina.defaultState = lista[0];
            for (int de = 0; de < lista.Length; de++)
            {
                for (int para = 0; para < lista.Length; para++)
                {
                    if (de != para)
                    {
                        Configurar(lista[de].AddTransition(lista[para]), false)
                            .AddCondition(AnimatorConditionMode.Equals, para, "Estado");
                    }
                }
            }
        }

        // Um estado só, que repete: um efeito ligado e desligado por quem o usa.
        private static void MontarLaco(string nome, AnimationClip clip)
        {
            string caminho = $"{Pasta}/{nome}/{nome}.controller";
            if (AssetDatabase.LoadAssetAtPath<AnimatorController>(caminho) != null)
            {
                return;
            }
            AnimatorController controller = AnimatorController.CreateAnimatorControllerAtPath(caminho);
            AnimatorStateMachine maquina = controller.layers[0].stateMachine;
            AnimatorState estado = maquina.AddState("Laco");
            estado.motion = clip;
            maquina.defaultState = estado;
        }

        // Pixel art troca de quadro na hora, sem misturar duas animações.
        private static AnimatorStateTransition Configurar(AnimatorStateTransition transicao, bool esperaAcabar)
        {
            transicao.hasExitTime = esperaAcabar;
            transicao.exitTime = 1f;
            transicao.duration = 0f;
            transicao.hasFixedDuration = true;
            transicao.canTransitionToSelf = false;
            return transicao;
        }

        private static Dictionary<string, AnimationClip> CriarClips(string personagem, string pasta)
        {
            Directory.CreateDirectory($"{Pasta}/{pasta}");
            AssetDatabase.Refresh();
            var clips = new Dictionary<string, AnimationClip>();
            foreach (Animacao animacao in Ler(personagem))
            {
                string caminho = $"{Pasta}/{pasta}/{pasta}_{animacao.Nome}.anim";
                var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(caminho);
                if (clip == null)
                {
                    clip = new AnimationClip();
                    AssetDatabase.CreateAsset(clip, caminho);
                }
                Preencher(clip, animacao, $"Personagens/{personagem}");
                clips.Add(animacao.Nome, clip);
            }
            return clips;
        }

        private static void Preencher(AnimationClip clip, Animacao animacao, string folha)
        {
            clip.ClearCurves();
            clip.frameRate = animacao.QuadrosPorSegundo;
            var quadros = new ObjectReferenceKeyframe[animacao.Quadros.Length];
            for (int i = 0; i < quadros.Length; i++)
            {
                quadros[i] = new ObjectReferenceKeyframe
                {
                    time = i / animacao.QuadrosPorSegundo,
                    value = ImportarArte.Quadro(folha, animacao.Quadros[i])
                };
            }
            AnimationUtility.SetObjectReferenceCurve(clip,
                EditorCurveBinding.PPtrCurve("", typeof(SpriteRenderer), "m_Sprite"), quadros);

            if (animacao.Faca.Length > 0)
            {
                // Sem a faca no quadro, a posição não importa: o objeto fica desligado. Desliga o
                // objeto, e não o sprite, porque quem liga e desliga o sprite é a Vida, ao piscar.
                PorCurva(clip, animacao, typeof(Transform), "m_LocalPosition.x", faca => (faca ?? Vector2.zero).x / PixelsPorUnidade);
                PorCurva(clip, animacao, typeof(Transform), "m_LocalPosition.y", faca => (faca ?? Vector2.zero).y / PixelsPorUnidade);
                PorCurva(clip, animacao, typeof(Transform), "m_LocalPosition.z", _ => 0f);
                PorCurva(clip, animacao, typeof(GameObject), "m_IsActive", faca => faca.HasValue ? 1f : 0f);
            }

            AnimationClipSettings ajustes = AnimationUtility.GetAnimationClipSettings(clip);
            ajustes.loopTime = animacao.Repete;
            AnimationUtility.SetAnimationClipSettings(clip, ajustes);
            EditorUtility.SetDirty(clip);
        }

        private static void PorCurva(AnimationClip clip, Animacao animacao, Type tipo, string propriedade, Func<Vector2?, float> valor)
        {
            var curva = new AnimationCurve();
            // A chave a mais, no fim, faz o último quadro durar tanto quanto os outros.
            for (int i = 0; i <= animacao.Faca.Length; i++)
            {
                Vector2? faca = animacao.Faca[Mathf.Min(i, animacao.Faca.Length - 1)];
                curva.AddKey(new Keyframe(i / animacao.QuadrosPorSegundo, valor(faca)));
            }
            for (int i = 0; i < curva.length; i++)
            {
                AnimationUtility.SetKeyLeftTangentMode(curva, i, AnimationUtility.TangentMode.Constant);
                AnimationUtility.SetKeyRightTangentMode(curva, i, AnimationUtility.TangentMode.Constant);
            }
            AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(NomeDaFaca, tipo, propriedade), curva);
        }

        // O JsonUtility não lê um objeto com nomes livres como chave. O arquivo é gerado sempre com
        // os campos nesta ordem, então duas expressões bastam.
        private static List<Animacao> Ler(string personagem)
        {
            string json = Regex.Replace(File.ReadAllText(CaminhoDados), @"\s", "");
            string trecho = Regex.Match(json, $"\"{personagem}\":{{\"quadro\".*?}}}}}}").Value;
            var animacoes = new List<Animacao>();
            foreach (Match item in Regex.Matches(trecho,
                         "\"(\\w+)\":{\"fps\":(\\d+),\"repete\":(true|false),\"quadros\":\\[([\\d,]+)\\](?:,\"faca_px\":\\[(.*?)\\])?}"))
            {
                animacoes.Add(new Animacao
                {
                    Nome = item.Groups[1].Value,
                    QuadrosPorSegundo = int.Parse(item.Groups[2].Value),
                    Repete = item.Groups[3].Value == "true",
                    Quadros = Array.ConvertAll(item.Groups[4].Value.Split(','), int.Parse),
                    Faca = LerFaca(item.Groups[5].Value),
                });
            }
            if (animacoes.Count == 0)
            {
                Debug.LogError($"[DeepDiver] Nenhuma animação de {personagem} em {CaminhoDados}.");
            }
            return animacoes;
        }

        private static Vector2?[] LerFaca(string lista)
        {
            var posicoes = new List<Vector2?>();
            foreach (Match item in Regex.Matches(lista, @"null|\[(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\]"))
            {
                posicoes.Add(item.Value == "null"
                    ? null
                    : new Vector2(Numero(item.Groups[1].Value), Numero(item.Groups[2].Value)));
            }
            return posicoes.ToArray();
        }

        // Com ponto decimal, seja qual for o idioma do Windows.
        private static float Numero(string texto)
        {
            return float.Parse(texto, NumberStyles.Float, CultureInfo.InvariantCulture);
        }
    }
}
