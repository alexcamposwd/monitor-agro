"""
qualidade.py

Preparação e visualização dos dados de qualidade das imagens.

Este módulo diferencia claramente:

- validade estrutural;
- disponibilidade de avaliação atmosférica.

Nenhum percentual de nuvens ou score de qualidade é apresentado
quando o SCL não é categórico oficial.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# IDENTIDADE VISUAL
# ============================================================

COR_VERDE_ESCURO = "#163A24"
COR_VERDE_MEDIO = "#2E7D4F"
COR_VERDE_CLARO = "#8DBB9F"
COR_CINZA = "#87948D"
COR_ALERTA = "#B85C38"
COR_AMARELO = "#D5A629"
COR_BRANCO = "#FFFFFF"


# ============================================================
# CONVERSÕES
# ============================================================

def garantir_colunas_qualidade(
    df_qualidade: pd.DataFrame,
) -> pd.DataFrame:
    """
    Garante que o DataFrame possua as colunas utilizadas pelo Dashboard.

    Também oferece compatibilidade temporária com datasets antigos.
    """

    if df_qualidade.empty:
        return pd.DataFrame()

    df = df_qualidade.copy()

    # Compatibilidade com nomes anteriores.
    aliases = {
        "imagem_estruturalmente_valida": [
            "imagem_aprovada_estruturalmente",
            "imagem_completa",
            "imagem_valida",
        ],
        "qualidade_atmosferica_avaliavel": [
            "atmosfera_avaliavel",
        ],
        "classes_oficiais": [
            "scl_oficial",
        ],
        "normalizado_0_1": [
            "scl_normalizado",
        ],
    }

    for coluna_oficial, alternativas in aliases.items():
        if coluna_oficial in df.columns:
            continue

        coluna_encontrada = next(
            (
                alternativa
                for alternativa in alternativas
                if alternativa in df.columns
            ),
            None,
        )

        if coluna_encontrada is not None:
            df[coluna_oficial] = df[coluna_encontrada]

    valores_padrao = {
        "id_imagem": "",
        "safra": "",
        "data": pd.NaT,
        "imagem_completa": False,
        "imagem_estruturalmente_valida": False,
        "classes_oficiais": False,
        "normalizado_0_1": False,
        "qualidade_atmosferica_avaliavel": False,
        "formato_scl": "DESCONHECIDO",
        "status_qualidade": "QUALIDADE_NAO_CLASSIFICADA",
        "mensagem_qualidade": "",
        "percentual_nodata_amostra": pd.NA,
    }

    for coluna, valor_padrao in valores_padrao.items():
        if coluna not in df.columns:
            df[coluna] = valor_padrao

    return df

def converter_booleano(
    serie: pd.Series,
) -> pd.Series:
    """
    Converte uma série para booleano.
    """

    valores_verdadeiros = {
        "true",
        "1",
        "sim",
        "yes",
        "ok",
        "aprovada",
        "aprovado",
    }

    return (
        serie
        .fillna(False)
        .apply(
            lambda valor: (
                valor
                if isinstance(valor, bool)
                else str(valor).strip().lower()
                in valores_verdadeiros
            )
        )
    )


def preparar_dados_qualidade(
    df_qualidade: pd.DataFrame,
) -> pd.DataFrame:
    """
    Prepara o dataset de qualidade e garante compatibilidade
    com versões anteriores do arquivo.
    """

    if df_qualidade.empty:
        return pd.DataFrame()

    df = garantir_colunas_qualidade(
        df_qualidade
    )

    df["data"] = pd.to_datetime(
        df["data"],
        errors="coerce",
    )

    colunas_booleanas = [
        "imagem_completa",
        "imagem_estruturalmente_valida",
        "imagem_aprovada_estruturalmente",
        "arquivo_existe",
        "classes_oficiais",
        "normalizado_0_1",
        "qualidade_atmosferica_avaliavel",
    ]

    for coluna in colunas_booleanas:
        if coluna in df.columns:
            df[coluna] = converter_booleano(
                df[coluna]
            )

    colunas_numericas = [
        "percentual_nuvem",
        "percentual_sombra",
        "score_qualidade",
        "qualidade_percentual",
        "percentual_pixel_util",
        "percentual_nodata_amostra",
    ]

    for coluna in colunas_numericas:
        if coluna in df.columns:
            df[coluna] = pd.to_numeric(
                df[coluna],
                errors="coerce",
            )

    colunas_ordenacao = [
        coluna
        for coluna in ["safra", "data"]
        if coluna in df.columns
    ]

    if colunas_ordenacao:
        df = df.sort_values(
            by=colunas_ordenacao
        )

    return df.reset_index(drop=True)


# ============================================================
# RESUMO
# ============================================================

def calcular_resumo_qualidade(
    df_qualidade: pd.DataFrame,
) -> dict:
    """
    Calcula o resumo estrutural e atmosférico.
    """

    resumo = {
        "total_imagens": 0,
        "validas_estruturalmente": 0,
        "invalidas_estruturalmente": 0,
        "percentual_validade_estrutural": 0.0,
        "atmosfericamente_avaliaveis": 0,
        "atmosfericamente_nao_avaliadas": 0,
        "percentual_avaliavel": 0.0,
        "scl_oficiais": 0,
        "scl_normalizados": 0,
        "qualidade_media": None,
        "nuvem_media": None,
        "pixel_util_medio": None,
        "total_safras": 0,
    }

    df = preparar_dados_qualidade(
        df_qualidade
    )

    if df.empty:
        return resumo

    total = len(df)

    coluna_estrutural = (
        "imagem_estruturalmente_valida"
    )

    if coluna_estrutural in df.columns:
        validas = int(
            df[coluna_estrutural].sum()
        )
    else:
        validas = 0

    avaliaveis = (
        int(
            df[
                "qualidade_atmosferica_avaliavel"
            ].sum()
        )
        if "qualidade_atmosferica_avaliavel"
        in df.columns
        else 0
    )

    classes_oficiais = (
        int(
            df["classes_oficiais"].sum()
        )
        if "classes_oficiais" in df.columns
        else 0
    )

    normalizados = (
        int(
            df["normalizado_0_1"].sum()
        )
        if "normalizado_0_1" in df.columns
        else 0
    )

    resumo["total_imagens"] = total
    resumo["validas_estruturalmente"] = validas
    resumo["invalidas_estruturalmente"] = (
        total - validas
    )

    resumo["percentual_validade_estrutural"] = round(
        validas / total * 100
        if total > 0
        else 0,
        2,
    )

    resumo["atmosfericamente_avaliaveis"] = avaliaveis
    resumo["atmosfericamente_nao_avaliadas"] = (
        total - avaliaveis
    )

    resumo["percentual_avaliavel"] = round(
        avaliaveis / total * 100
        if total > 0
        else 0,
        2,
    )

    resumo["scl_oficiais"] = classes_oficiais
    resumo["scl_normalizados"] = normalizados

    if "safra" in df.columns:
        resumo["total_safras"] = int(
            df["safra"].nunique()
        )

    # Só calcula métricas atmosféricas quando houver imagens avaliáveis.
    if avaliaveis > 0:
        df_avaliavel = df[
            df[
                "qualidade_atmosferica_avaliavel"
            ]
        ].copy()

        for coluna, chave in [
            (
                "qualidade_percentual",
                "qualidade_media",
            ),
            (
                "percentual_nuvem",
                "nuvem_media",
            ),
            (
                "percentual_pixel_util",
                "pixel_util_medio",
            ),
        ]:
            if coluna in df_avaliavel.columns:
                valores = (
                    df_avaliavel[coluna]
                    .dropna()
                )

                if not valores.empty:
                    resumo[chave] = round(
                        float(valores.mean()),
                        2,
                    )

    return resumo


def calcular_resumo_por_safra(
    df_qualidade: pd.DataFrame,
) -> pd.DataFrame:
    """
    Consolida validade estrutural e disponibilidade atmosférica
    por safra sem falhar quando um arquivo antigo for carregado.
    """

    df = preparar_dados_qualidade(
        df_qualidade
    )

    if df.empty or "safra" not in df.columns:
        return pd.DataFrame()

    resumo = (
        df.groupby("safra", dropna=False)
        .agg(
            total_imagens=(
                "id_imagem",
                "count",
            ),
            validas_estruturalmente=(
                "imagem_estruturalmente_valida",
                "sum",
            ),
            atmosfericamente_avaliaveis=(
                "qualidade_atmosferica_avaliavel",
                "sum",
            ),
            scl_oficiais=(
                "classes_oficiais",
                "sum",
            ),
            scl_normalizados=(
                "normalizado_0_1",
                "sum",
            ),
        )
        .reset_index()
    )

    colunas_contagem = [
        "total_imagens",
        "validas_estruturalmente",
        "atmosfericamente_avaliaveis",
        "scl_oficiais",
        "scl_normalizados",
    ]

    for coluna in colunas_contagem:
        resumo[coluna] = pd.to_numeric(
            resumo[coluna],
            errors="coerce",
        ).fillna(0).astype(int)

    resumo["invalidas_estruturalmente"] = (
        resumo["total_imagens"]
        - resumo["validas_estruturalmente"]
    )

    resumo["atmosfericamente_nao_avaliadas"] = (
        resumo["total_imagens"]
        - resumo["atmosfericamente_avaliaveis"]
    )

    resumo["validade_estrutural_percentual"] = (
        resumo["validas_estruturalmente"]
        .div(
            resumo["total_imagens"].replace(0, pd.NA)
        )
        .mul(100)
        .fillna(0)
        .round(2)
    )

    resumo["avaliavel_percentual"] = (
        resumo["atmosfericamente_avaliaveis"]
        .div(
            resumo["total_imagens"].replace(0, pd.NA)
        )
        .mul(100)
        .fillna(0)
        .round(2)
    )

    return resumo


# ============================================================
# LAYOUT DOS GRÁFICOS
# ============================================================

def aplicar_layout_grafico(
    figura,
    titulo: str,
    eixo_x: str = "",
    eixo_y: str = "",
):
    """
    Aplica a identidade visual do Monitor Agro.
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
        },
    )

    figura.update_xaxes(
        title=eixo_x,
        showgrid=False,
    )

    figura.update_yaxes(
        title=eixo_y,
        gridcolor="rgba(82,96,90,0.12)",
        zeroline=False,
    )

    return figura


# ============================================================
# GRÁFICOS
# ============================================================

def grafico_validade_estrutural_por_safra(
    df_qualidade: pd.DataFrame,
) -> None:
    """
    Exibe imagens estruturalmente válidas e inválidas por safra.
    """

    resumo = calcular_resumo_por_safra(
        df_qualidade
    )

    colunas_necessarias = {
        "safra",
        "validas_estruturalmente",
        "invalidas_estruturalmente",
    }

    if resumo.empty:
        st.warning(
            "Não há dados para o gráfico estrutural."
        )
        return

    if not colunas_necessarias.issubset(
        resumo.columns
    ):
        st.error(
            "O resumo de qualidade não possui as colunas "
            "necessárias para o gráfico estrutural."
        )
        return

    figura = go.Figure()

    figura.add_trace(
        go.Bar(
            name="Válidas",
            x=resumo["safra"],
            y=resumo["validas_estruturalmente"],
            marker_color=COR_VERDE_MEDIO,
            hovertemplate=(
                "<b>Safra:</b> %{x}<br>"
                "<b>Válidas:</b> %{y}"
                "<extra></extra>"
            ),
        )
    )

    figura.add_trace(
        go.Bar(
            name="Inválidas",
            x=resumo["safra"],
            y=resumo["invalidas_estruturalmente"],
            marker_color=COR_ALERTA,
            hovertemplate=(
                "<b>Safra:</b> %{x}<br>"
                "<b>Inválidas:</b> %{y}"
                "<extra></extra>"
            ),
        )
    )

    figura.update_layout(
        barmode="stack"
    )

    figura = aplicar_layout_grafico(
        figura=figura,
        titulo="Validade estrutural por safra",
        eixo_x="Safra",
        eixo_y="Quantidade de imagens",
    )

    st.plotly_chart(
        figura,
        use_container_width=True,
    )


def grafico_avaliacao_atmosferica_por_safra(
    df_qualidade: pd.DataFrame,
) -> None:
    """
    Exibe imagens com qualidade atmosférica avaliável e não avaliada.
    """

    resumo = calcular_resumo_por_safra(
        df_qualidade
    )

    if resumo.empty:
        st.warning(
            "Não há dados para o gráfico atmosférico."
        )
        return

    figura = go.Figure()

    figura.add_trace(
        go.Bar(
            name="Avaliável",
            x=resumo["safra"],
            y=resumo[
                "atmosfericamente_avaliaveis"
            ],
            marker_color=COR_VERDE_MEDIO,
        )
    )

    figura.add_trace(
        go.Bar(
            name="Não avaliada",
            x=resumo["safra"],
            y=resumo[
                "atmosfericamente_nao_avaliadas"
            ],
            marker_color=COR_AMARELO,
        )
    )

    figura.update_layout(
        barmode="stack"
    )

    figura = aplicar_layout_grafico(
        figura=figura,
        titulo="Disponibilidade da avaliação atmosférica",
        eixo_x="Safra",
        eixo_y="Quantidade de imagens",
    )

    st.plotly_chart(
        figura,
        use_container_width=True,
    )


def grafico_formatos_scl(
    df_qualidade: pd.DataFrame,
) -> None:
    """
    Exibe a distribuição dos formatos SCL encontrados.
    """

    df = preparar_dados_qualidade(
        df_qualidade
    )

    if df.empty or "formato_scl" not in df.columns:
        st.warning(
            "Não há dados sobre o formato SCL."
        )
        return

    contagem = (
        df["formato_scl"]
        .fillna("DESCONHECIDO")
        .value_counts()
        .rename_axis("formato_scl")
        .reset_index(name="quantidade")
    )

    figura = px.pie(
        contagem,
        names="formato_scl",
        values="quantidade",
        hole=0.55,
        color="formato_scl",
        color_discrete_map={
            "SCL_CATEGORICO_OFICIAL": (
                COR_VERDE_MEDIO
            ),
            "SCL_NORMALIZADO": COR_AMARELO,
            "VISUALIZACAO_MULTIBANDA": (
                COR_ALERTA
            ),
            "FORMATO_DESCONHECIDO": COR_CINZA,
        },
    )

    figura.update_traces(
        textposition="inside",
        textinfo="percent+label",
    )

    figura.update_layout(
        title={
            "text": "Formatos SCL encontrados",
            "x": 0.01,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": COR_VERDE_ESCURO,
            },
        },
        paper_bgcolor="rgba(0,0,0,0)",
        font={
            "color": "#52605A",
        },
        margin={
            "l": 20,
            "r": 20,
            "t": 70,
            "b": 40,
        },
    )

    st.plotly_chart(
        figura,
        use_container_width=True,
    )


# ============================================================
# TABELAS
# ============================================================

def preparar_resumo_safras_exibicao(
    df_qualidade: pd.DataFrame,
) -> pd.DataFrame:
    """
    Prepara o resumo por safra.
    """

    resumo = calcular_resumo_por_safra(
        df_qualidade
    )

    if resumo.empty:
        return pd.DataFrame()

    nomes = {
        "safra": "Safra",
        "total_imagens": "Imagens",
        "validas_estruturalmente": (
            "Estruturalmente válidas"
        ),
        "invalidas_estruturalmente": (
            "Estruturalmente inválidas"
        ),
        "validade_estrutural_percentual": (
            "Validade estrutural (%)"
        ),
        "atmosfericamente_avaliaveis": (
            "Atmosfericamente avaliáveis"
        ),
        "atmosfericamente_nao_avaliadas": (
            "Atmosfera não avaliada"
        ),
        "avaliavel_percentual": (
            "Avaliação atmosférica (%)"
        ),
        "scl_oficiais": "SCL oficiais",
        "scl_normalizados": "SCL normalizados",
    }

    colunas = [
        coluna
        for coluna in nomes
        if coluna in resumo.columns
    ]

    return resumo[
        colunas
    ].rename(
        columns={
            coluna: nomes[coluna]
            for coluna in colunas
        }
    )


def preparar_tabela_qualidade(
    df_qualidade: pd.DataFrame,
) -> pd.DataFrame:
    """
    Prepara a tabela individual das imagens.
    """

    df = preparar_dados_qualidade(
        df_qualidade
    )

    if df.empty:
        return pd.DataFrame()

    if "data" in df.columns:
        df["data"] = (
            df["data"]
            .dt.strftime("%d/%m/%Y")
        )

    nomes = {
        "id_imagem": "Imagem",
        "safra": "Safra",
        "data": "Data",
        "imagem_completa": "Completa",
        "imagem_estruturalmente_valida": (
            "Estruturalmente válida"
        ),
        "formato_scl": "Formato SCL",
        "classes_oficiais": "Classes oficiais",
        "normalizado_0_1": "Normalizado 0–1",
        "qualidade_atmosferica_avaliavel": (
            "Qualidade atmosférica avaliável"
        ),
        "percentual_nodata_amostra": (
            "NoData da amostra (%)"
        ),
        "status_qualidade": "Status",
        "mensagem_qualidade": "Mensagem",
    }

    colunas = [
        coluna
        for coluna in nomes
        if coluna in df.columns
    ]

    return df[
        colunas
    ].rename(
        columns={
            coluna: nomes[coluna]
            for coluna in colunas
        }
    )