"""
estilo.py

Responsável pela identidade visual do Agro Dashboard.

Este módulo:
- carrega o arquivo CSS;
- aplica o estilo geral;
- mantém a identidade visual consistente.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

from pathlib import Path

import streamlit as st


CAMINHO_ARQUIVO_ATUAL = Path(__file__).resolve()

CAMINHO_AGRO_DASHBOARD = CAMINHO_ARQUIVO_ATUAL.parents[1]

CAMINHO_CSS = (
    CAMINHO_AGRO_DASHBOARD
    / "assets"
    / "styles.css"
)


def carregar_css(caminho_css: Path = CAMINHO_CSS) -> str:
    """
    Lê o conteúdo do arquivo CSS.

    Parameters
    ----------
    caminho_css : Path
        Caminho do arquivo CSS.

    Returns
    -------
    str
        Conteúdo do arquivo CSS.
    """

    if not caminho_css.exists():
        return ""

    return caminho_css.read_text(
        encoding="utf-8"
    )


def aplicar_estilo_dashboard() -> None:
    """
    Aplica o CSS personalizado no Streamlit.
    """

    css = carregar_css()

    if not css:
        st.warning(
            "Arquivo de estilo não encontrado: "
            f"{CAMINHO_CSS}"
        )
        return

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True,
    )


def configurar_pagina_streamlit(
    titulo: str,
    icone: str = "🌱",
) -> None:
    """
    Configura as propriedades gerais da página Streamlit.

    Deve ser chamada antes de outros comandos Streamlit na página.

    Parameters
    ----------
    titulo : str
        Título apresentado na aba do navegador.

    icone : str
        Ícone da página.
    """

    st.set_page_config(
        page_title=titulo,
        page_icon=icone,
        layout="wide",
        initial_sidebar_state="expanded",
    )