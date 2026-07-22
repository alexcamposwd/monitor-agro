"""
main_dashboard.py

Dashboard principal do Produto 3: Agro Dashboard.
"""

import streamlit as st

from agro_dashboard.src.leitura import carregar_datasets


def exibir_kpis(resumo_fazenda):
    """
    Exibe KPIs principais.
    """

    if resumo_fazenda.empty:
        st.warning("Resumo da fazenda não encontrado.")
        return

    linha = resumo_fazenda.iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Safras analisadas", linha["total_safras_analisadas"])
    col2.metric("Melhor safra", linha["melhor_safra"])
    col3.metric("Pior safra", linha["pior_safra"])
    col4.metric("NDVI médio geral", linha["ndvi_medio_geral"])


def exibir_dashboard():
    """
    Exibe o dashboard inicial.
    """

    st.set_page_config(
        page_title="Monitor Agro",
        layout="wide",
    )

    st.title("Monitor Agro")
    st.subheader("Agro Dashboard")

    dados = carregar_datasets()

    st.markdown("## Visão Geral")
    exibir_kpis(dados["resumo_fazenda"])

    st.markdown("## Indicadores Agrícolas")
    if dados["indicadores_agricolas"].empty:
        st.warning("Arquivo indicadores_agricolas.csv não encontrado.")
    else:
        st.dataframe(dados["indicadores_agricolas"], use_container_width=True)

    st.markdown("## Comparação entre Safras")
    if dados["comparacao_safras"].empty:
        st.warning("Arquivo comparacao_safras.csv não encontrado.")
    else:
        st.bar_chart(
            dados["comparacao_safras"],
            x="safra",
            y="ndvi_medio",
        )

    st.markdown("## Dataset Principal do Dashboard")
    if dados["dataset_dashboard"].empty:
        st.warning("Arquivo dataset_dashboard.csv não encontrado.")
    else:
        st.dataframe(dados["dataset_dashboard"], use_container_width=True)