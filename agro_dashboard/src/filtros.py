"""
filtros.py

Filtros reutilizáveis do Agro Dashboard.

Responsabilidades:
- criar filtros Streamlit;
- aplicar filtros nos DataFrames;
- não realizar cálculos analíticos;
- não alterar os arquivos de origem.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

from datetime import date
from typing import Optional

import pandas as pd
import streamlit as st


def obter_safras_disponiveis(
    df: pd.DataFrame,
    coluna_safra: str = "safra",
) -> list:
    """
    Retorna a lista ordenada de safras disponíveis.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame que contém as safras.

    coluna_safra : str
        Nome da coluna de safra.

    Returns
    -------
    list
        Lista de safras disponíveis.
    """

    if df.empty:
        return []

    if coluna_safra not in df.columns:
        return []

    return sorted(
        df[coluna_safra]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )


def filtro_safra(
    df: pd.DataFrame,
    coluna_safra: str = "safra",
    texto: str = "Selecione as safras",
    chave: Optional[str] = None,
) -> list:
    """
    Cria filtro de múltipla seleção por safra.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame utilizado para obter as safras.

    coluna_safra : str
        Nome da coluna de safra.

    texto : str
        Texto exibido no filtro.

    chave : str, optional
        Chave única do componente Streamlit.

    Returns
    -------
    list
        Safras selecionadas.
    """

    safras = obter_safras_disponiveis(
        df=df,
        coluna_safra=coluna_safra,
    )

    if not safras:
        return []

    return st.multiselect(
        label=texto,
        options=safras,
        default=safras,
        key=chave,
    )


def filtro_safra_unica(
    df: pd.DataFrame,
    coluna_safra: str = "safra",
    texto: str = "Selecione a safra",
    chave: Optional[str] = None,
) -> Optional[str]:
    """
    Cria filtro de seleção de uma única safra.

    Returns
    -------
    str | None
        Safra selecionada.
    """

    safras = obter_safras_disponiveis(
        df=df,
        coluna_safra=coluna_safra,
    )

    if not safras:
        return None

    return st.selectbox(
        label=texto,
        options=safras,
        key=chave,
    )


def aplicar_filtro_safra(
    df: pd.DataFrame,
    safras_selecionadas: list,
    coluna_safra: str = "safra",
) -> pd.DataFrame:
    """
    Aplica filtro por safra.

    Quando nenhuma safra é selecionada, retorna um DataFrame vazio.
    """

    if df.empty:
        return df.copy()

    if coluna_safra not in df.columns:
        return df.copy()

    if not safras_selecionadas:
        return df.iloc[0:0].copy()

    return df[
        df[coluna_safra]
        .astype(str)
        .isin(safras_selecionadas)
    ].copy()


def obter_intervalo_datas(
    df: pd.DataFrame,
    coluna_data: str = "data",
) -> tuple[Optional[date], Optional[date]]:
    """
    Obtém a menor e a maior data válidas de um DataFrame.

    Returns
    -------
    tuple
        Data inicial e data final.
    """

    if df.empty:
        return None, None

    if coluna_data not in df.columns:
        return None, None

    datas = pd.to_datetime(
        df[coluna_data],
        errors="coerce",
    ).dropna()

    if datas.empty:
        return None, None

    return (
        datas.min().date(),
        datas.max().date(),
    )


def filtro_intervalo_datas(
    df: pd.DataFrame,
    coluna_data: str = "data",
    texto: str = "Intervalo de datas",
    chave: Optional[str] = None,
) -> tuple[Optional[date], Optional[date]]:
    """
    Cria filtro de intervalo de datas.

    Returns
    -------
    tuple
        Data inicial e data final selecionadas.
    """

    data_minima, data_maxima = obter_intervalo_datas(
        df=df,
        coluna_data=coluna_data,
    )

    if data_minima is None or data_maxima is None:
        return None, None

    intervalo = st.date_input(
        label=texto,
        value=(
            data_minima,
            data_maxima,
        ),
        min_value=data_minima,
        max_value=data_maxima,
        key=chave,
    )

    if isinstance(intervalo, tuple):
        if len(intervalo) == 2:
            return intervalo[0], intervalo[1]

        if len(intervalo) == 1:
            return intervalo[0], intervalo[0]

    if isinstance(intervalo, list):
        if len(intervalo) == 2:
            return intervalo[0], intervalo[1]

        if len(intervalo) == 1:
            return intervalo[0], intervalo[0]

    return intervalo, intervalo


def aplicar_filtro_periodo(
    df: pd.DataFrame,
    data_inicial: Optional[date],
    data_final: Optional[date],
    coluna_data: str = "data",
) -> pd.DataFrame:
    """
    Aplica filtro de período em um DataFrame.
    """

    if df.empty:
        return df.copy()

    if coluna_data not in df.columns:
        return df.copy()

    if data_inicial is None or data_final is None:
        return df.copy()

    df_filtrado = df.copy()

    df_filtrado[coluna_data] = pd.to_datetime(
        df_filtrado[coluna_data],
        errors="coerce",
    )

    data_inicial_timestamp = pd.Timestamp(
        data_inicial
    )

    data_final_timestamp = pd.Timestamp(
        data_final
    )

    mascara = (
        df_filtrado[coluna_data]
        >= data_inicial_timestamp
    ) & (
        df_filtrado[coluna_data]
        <= data_final_timestamp
    )

    return df_filtrado[mascara].copy()


def filtro_tipo_anomalia(
    df: pd.DataFrame,
    coluna_tipo: str = "tipo_anomalia",
    chave: Optional[str] = None,
) -> list:
    """
    Cria filtro de múltipla seleção por tipo de anomalia.
    """

    if df.empty:
        return []

    if coluna_tipo not in df.columns:
        return []

    tipos = sorted(
        df[coluna_tipo]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    if not tipos:
        return []

    return st.multiselect(
        label="Tipo de anomalia",
        options=tipos,
        default=tipos,
        key=chave,
    )


def aplicar_filtro_tipo_anomalia(
    df: pd.DataFrame,
    tipos_selecionados: list,
    coluna_tipo: str = "tipo_anomalia",
) -> pd.DataFrame:
    """
    Aplica filtro por tipo de anomalia.
    """

    if df.empty:
        return df.copy()

    if coluna_tipo not in df.columns:
        return df.copy()

    if not tipos_selecionados:
        return df.iloc[0:0].copy()

    return df[
        df[coluna_tipo]
        .astype(str)
        .isin(tipos_selecionados)
    ].copy()