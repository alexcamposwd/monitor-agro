"""
series_temporais.py

Organização temporal dos dados do Produto 2: Agro Analytics.

Este módulo transforma o inventário em uma base temporal organizada,
preparada para as próximas etapas de estatísticas e indicadores.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

import pandas as pd


def preparar_serie_temporal(df_inventario: pd.DataFrame) -> pd.DataFrame:
    """
    Prepara a série temporal a partir do inventário.

    A saída terá uma linha por imagem/data.
    """

    df = df_inventario.copy()

    df["data"] = pd.to_datetime(df["data"])

    df = df.sort_values(
        by=["safra", "data"]
    ).reset_index(drop=True)

    df["ano"] = df["data"].dt.year
    df["mes"] = df["data"].dt.month
    df["dia"] = df["data"].dt.day

    df["ordem_na_safra"] = df.groupby("safra").cumcount() + 1

    return df


def resumir_serie_por_safra(df_serie: pd.DataFrame) -> pd.DataFrame:
    """
    Gera um resumo temporal por safra.
    """

    resumo = (
        df_serie
        .groupby("safra")
        .agg(
            data_inicio=("data", "min"),
            data_fim=("data", "max"),
            total_observacoes=("id_imagem", "count"),
        )
        .reset_index()
    )

    resumo["duracao_dias"] = (
        resumo["data_fim"] - resumo["data_inicio"]
    ).dt.days

    return resumo


def executar_series_temporais(dados: dict) -> dict:
    """
    Executa a organização das séries temporais.
    """

    print("\n=== ORGANIZANDO SÉRIES TEMPORAIS ===\n")

    df_inventario = dados["inventario"]

    df_serie = preparar_serie_temporal(df_inventario)
    df_resumo_safras = resumir_serie_por_safra(df_serie)

    print("[OK] Série temporal criada.")
    print(f"Total de observações: {len(df_serie)}")

    print("\nResumo temporal por safra:")
    print(df_resumo_safras.to_string(index=False))

    dados["serie_temporal"] = df_serie
    dados["resumo_temporal_safras"] = df_resumo_safras

    return dados