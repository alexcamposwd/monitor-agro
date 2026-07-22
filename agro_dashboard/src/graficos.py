"""
graficos.py

Gráficos interativos do Agro Dashboard.

Todos os gráficos utilizam Plotly.

Responsabilidades:
- apresentar dados produzidos pelo Agro Analytics;
- aplicar identidade visual consistente;
- não realizar processamento geoespacial;
- não gerar novos indicadores analíticos.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


COR_VERDE_ESCURO = "#163A24"
COR_VERDE_MEDIO = "#2E7D4F"
COR_VERDE_CLARO = "#8DBB9F"
COR_CINZA = "#87948D"
COR_DESTAQUE = "#D5A629"
COR_ALERTA = "#B85C38"
COR_BRANCO = "#FFFFFF"

PALETA_SAFRAS = [
    "#163A24",
    "#2E7D4F",
    "#57956D",
    "#7CAF8C",
    "#A3C8AE",
    "#C8DFCF",
]


def aplicar_layout_padrao(
    figura,
    titulo: str,
    titulo_eixo_x: str = "",
    titulo_eixo_y: str = "",
):
    """
    Aplica o padrão visual do Monitor Agro a um gráfico Plotly.
    """

    figura.update_layout(
        title={
            "text": titulo,
            "x": 0.01,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": COR_VERDE_ESCURO,
            },
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={
            "family": "Arial",
            "color": "#52605A",
        },
        margin={
            "l": 30,
            "r": 25,
            "t": 70,
            "b": 35,
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
        },
        hoverlabel={
            "bgcolor": COR_BRANCO,
            "font_size": 13,
            "font_family": "Arial",
        },
    )

    figura.update_xaxes(
        title=titulo_eixo_x,
        showgrid=False,
        linecolor="rgba(82,96,90,0.20)",
    )

    figura.update_yaxes(
        title=titulo_eixo_y,
        gridcolor="rgba(82,96,90,0.12)",
        zeroline=False,
    )

    return figura


def preparar_serie_ndvi(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Prepara a série NDVI para os gráficos temporais.
    """

    if df.empty:
        return pd.DataFrame()

    colunas_obrigatorias = {
        "safra",
        "data",
        "ndvi_medio",
    }

    if not colunas_obrigatorias.issubset(
        df.columns
    ):
        return pd.DataFrame()

    df_plot = df.copy()

    df_plot["data"] = pd.to_datetime(
        df_plot["data"],
        errors="coerce",
    )

    df_plot["ndvi_medio"] = pd.to_numeric(
        df_plot["ndvi_medio"],
        errors="coerce",
    )

    df_plot = df_plot.dropna(
        subset=[
            "safra",
            "data",
            "ndvi_medio",
        ]
    )

    return df_plot.sort_values(
        by=["safra", "data"]
    ).reset_index(drop=True)


def identificar_picos_serie(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Identifica o maior NDVI médio de cada safra exibida.
    """

    df_preparado = preparar_serie_ndvi(
        df
    )

    if df_preparado.empty:
        return pd.DataFrame()

    indices_picos = (
        df_preparado
        .groupby("safra")["ndvi_medio"]
        .idxmax()
    )

    return (
        df_preparado
        .loc[indices_picos]
        .sort_values("safra")
        .reset_index(drop=True)
    )


def grafico_ndvi_medio_por_safra(
    df: pd.DataFrame,
) -> None:
    """
    Exibe gráfico do NDVI médio por safra.
    """

    if df.empty:
        st.warning(
            "Dados de comparação entre safras não encontrados."
        )
        return

    if not {
        "safra",
        "ndvi_medio",
    }.issubset(df.columns):
        st.warning(
            "Colunas necessárias para o gráfico não encontradas."
        )
        return

    df_plot = df.copy()

    df_plot["ndvi_medio"] = pd.to_numeric(
        df_plot["ndvi_medio"],
        errors="coerce",
    )

    df_plot = df_plot.dropna(
        subset=["safra", "ndvi_medio"]
    )

    fig = px.bar(
        df_plot,
        x="safra",
        y="ndvi_medio",
        text="ndvi_medio",
        color="ndvi_medio",
        color_continuous_scale=[
            "#DDEBE2",
            COR_VERDE_MEDIO,
            COR_VERDE_ESCURO,
        ],
    )

    fig.update_traces(
        texttemplate="%{text:.4f}",
        textposition="outside",
        marker_line_width=0,
        hovertemplate=(
            "<b>Safra:</b> %{x}<br>"
            "<b>NDVI médio:</b> %{y:.4f}"
            "<extra></extra>"
        ),
    )

    fig.update_coloraxes(
        showscale=False
    )

    fig.update_yaxes(
        range=[
            0,
            max(
                0.65,
                float(
                    df_plot[
                        "ndvi_medio"
                    ].max()
                ) + 0.08,
            ),
        ]
    )

    fig = aplicar_layout_padrao(
        figura=fig,
        titulo="NDVI médio por safra",
        titulo_eixo_x="Safra",
        titulo_eixo_y="NDVI médio",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


def grafico_ndvi_medio_indicadores(
    df: pd.DataFrame,
) -> None:
    """
    Exibe NDVI médio por safra usando o dataset de indicadores.
    """

    if df.empty:
        st.warning(
            "Indicadores agrícolas não encontrados."
        )
        return

    if not {
        "safra",
        "ndvi_medio_safra",
    }.issubset(df.columns):
        st.warning(
            "Colunas de NDVI médio não encontradas."
        )
        return

    df_plot = df.copy()

    df_plot["ndvi_medio_safra"] = pd.to_numeric(
        df_plot["ndvi_medio_safra"],
        errors="coerce",
    )

    df_plot = df_plot.dropna(
        subset=[
            "safra",
            "ndvi_medio_safra",
        ]
    )

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=df_plot["safra"],
            y=df_plot["ndvi_medio_safra"],
            text=df_plot[
                "ndvi_medio_safra"
            ].round(4),
            textposition="outside",
            marker={
                "color": COR_VERDE_MEDIO,
                "line": {
                    "width": 0,
                },
            },
            hovertemplate=(
                "<b>Safra:</b> %{x}<br>"
                "<b>NDVI médio:</b> %{y:.4f}"
                "<extra></extra>"
            ),
        )
    )

    fig = aplicar_layout_padrao(
        figura=fig,
        titulo="Vigor médio por safra",
        titulo_eixo_x="Safra",
        titulo_eixo_y="NDVI médio",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


def grafico_pico_e_minimo_ndvi(
    df: pd.DataFrame,
) -> None:
    """
    Compara o pico e o menor NDVI médio de cada safra.
    """

    if df.empty:
        st.warning(
            "Indicadores agrícolas não encontrados."
        )
        return

    colunas = {
        "safra",
        "valor_pico_ndvi",
        "valor_menor_ndvi",
    }

    if not colunas.issubset(df.columns):
        st.warning(
            "Colunas de pico e mínimo NDVI não encontradas."
        )
        return

    df_plot = df.copy()

    for coluna in [
        "valor_pico_ndvi",
        "valor_menor_ndvi",
    ]:
        df_plot[coluna] = pd.to_numeric(
            df_plot[coluna],
            errors="coerce",
        )

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            name="Pico NDVI",
            x=df_plot["safra"],
            y=df_plot["valor_pico_ndvi"],
            marker_color=COR_VERDE_MEDIO,
            hovertemplate=(
                "<b>Safra:</b> %{x}<br>"
                "<b>Pico:</b> %{y:.4f}"
                "<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Bar(
            name="Menor NDVI",
            x=df_plot["safra"],
            y=df_plot["valor_menor_ndvi"],
            marker_color=COR_DESTAQUE,
            hovertemplate=(
                "<b>Safra:</b> %{x}<br>"
                "<b>Menor NDVI:</b> %{y:.4f}"
                "<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        barmode="group"
    )

    fig = aplicar_layout_padrao(
        figura=fig,
        titulo="Pico e menor NDVI por safra",
        titulo_eixo_x="Safra",
        titulo_eixo_y="NDVI",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


def grafico_amplitude_ndvi(
    df: pd.DataFrame,
) -> None:
    """
    Exibe a amplitude NDVI de cada safra.
    """

    if df.empty:
        st.warning(
            "Dados de amplitude NDVI não encontrados."
        )
        return

    if not {
        "safra",
        "amplitude_ndvi",
    }.issubset(df.columns):
        st.warning(
            "Colunas de amplitude NDVI não encontradas."
        )
        return

    df_plot = df.copy()

    df_plot["amplitude_ndvi"] = pd.to_numeric(
        df_plot["amplitude_ndvi"],
        errors="coerce",
    )

    df_plot = df_plot.sort_values(
        by="amplitude_ndvi",
        ascending=True,
    )

    fig = px.bar(
        df_plot,
        x="amplitude_ndvi",
        y="safra",
        orientation="h",
        text="amplitude_ndvi",
        color="amplitude_ndvi",
        color_continuous_scale=[
            COR_VERDE_CLARO,
            COR_VERDE_MEDIO,
            COR_VERDE_ESCURO,
        ],
    )

    fig.update_traces(
        texttemplate="%{text:.4f}",
        textposition="outside",
        hovertemplate=(
            "<b>Safra:</b> %{y}<br>"
            "<b>Amplitude:</b> %{x:.4f}"
            "<extra></extra>"
        ),
    )

    fig.update_coloraxes(
        showscale=False
    )

    fig = aplicar_layout_padrao(
        figura=fig,
        titulo="Amplitude vegetativa por safra",
        titulo_eixo_x="Amplitude NDVI",
        titulo_eixo_y="Safra",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


def grafico_serie_ndvi(
    df: pd.DataFrame,
    destacar_picos: bool = False,
) -> None:
    """
    Exibe a série temporal do NDVI médio.

    Parameters
    ----------
    df : pd.DataFrame
        Dados da série NDVI.

    destacar_picos : bool
        Indica se os picos de cada safra devem ser destacados.
    """

    df_plot = preparar_serie_ndvi(
        df
    )

    if df_plot.empty:
        st.warning(
            "Dados da série NDVI não encontrados."
        )
        return

    fig = px.line(
        df_plot,
        x="data",
        y="ndvi_medio",
        color="safra",
        markers=True,
        color_discrete_sequence=PALETA_SAFRAS,
    )

    fig.update_traces(
        line={
            "width": 2.5,
        },
        marker={
            "size": 7,
        },
        hovertemplate=(
            "<b>Safra:</b> %{fullData.name}<br>"
            "<b>Data:</b> %{x|%d/%m/%Y}<br>"
            "<b>NDVI médio:</b> %{y:.4f}"
            "<extra></extra>"
        ),
    )

    if destacar_picos:
        df_picos = identificar_picos_serie(
            df_plot
        )

        if not df_picos.empty:
            fig.add_trace(
                go.Scatter(
                    x=df_picos["data"],
                    y=df_picos["ndvi_medio"],
                    mode="markers+text",
                    name="Picos",
                    marker={
                        "size": 13,
                        "color": COR_DESTAQUE,
                        "symbol": "diamond",
                        "line": {
                            "color": COR_BRANCO,
                            "width": 2,
                        },
                    },
                    text=df_picos["safra"],
                    textposition="top center",
                    hovertemplate=(
                        "<b>Pico da safra:</b> %{text}<br>"
                        "<b>Data:</b> %{x|%d/%m/%Y}<br>"
                        "<b>NDVI:</b> %{y:.4f}"
                        "<extra></extra>"
                    ),
                )
            )

    fig = aplicar_layout_padrao(
        figura=fig,
        titulo="Evolução temporal do NDVI médio",
        titulo_eixo_x="Data",
        titulo_eixo_y="NDVI médio",
    )

    fig.update_yaxes(
        range=[
            min(
                -0.05,
                float(
                    df_plot["ndvi_medio"].min()
                ) - 0.05,
            ),
            min(
                1.0,
                float(
                    df_plot["ndvi_medio"].max()
                ) + 0.08,
            ),
        ]
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


def grafico_ndvi_normalizado_ciclo(
    df: pd.DataFrame,
) -> None:
    """
    Compara safras usando a ordem relativa das observações.

    Cada safra começa na observação 1, facilitando a comparação
    entre ciclos que ocorreram em anos diferentes.
    """

    df_plot = preparar_serie_ndvi(
        df
    )

    if df_plot.empty:
        st.warning(
            "Dados insuficientes para comparar os ciclos."
        )
        return

    df_plot["observacao_ciclo"] = (
        df_plot
        .groupby("safra")
        .cumcount()
        + 1
    )

    fig = px.line(
        df_plot,
        x="observacao_ciclo",
        y="ndvi_medio",
        color="safra",
        markers=True,
        color_discrete_sequence=PALETA_SAFRAS,
    )

    fig.update_traces(
        line={
            "width": 2.5,
        },
        marker={
            "size": 6,
        },
        hovertemplate=(
            "<b>Safra:</b> %{fullData.name}<br>"
            "<b>Observação:</b> %{x}<br>"
            "<b>NDVI médio:</b> %{y:.4f}"
            "<extra></extra>"
        ),
    )

    fig = aplicar_layout_padrao(
        figura=fig,
        titulo="Comparação relativa dos ciclos agrícolas",
        titulo_eixo_x="Ordem da observação na safra",
        titulo_eixo_y="NDVI médio",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


def grafico_anomalias_por_safra(
    df: pd.DataFrame,
) -> None:
    """
    Exibe a quantidade de anomalias por safra.
    """

    if df.empty:
        st.info(
            "Nenhuma anomalia disponível para exibição."
        )
        return

    if not {
        "safra",
        "tipo_anomalia",
    }.issubset(df.columns):
        st.warning(
            "Colunas de anomalias não encontradas."
        )
        return

    df_contagem = (
        df.groupby(
            [
                "safra",
                "tipo_anomalia",
            ]
        )
        .size()
        .reset_index(
            name="total_anomalias"
        )
    )

    fig = px.bar(
        df_contagem,
        x="safra",
        y="total_anomalias",
        color="tipo_anomalia",
        barmode="group",
        color_discrete_map={
            "salto_brusco": COR_VERDE_MEDIO,
            "queda_brusca": COR_ALERTA,
        },
    )

    fig = aplicar_layout_padrao(
        figura=fig,
        titulo="Anomalias temporais por safra",
        titulo_eixo_x="Safra",
        titulo_eixo_y="Quantidade",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )