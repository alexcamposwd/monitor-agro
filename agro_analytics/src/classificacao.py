"""
classificacao.py

Classificação simples das safras a partir dos indicadores agrícolas.

Este módulo não faz processamento de imagem.
Ele interpreta os indicadores gerados pelo Agro Analytics.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

import pandas as pd


def classificar_desempenho_safra(ndvi_medio: float, amplitude_ndvi: float) -> str:
    """
    Classifica o desempenho geral da safra de forma simples.
    """

    if ndvi_medio >= 0.50 and amplitude_ndvi <= 0.35:
        return "boa_estabilidade"

    if ndvi_medio >= 0.50 and amplitude_ndvi > 0.35:
        return "alto_vigor_variavel"

    if 0.30 <= ndvi_medio < 0.50:
        return "vigor_moderado"

    return "baixo_vigor"


def gerar_classificacao_safras(df_indicadores: pd.DataFrame) -> pd.DataFrame:
    """
    Gera classificação simples por safra.
    """

    if df_indicadores.empty:
        print("[AVISO] Nenhum indicador disponível para classificação.")
        return pd.DataFrame()

    df = df_indicadores.copy()

    df["classificacao_safra"] = df.apply(
        lambda linha: classificar_desempenho_safra(
            ndvi_medio=linha["ndvi_medio_safra"],
            amplitude_ndvi=linha["amplitude_ndvi"],
        ),
        axis=1,
    )

    return df


def executar_classificacao(dados: dict) -> dict:
    """
    Executa a classificação das safras.
    """

    print("\n=== CLASSIFICANDO SAFRAS ===\n")

    df_indicadores = dados["indicadores_agricolas"]

    df_classificacao = gerar_classificacao_safras(df_indicadores)

    if df_classificacao.empty:
        print("[AVISO] Nenhuma classificação foi gerada.")
    else:
        print("[OK] Classificação das safras gerada.")
        print(df_classificacao.to_string(index=False))

    dados["classificacao_safras"] = df_classificacao

    return dados