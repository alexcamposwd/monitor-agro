"""
tabelas.py

Funções para exibição de tabelas no Agro Dashboard.
"""

import pandas as pd
import streamlit as st


def exibir_tabela(
    df: pd.DataFrame,
    titulo: str,
    mensagem_vazio: str = "Nenhum dado encontrado.",
) -> None:
    """
    Exibe uma tabela no Streamlit.
    """

    st.markdown(f"## {titulo}")

    if df.empty:
        st.warning(mensagem_vazio)
        return

    st.dataframe(df, use_container_width=True)


def exibir_tabela_resumo_fazenda(df: pd.DataFrame) -> None:
    """
    Exibe tabela de resumo da fazenda.
    """

    exibir_tabela(
        df=df,
        titulo="Resumo da Fazenda",
        mensagem_vazio="Resumo da fazenda não encontrado.",
    )


def exibir_tabela_indicadores(df: pd.DataFrame) -> None:
    """
    Exibe tabela de indicadores agrícolas.
    """

    exibir_tabela(
        df=df,
        titulo="Indicadores Agrícolas",
        mensagem_vazio="Indicadores agrícolas não encontrados.",
    )


def exibir_tabela_serie_ndvi(df: pd.DataFrame) -> None:
    """
    Exibe tabela da série NDVI.
    """

    exibir_tabela(
        df=df,
        titulo="Série NDVI",
        mensagem_vazio="Série NDVI não encontrada.",
    )


def exibir_tabela_anomalias(df: pd.DataFrame) -> None:
    """
    Exibe tabela de anomalias.
    """

    exibir_tabela(
        df=df,
        titulo="Anomalias Temporais",
        mensagem_vazio="Nenhuma anomalia encontrada.",
    )