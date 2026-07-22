"""
utilitarios.py

Funções auxiliares simples do Agro Dashboard.
"""

from pathlib import Path
import pandas as pd


def arquivo_existe(caminho: Path) -> bool:
    """
    Verifica se um arquivo existe.
    """

    return caminho.exists() and caminho.is_file()


def diretorio_existe(caminho: Path) -> bool:
    """
    Verifica se um diretório existe.
    """

    return caminho.exists() and caminho.is_dir()


def converter_data(df: pd.DataFrame, coluna: str = "data") -> pd.DataFrame:
    """
    Converte uma coluna para datetime.
    """

    if df.empty or coluna not in df.columns:
        return df

    df_copia = df.copy()
    df_copia[coluna] = pd.to_datetime(df_copia[coluna])

    return df_copia


def ordenar_por_data(df: pd.DataFrame, coluna: str = "data") -> pd.DataFrame:
    """
    Ordena um DataFrame por data.
    """

    if df.empty or coluna not in df.columns:
        return df

    df_copia = converter_data(df, coluna)

    return df_copia.sort_values(by=coluna).reset_index(drop=True)


def arredondar_colunas_numericas(
    df: pd.DataFrame,
    casas_decimais: int = 4,
) -> pd.DataFrame:
    """
    Arredonda colunas numéricas.
    """

    if df.empty:
        return df

    df_copia = df.copy()

    colunas_numericas = df_copia.select_dtypes(include=["float", "int"]).columns

    df_copia[colunas_numericas] = df_copia[colunas_numericas].round(
        casas_decimais
    )

    return df_copia