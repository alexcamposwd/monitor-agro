"""
estatisticas.py

Cálculos estatísticos do Produto 2: Agro Analytics.

Este módulo consolida as estatísticas geradas pelo Produto 1
em resumos por safra.
"""

import pandas as pd


def calcular_estatisticas_por_safra(df_estatisticas: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula estatísticas consolidadas por safra.
    """

    if df_estatisticas.empty:
        print("[AVISO] Nenhuma estatística encontrada para consolidar.")
        return pd.DataFrame()

    colunas_necessarias = ["safra", "media", "min", "max", "desvio", "pixels_validos"]

    for coluna in colunas_necessarias:
        if coluna not in df_estatisticas.columns:
            raise ValueError(f"Coluna obrigatória ausente: {coluna}")

    resumo = (
        df_estatisticas
        .groupby("safra")
        .agg(
            ndvi_medio=("media", "mean"),
            ndvi_minimo=("min", "min"),
            ndvi_maximo=("max", "max"),
            desvio_medio=("desvio", "mean"),
            total_pixels_validos=("pixels_validos", "sum"),
            total_observacoes=("media", "count"),
        )
        .reset_index()
    )

    resumo["ndvi_medio"] = resumo["ndvi_medio"].round(4)
    resumo["ndvi_minimo"] = resumo["ndvi_minimo"].round(4)
    resumo["ndvi_maximo"] = resumo["ndvi_maximo"].round(4)
    resumo["desvio_medio"] = resumo["desvio_medio"].round(4)

    return resumo


def identificar_melhor_safra(df_resumo_safras: pd.DataFrame) -> str:
    """
    Identifica a safra com maior NDVI médio.
    """

    if df_resumo_safras.empty:
        return ""

    linha = df_resumo_safras.sort_values(
        by="ndvi_medio",
        ascending=False
    ).iloc[0]

    return str(linha["safra"])


def executar_estatisticas(dados: dict) -> dict:
    """
    Executa a etapa de estatísticas do Agro Analytics.
    """

    print("\n=== CALCULANDO ESTATÍSTICAS ANALÍTICAS ===\n")

    df_estatisticas = dados["estatisticas_indices"]

    df_resumo_safras = calcular_estatisticas_por_safra(df_estatisticas)

    if not df_resumo_safras.empty:
        print("[OK] Estatísticas por safra calculadas.")
        print(df_resumo_safras.to_string(index=False))

        melhor_safra = identificar_melhor_safra(df_resumo_safras)
        print(f"\nMelhor safra por NDVI médio: {melhor_safra}")
    else:
        print("[AVISO] Nenhuma estatística por safra foi calculada.")

    dados["estatisticas_por_safra"] = df_resumo_safras

    return dados