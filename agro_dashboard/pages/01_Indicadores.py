"""
01_Indicadores.py

Página profissional de indicadores agrícolas do Monitor Agro.

Apresenta:
- cards de desempenho;
- comparação entre safras;
- pico e menor NDVI;
- amplitude vegetativa;
- classificação das safras;
- tabela detalhada em seção recolhível.
"""

import pandas as pd
import streamlit as st

from agro_dashboard.src.estilo import (
    aplicar_estilo_dashboard,
    configurar_pagina_streamlit,
)

from agro_dashboard.src.filtros import (
    aplicar_filtro_safra,
    filtro_safra,
)

from agro_dashboard.src.graficos import (
    grafico_amplitude_ndvi,
    grafico_ndvi_medio_indicadores,
    grafico_pico_e_minimo_ndvi,
)

from agro_dashboard.src.indicadores import (
    gerar_resumo_indicadores,
    preparar_indicadores_para_exibicao,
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


def exibir_cards_indicadores(
    resumo: dict,
) -> None:
    """
    Exibe os principais indicadores da página.
    """

    melhor_safra = resumo[
        "melhor_safra"
    ]

    pior_safra = resumo[
        "pior_safra"
    ]

    maior_pico = resumo[
        "maior_pico"
    ]

    maior_amplitude = resumo[
        "maior_amplitude"
    ]

    linha_1 = st.columns(3)

    with linha_1[0]:
        exibir_card_metrica(
            titulo="Safras analisadas",
            valor=resumo["total_safras"],
            descricao=(
                "Total de períodos agrícolas "
                "considerados no painel"
            ),
        )

    with linha_1[1]:
        exibir_card_metrica(
            titulo="NDVI médio geral",
            valor=resumo[
                "ndvi_medio_geral"
            ],
            descricao=(
                "Média dos valores consolidados "
                "por safra"
            ),
        )

    with linha_1[2]:
        exibir_card_metrica(
            titulo="Melhor safra",
            valor=melhor_safra["safra"],
            destaque=(
                f"NDVI {melhor_safra['ndvi_medio']:.4f}"
                if melhor_safra[
                    "ndvi_medio"
                ] is not None
                else ""
            ),
            descricao=(
                "Safra com maior NDVI médio"
            ),
        )

    linha_2 = st.columns(3)

    with linha_2[0]:
        exibir_card_metrica(
            titulo="Menor NDVI médio",
            valor=pior_safra["safra"],
            destaque=(
                f"NDVI {pior_safra['ndvi_medio']:.4f}"
                if pior_safra[
                    "ndvi_medio"
                ] is not None
                else ""
            ),
            descricao=(
                "Safra com menor média do índice"
            ),
        )

    with linha_2[1]:
        exibir_card_metrica(
            titulo="Maior pico vegetativo",
            valor=maior_pico["valor"],
            destaque=maior_pico["safra"],
            descricao=(
                f"Observado em {maior_pico['data']}"
            ),
        )

    with linha_2[2]:
        exibir_card_metrica(
            titulo="Maior amplitude",
            valor=maior_amplitude[
                "amplitude"
            ],
            destaque=maior_amplitude[
                "safra"
            ],
            descricao=(
                "Maior diferença entre o menor "
                "e o maior NDVI da safra"
            ),
        )


def exibir_resumo_classificacoes(
    df_indicadores: pd.DataFrame,
) -> None:
    """
    Exibe a distribuição das classificações das safras.
    """

    if df_indicadores.empty:
        return

    coluna_classificacao = None

    if (
        "classificacao_safra"
        in df_indicadores.columns
    ):
        coluna_classificacao = (
            "classificacao_safra"
        )

    elif (
        "classificacao_vigor"
        in df_indicadores.columns
    ):
        coluna_classificacao = (
            "classificacao_vigor"
        )

    if coluna_classificacao is None:
        return

    contagem = (
        df_indicadores[
            coluna_classificacao
        ]
        .fillna("Não classificada")
        .value_counts()
    )

    colunas = st.columns(
        len(contagem)
    )

    for indice, (
        classificacao,
        quantidade,
    ) in enumerate(contagem.items()):
        nome_formatado = str(
            classificacao
        ).replace(
            "_",
            " ",
        ).title()

        with colunas[indice]:
            exibir_card_metrica(
                titulo=nome_formatado,
                valor=int(quantidade),
                descricao=(
                    "Quantidade de safras "
                    "nesta classificação"
                ),
            )


def main() -> None:
    """
    Exibe a página de indicadores.
    """

    configurar_pagina_streamlit(
        titulo="Indicadores Agrícolas",
        icone="📊",
    )

    aplicar_estilo_dashboard()

    dados = carregar_datasets()

    df_indicadores = dados.get(
        "indicadores_agricolas",
        pd.DataFrame(),
    )

    exibir_cabecalho_principal(
        titulo="Indicadores Agrícolas",
        subtitulo=(
            "Comparação de desempenho "
            "entre as safras"
        ),
        descricao=(
            "Visualização dos principais indicadores "
            "temporais derivados do NDVI médio, incluindo "
            "pico vegetativo, amplitude e classificação "
            "de vigor."
        ),
    )

    if df_indicadores.empty:
        st.error(
            "O arquivo indicadores_agricolas.csv "
            "não foi encontrado ou está vazio."
        )
        return

    st.sidebar.markdown(
        "## Filtros"
    )

    safras_selecionadas = filtro_safra(
        df=df_indicadores,
        texto="Safras exibidas",
    )

    df_filtrado = aplicar_filtro_safra(
        df=df_indicadores,
        safras_selecionadas=(
            safras_selecionadas
        ),
    )

    resumo = gerar_resumo_indicadores(
        df_filtrado
    )

    exibir_titulo_secao(
        titulo="Resumo dos indicadores",
        descricao=(
            "Principais resultados do conjunto "
            "de safras selecionado."
        ),
    )

    exibir_cards_indicadores(
        resumo
    )

    exibir_titulo_secao(
        titulo="Classificação das safras",
        descricao=(
            "Distribuição das classificações "
            "de vigor e desempenho."
        ),
    )

    exibir_resumo_classificacoes(
        df_filtrado
    )

    exibir_titulo_secao(
        titulo="Vigor médio",
        descricao=(
            "Comparação do NDVI médio "
            "consolidado por safra."
        ),
    )

    grafico_ndvi_medio_indicadores(
        df_filtrado
    )

    coluna_1, coluna_2 = st.columns(2)

    with coluna_1:
        grafico_pico_e_minimo_ndvi(
            df_filtrado
        )

    with coluna_2:
        grafico_amplitude_ndvi(
            df_filtrado
        )

    exibir_titulo_secao(
        titulo="Dados detalhados",
        descricao=(
            "Consulte os valores utilizados "
            "para compor os indicadores."
        ),
    )

    with st.expander(
        "Exibir tabela completa de indicadores"
    ):
        df_exibicao = (
            preparar_indicadores_para_exibicao(
                df_filtrado
            )
        )

        st.dataframe(
            df_exibicao,
            use_container_width=True,
            hide_index=True,
        )

    exibir_rodape()


if __name__ == "__main__":
    main()