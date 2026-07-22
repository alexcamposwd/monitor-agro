"""
anomalias.py

Identificação simples de anomalias temporais no Produto 2: Agro Analytics.

Este módulo procura variações bruscas no NDVI médio entre datas consecutivas.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

import pandas as pd


LIMIAR_VARIACAO_BRUSCA = 0.20


def preparar_dados_anomalias(df_estatisticas: pd.DataFrame) -> pd.DataFrame:
    """
    Prepara os dados para análise de anomalias.
    """

    if df_estatisticas.empty:
        return pd.DataFrame()

    df = df_estatisticas.copy()

    df["data"] = pd.to_datetime(df["data"])

    df = df.sort_values(
        by=["safra", "data"]
    ).reset_index(drop=True)

    df["ndvi_anterior"] = df.groupby("safra")["media"].shift(1)

    df["variacao_ndvi"] = df["media"] - df["ndvi_anterior"]

    return df


def classificar_anomalia(variacao: float) -> str:
    """
    Classifica a variação do NDVI.
    """

    if pd.isna(variacao):
        return "sem_comparacao"

    if variacao <= -LIMIAR_VARIACAO_BRUSCA:
        return "queda_brusca"

    if variacao >= LIMIAR_VARIACAO_BRUSCA:
        return "salto_brusco"

    return "normal"


def detectar_anomalias(df_estatisticas: pd.DataFrame) -> pd.DataFrame:
    """
    Detecta anomalias simples na série temporal.
    """

    df = preparar_dados_anomalias(df_estatisticas)

    if df.empty:
        print("[AVISO] Nenhuma estatística encontrada para detectar anomalias.")
        return pd.DataFrame()

    df["tipo_anomalia"] = df["variacao_ndvi"].apply(classificar_anomalia)

    df_anomalias = df[
        df["tipo_anomalia"].isin(["queda_brusca", "salto_brusco"])
    ].copy()

    colunas_saida = [
        "safra",
        "data",
        "media",
        "ndvi_anterior",
        "variacao_ndvi",
        "tipo_anomalia",
    ]

    return df_anomalias[colunas_saida]


def executar_anomalias(dados: dict) -> dict:
    """
    Executa a detecção de anomalias.
    """

    print("\n=== DETECTANDO ANOMALIAS TEMPORAIS ===\n")

    df_estatisticas = dados["estatisticas_indices"]

    df_anomalias = detectar_anomalias(df_estatisticas)

    if df_anomalias.empty:
        print("[OK] Nenhuma anomalia temporal relevante encontrada.")
    else:
        print(f"[AVISO] Anomalias encontradas: {len(df_anomalias)}")
        print(df_anomalias.to_string(index=False))

    dados["anomalias"] = df_anomalias

    return dados