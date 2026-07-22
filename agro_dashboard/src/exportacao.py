"""
exportacao.py

Funções de exportação/download do Agro Dashboard.
"""

import pandas as pd
import streamlit as st


def converter_dataframe_para_csv(df: pd.DataFrame) -> bytes:
    """
    Converte DataFrame para CSV em bytes.
    """

    return df.to_csv(index=False).encode("utf-8-sig")


def botao_download_csv(
    df: pd.DataFrame,
    nome_arquivo: str,
    rotulo: str,
) -> None:
    """
    Exibe botão de download para CSV.
    """

    if df.empty:
        st.warning(f"{nome_arquivo} não encontrado ou vazio.")
        return

    csv = converter_dataframe_para_csv(df)

    st.download_button(
        label=rotulo,
        data=csv,
        file_name=nome_arquivo,
        mime="text/csv",
    )