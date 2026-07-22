"""
03_Series_Temporais.py

Página profissional de séries temporais do Monitor Agro.

Apresenta:
- filtro por safra;
- filtro por intervalo de datas;
- evolução temporal do NDVI médio;
- destaque dos picos de cada safra;
- comparação relativa dos ciclos;
- resumo da seleção;
- tabela detalhada em seção recolhível.
"""

import pandas as pd
import streamlit as st

from agro_dashboard.src.estilo import (
    aplicar_estilo_dashboard,
    configurar_pagina_streamlit,
)

from agro_dashboard.src.filtros import (
    aplicar_filtro_periodo,
    aplicar_filtro_safra,
    filtro_intervalo_datas,
    filtro_safra,
)

from agro_dashboard.src.graficos import (
    grafico_ndvi_normalizado_ciclo,
    grafico_serie_ndvi,
    identificar_picos_serie,
)

from agro_dashboard.src.layout import (
    exibir_cabecalho_principal,
    exibir_card_metrica,
    exibir_rodape,
    exibir_titulo_secao,
)

from agro_dashboard.src.leitura import (
    carregar_datasets,
)


def preparar_tabela_serie(
    df_serie: pd.DataFrame,
) -> pd.DataFrame:
    """
    Prepara a série temporal para exibição em tabela.
    """

    if df_serie.empty:
        return pd.DataFrame()

    df = df_serie.copy()

    if "data" in df.columns:
        datas = pd.to_datetime(
            df["data"],
            errors="coerce",
        )

        df["data"] = datas.dt.strftime(
            "%d/%m/%Y"
        )

    colunas_numericas = [
        "ndvi_medio",
        "ndvi_minimo",
        "ndvi_maximo",
        "ndvi_desvio",
    ]

    for coluna in colunas_numericas:
        if coluna in df.columns:
            df[coluna] = pd.to_numeric(
                df[coluna],
                errors="coerce",
            ).round(4)

    nomes_colunas = {
        "safra": "Safra",
        "data": "Data",
        "ndvi_medio": "NDVI médio",
        "ndvi_minimo": "NDVI mínimo",
        "ndvi_maximo": "NDVI máximo",
        "ndvi_desvio": "Desvio padrão",
        "pixels_validos": "Pixels válidos",
        "classificacao_ndvi": "Classificação",
    }

    colunas_disponiveis = [
        coluna
        for coluna in nomes_colunas
        if coluna in df.columns
    ]

    return df[
        colunas_disponiveis
    ].rename(
        columns={
            coluna: nomes_colunas[coluna]
            for coluna in colunas_disponiveis
        }
    )


def obter_resumo_serie(
    df_serie: pd.DataFrame,
) -> dict:
    """
    Gera resumo da série temporal selecionada.
    """

    resumo = {
        "total_observacoes": 0,
        "total_safras": 0,
        "ndvi_medio": None,
        "maior_ndvi": None,
        "data_maior_ndvi": "Não disponível",
        "periodo": "Não disponível",
    }

    if df_serie.empty:
        return resumo

    df = df_serie.copy()

    df["data"] = pd.to_datetime(
        df["data"],
        errors="coerce",
    )

    df["ndvi_medio"] = pd.to_numeric(
        df["ndvi_medio"],
        errors="coerce",
    )

    df = df.dropna(
        subset=[
            "safra",
            "data",
            "ndvi_medio",
        ]
    )

    if df.empty:
        return resumo

    indice_maior = df[
        "ndvi_medio"
    ].idxmax()

    linha_maior = df.loc[
        indice_maior
    ]

    data_inicial = df["data"].min()
    data_final = df["data"].max()

    resumo["total_observacoes"] = len(df)
    resumo["total_safras"] = int(
        df["safra"].nunique()
    )
    resumo["ndvi_medio"] = float(
        df["ndvi_medio"].mean()
    )
    resumo["maior_ndvi"] = float(
        linha_maior["ndvi_medio"]
    )
    resumo["data_maior_ndvi"] = (
        linha_maior["data"]
        .strftime("%d/%m/%Y")
    )
    resumo["periodo"] = (
        f"{data_inicial.strftime('%d/%m/%Y')} "
        f"a {data_final.strftime('%d/%m/%Y')}"
    )

    return resumo


def exibir_cards_serie(
    resumo: dict,
) -> None:
    """
    Exibe os cards de resumo da série selecionada.
    """

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        exibir_card_metrica(
            titulo="Observações",
            valor=resumo[
                "total_observacoes"
            ],
            descricao=(
                "Imagens disponíveis no "
                "período selecionado"
            ),
        )

    with col2:
        exibir_card_metrica(
            titulo="Safras selecionadas",
            valor=resumo[
                "total_safras"
            ],
            descricao=(
                "Ciclos agrícolas exibidos"
            ),
        )

    with col3:
        exibir_card_metrica(
            titulo="NDVI médio",
            valor=resumo[
                "ndvi_medio"
            ],
            descricao=(
                "Média das observações filtradas"
            ),
        )

    with col4:
        exibir_card_metrica(
            titulo="Maior NDVI",
            valor=resumo[
                "maior_ndvi"
            ],
            destaque=resumo[
                "data_maior_ndvi"
            ],
            descricao=(
                "Maior valor médio observado"
            ),
        )


def exibir_cards_picos(
    df_serie: pd.DataFrame,
) -> None:
    """
    Exibe um card com o pico de cada safra selecionada.
    """

    df_picos = identificar_picos_serie(
        df_serie
    )

    if df_picos.empty:
        return

    quantidade_colunas = min(
        len(df_picos),
        3,
    )

    for inicio in range(
        0,
        len(df_picos),
        quantidade_colunas,
    ):
        grupo = df_picos.iloc[
            inicio:
            inicio + quantidade_colunas
        ]

        colunas = st.columns(
            quantidade_colunas
        )

        for posicao, (
            _,
            linha,
        ) in enumerate(
            grupo.iterrows()
        ):
            data = pd.to_datetime(
                linha["data"],
                errors="coerce",
            )

            data_formatada = (
                data.strftime("%d/%m/%Y")
                if pd.notna(data)
                else "Não disponível"
            )

            with colunas[posicao]:
                exibir_card_metrica(
                    titulo=(
                        f"Pico {linha['safra']}"
                    ),
                    valor=float(
                        linha["ndvi_medio"]
                    ),
                    destaque=data_formatada,
                    descricao=(
                        "Maior NDVI médio dentro "
                        "do período filtrado"
                    ),
                )


def main() -> None:
    """
    Exibe a página de séries temporais.
    """

    configurar_pagina_streamlit(
        titulo="Séries Temporais",
        icone="📈",
    )

    aplicar_estilo_dashboard()

    dados = carregar_datasets()

    df_serie = dados.get(
        "serie_ndvi",
        pd.DataFrame(),
    )

    exibir_cabecalho_principal(
        titulo="Séries Temporais",
        subtitulo=(
            "Evolução do NDVI médio "
            "ao longo das safras"
        ),
        descricao=(
            "Compare o comportamento temporal da vegetação, "
            "identifique os picos de vigor e observe as "
            "diferenças entre ciclos agrícolas."
        ),
    )

    if df_serie.empty:
        st.error(
            "O arquivo serie_ndvi.csv não foi encontrado "
            "ou não possui dados."
        )
        return

    st.sidebar.markdown(
        "## Filtros"
    )

    safras_selecionadas = filtro_safra(
        df=df_serie,
        texto="Safras exibidas",
        chave="filtro_series_safras",
    )

    df_safras = aplicar_filtro_safra(
        df=df_serie,
        safras_selecionadas=(
            safras_selecionadas
        ),
    )

    data_inicial, data_final = (
        filtro_intervalo_datas(
            df=df_safras,
            coluna_data="data",
            texto="Período analisado",
            chave="filtro_series_periodo",
        )
    )

    destacar_picos = st.sidebar.checkbox(
        "Destacar picos de NDVI",
        value=True,
    )

    df_filtrado = aplicar_filtro_periodo(
        df=df_safras,
        data_inicial=data_inicial,
        data_final=data_final,
        coluna_data="data",
    )

    if df_filtrado.empty:
        st.warning(
            "Nenhuma observação foi encontrada "
            "para os filtros selecionados."
        )
        return

    resumo = obter_resumo_serie(
        df_filtrado
    )

    exibir_titulo_secao(
        titulo="Resumo da seleção",
        descricao=resumo["periodo"],
    )

    exibir_cards_serie(
        resumo
    )

    exibir_titulo_secao(
        titulo="Evolução temporal",
        descricao=(
            "O gráfico apresenta o NDVI médio de cada "
            "aquisição ao longo do tempo."
        ),
    )

    grafico_serie_ndvi(
        df=df_filtrado,
        destacar_picos=destacar_picos,
    )

    exibir_titulo_secao(
        titulo="Picos por safra",
        descricao=(
            "Maior NDVI médio de cada ciclo "
            "dentro do intervalo selecionado."
        ),
    )

    exibir_cards_picos(
        df_filtrado
    )

    exibir_titulo_secao(
        titulo="Comparação relativa dos ciclos",
        descricao=(
            "As safras são alinhadas pela ordem das "
            "observações para facilitar a comparação "
            "entre ciclos de anos diferentes."
        ),
    )

    grafico_ndvi_normalizado_ciclo(
        df_filtrado
    )

    exibir_titulo_secao(
        titulo="Dados detalhados",
        descricao=(
            "Valores que compõem a série temporal selecionada."
        ),
    )

    with st.expander(
        "Exibir tabela completa da série temporal"
    ):
        df_exibicao = preparar_tabela_serie(
            df_filtrado
        )

        st.dataframe(
            df_exibicao,
            use_container_width=True,
            hide_index=True,
        )

    exibir_rodape()


if __name__ == "__main__":
    main()