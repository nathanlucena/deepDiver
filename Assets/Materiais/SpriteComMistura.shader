// O Sprite-Lit-Default da URP 2D com uma mistura de cor por cima da textura. A cor do SpriteRenderer continua
// multiplicando, como no original: tinta e transparência funcionam junto. Com a força em zero, o desenho é
// igual ao do original. A conta é em cor linear, a do projeto.
// Fica de fora o passe de normais: nenhuma luz da fase usa mapa de normais.
Shader "DeepDiver/Sprite com mistura"
{
    Properties
    {
        _MainTex("Diffuse", 2D) = "white" {}
        _MaskTex("Mask", 2D) = "white" {}
        _NormalMap("Normal Map", 2D) = "bump" {}
        _CorDaMistura("Cor da mistura", Color) = (0.184, 0.627, 1, 1)
        _ForcaDaMistura("Força da mistura", Range(0, 1)) = 0
        _LimiteDoContorno("Luminância do contorno, que não muda", Range(0, 1)) = 0.04

        [HideInInspector] _Color("Tint", Color) = (1,1,1,1)
        [HideInInspector] _RendererColor("RendererColor", Color) = (1,1,1,1)
        [HideInInspector] _AlphaTex("External Alpha", 2D) = "white" {}
        [HideInInspector] _EnableExternalAlpha("Enable External Alpha", Float) = 0
    }

    HLSLINCLUDE
    #include "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/Core2D.hlsl"

    // Igual em todos os passes, ou o SRP Batcher não aceita o shader.
    CBUFFER_START(UnityPerMaterial)
        half4 _Color;
        half4 _CorDaMistura;
        half _ForcaDaMistura;
        half _LimiteDoContorno;
    CBUFFER_END

    half3 Misturar(half3 cor)
    {
        half luminancia = dot(cor, half3(0.2126, 0.7152, 0.0722));
        return lerp(cor, _CorDaMistura.rgb, _ForcaDaMistura * step(_LimiteDoContorno, luminancia));
    }
    ENDHLSL

    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "RenderPipeline" = "UniversalPipeline" }

        Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
        Cull Off
        ZWrite Off

        Pass
        {
            Tags { "LightMode" = "Universal2D" }

            HLSLPROGRAM
            #pragma vertex Vertice
            #pragma fragment Fragmento
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/ShapeLightShared.hlsl"
            #pragma multi_compile_instancing

            struct Attributes
            {
                COMMON_2D_INPUTS
                half4 color : COLOR;
            };

            struct Varyings
            {
                COMMON_2D_LIT_OUTPUTS
                half4 color : COLOR;
            };

            #include "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/Lit2DCommon.hlsl"

            Varyings Vertice(Attributes input)
            {
                UNITY_SETUP_INSTANCE_ID(input);
                input.positionOS = UnityFlipSprite(input.positionOS, unity_SpriteProps.xy);
                Varyings o = CommonLitVertex(input);
                o.color = input.color * _Color * unity_SpriteColor;
                return o;
            }

            half4 Fragmento(Varyings input) : SV_Target
            {
                half4 desenho = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, input.uv);
                desenho.rgb = Misturar(desenho.rgb);
                desenho *= input.color;
                half4 mascara = SAMPLE_TEXTURE2D(_MaskTex, sampler_MaskTex, input.uv);

                SurfaceData2D superficie;
                InputData2D entrada;
                InitializeSurfaceData(desenho.rgb, desenho.a, mascara, superficie);
                InitializeInputData(input.uv, input.lightingUV, entrada);
                return CombinedShapeLightShared(superficie, entrada);
            }
            ENDHLSL
        }

        // Sem a luz 2D, como na prévia do material.
        Pass
        {
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma vertex Vertice
            #pragma fragment Fragmento
            #pragma multi_compile_instancing

            struct Attributes
            {
                COMMON_2D_INPUTS
                half4 color : COLOR;
            };

            struct Varyings
            {
                COMMON_2D_OUTPUTS
                half4 color : COLOR;
            };

            #include "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/2DCommon.hlsl"

            Varyings Vertice(Attributes input)
            {
                UNITY_SETUP_INSTANCE_ID(input);
                input.positionOS = UnityFlipSprite(input.positionOS, unity_SpriteProps.xy);
                Varyings o = CommonUnlitVertex(input);
                o.color = input.color * _Color * unity_SpriteColor;
                return o;
            }

            half4 Fragmento(Varyings input) : SV_Target
            {
                half4 desenho = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, input.uv);
                desenho.rgb = Misturar(desenho.rgb);
                return desenho * input.color;
            }
            ENDHLSL
        }
    }
}
