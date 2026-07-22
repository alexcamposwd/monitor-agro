"""
02_Mapas_NDVI.py

Página profissional de mapas NDVI do Monitor Agro.

Apresenta:
- filtro por safra;
- filtro por data;
- mapa NDVI;
- cards de estatísticas;
- legenda interpretativa;
- histograma;
- metadados técnicos em seção recolhível.
"""

import pandas as pd
import streamlit as st

from agro_dashboard.src.estilo import (
    aplicar_estilo_dashboard,
    configurar_pagina_streamlit,
)

from agro_dashboard.src.layout import (
    exibir_cabecalho_principal,
    exibir_card_metrica,
    exibir_rodape,
    exibir_titulo_secao,
)

from agro_dashboard.src.mapas import (
    calcular_estatisticas_ndvi_mapa,
    classificar_ndvi_medio,
    criar_catalogo_ndvi,
    exibir_histograma_ndvi,
    exibir_legenda_ndvi,
    exibir_mapa_ndvi,
    ler_ndvi_geotiff,
    obter_datas_safra,
    obter_safras_catalogo,
    preparar_metadados_exibicao,
    selecionar_mapa_por_data,
)


SAFRAS_PROJETO = [
    "2020_21",
    "2021_22",
    "2022_23",
    "2023_24",
    "2024_25",
    "2025_26",
]


def exibir_cards_mapa(
    estatisticas: dict,
) -> None:
    """
    Exibe os principais indicadores do mapa selecionado.
    """

    classificacao = classificar_ndvi_medio(
        estatisticas["media"]
    )

    linha_1 = st.columns(3)

    with linha_1[0]:
        exibir_card_metrica(
            titulo="NDVI médio",
            valor=estatisticas["media"],
            destaque=classificacao,
            descricao=(
                "Valor médio de vigor da área "
                "na data selecionada"
            ),
        )

    with linha_1[1]:
        exibir_card_metrica(
            titulo="NDVI mediano",
            valor=estatisticas["mediana"],
            descricao=(
                "Valor central da distribuição espacial"
            ),
        )

    with linha_1[2]:
        exibir_card_metrica(
            titulo="Desvio padrão",
            valor=estatisticas["desvio"],
            descricao=(
                "Variabilidade espacial do índice"
            ),
        )

    linha_2 = st.columns(3)

    with linha_2[0]:
        exibir_card_metrica(
            titulo="NDVI mínimo",
            valor=estatisticas["minimo"],
            descricao=(
                "Menor valor válido da imagem"
            ),
        )

    with linha_2[1]:
        exibir_card_metrica(
            titulo="NDVI máximo",
            valor=estatisticas["maximo"],
            descricao=(
                "Maior valor válido da imagem"
            ),
        )

    with linha_2[2]:
        percentual = (
            f'{estatisticas["percentual_vegetacao"]:.2f}%'
            if estatisticas[
                "percentual_vegetacao"
            ] is not None
            else "Não disponível"
        )

        exibir_card_metrica(
            titulo="Cobertura com vegetação",
            valor=percentual,
            destaque=(
                f'{estatisticas["pixels_validos"]:,}'
                .replace(",", ".")
                + " pixels válidos"
            ),
            descricao=(
                "Pixels com NDVI igual ou superior a 0,35"
            ),
        )


def formatar_data_catalogo(
    data_texto: str,
) -> str:
    """
    Converte data do catálogo para apresentação.
    """

    data = pd.to_datetime(
        data_texto,
        format="%d/%m/%Y",
        errors="coerce",
    )

    if pd.isna(data):
        return str(data_texto)

    return data.strftime(
        "%d/%m/%Y"
    )


def main() -> None:
    """
    Exibe a página de mapas NDVI.
    """

    configurar_pagina_streamlit(
        titulo="Mapas NDVI",
        icone="🗺️",
    )

    aplicar_estilo_dashboard()

    exibir_cabecalho_principal(
        titulo="Mapas NDVI",
        subtitulo=(
            "Distribuição espacial do vigor vegetativo"
        ),
        descricao=(
            "Selecione uma safra e uma data para visualizar "
            "o mapa NDVI da fazenda, suas estatísticas "
            "descritivas e a distribuição dos valores."
        ),
    )

    df_catalogo = criar_catalogo_ndvi(
        SAFRAS_PROJETO
    )

    if df_catalogo.empty:
        st.error(
            "Nenhum mapa NDVI foi encontrado nas pastas "
            "de dados processados."
        )
        return

    safras_disponiveis = obter_safras_catalogo(
        df_catalogo
    )

    if not safras_disponiveis:
        st.error(
            "O catálogo NDVI não possui safras disponíveis."
        )
        return

    st.sidebar.markdown(
        "## Filtros do mapa"
    )

    safra_selecionada = st.sidebar.selectbox(
        label="Safra",
        options=safras_disponiveis,
        key="mapa_filtro_safra",
    )

    datas_disponiveis = obter_datas_safra(
        df_catalogo=df_catalogo,
        safra=safra_selecionada,
    )

    if not datas_disponiveis:
        st.warning(
            "Não existem datas disponíveis para a safra selecionada."
        )
        return

    data_selecionada = st.sidebar.selectbox(
        label="Data da aquisição",
        options=datas_disponiveis,
        format_func=formatar_data_catalogo,
        key="mapa_filtro_data",
    )

    st.sidebar.selectbox(
        label="Índice espectral",
        options=["NDVI"],
        disabled=True,
        key="mapa_filtro_indice",
    )

    caminho_mapa = selecionar_mapa_por_data(
        df_catalogo=df_catalogo,
        safra=safra_selecionada,
        data_texto=data_selecionada,
    )

    if caminho_mapa is None:
        st.warning(
            "O arquivo correspondente à seleção "
            "não foi encontrado."
        )
        return

    ndvi, _ = ler_ndvi_geotiff(
        caminho_mapa
    )

    estatisticas = calcular_estatisticas_ndvi_mapa(
        ndvi
    )

    if estatisticas["pixels_validos"] == 0:
        st.warning(
            "O mapa selecionado não possui pixels NDVI válidos."
        )
        return

    exibir_titulo_secao(
        titulo="Resumo da aquisição",
        descricao=(
            f"Safra {safra_selecionada} — "
            f"{data_selecionada}"
        ),
    )

    exibir_cards_mapa(
        estatisticas
    )

    coluna_mapa, coluna_legenda = st.columns(
        [3.2, 1]
    )

    with coluna_mapa:
        exibir_titulo_secao(
            titulo="Mapa de vigor vegetativo",
            descricao=(
                "Distribuição espacial dos valores NDVI "
                "dentro da área processada."
            ),
        )

        exibir_mapa_ndvi(
            caminho_ndvi=caminho_mapa,
            titulo=(
                f"NDVI — Safra {safra_selecionada} "
                f"— {data_selecionada}"
            ),
        )

    with coluna_legenda:
        exibir_titulo_secao(
            titulo="Interpretação",
            descricao=(
                "Faixas utilizadas na visualização."
            ),
        )

        exibir_legenda_ndvi()

    exibir_titulo_secao(
        titulo="Distribuição dos valores",
        descricao=(
            "Frequência dos pixels em cada faixa do índice."
        ),
    )

    exibir_histograma_ndvi(
        caminho_mapa
    )

    exibir_titulo_secao(
        titulo="Informações técnicas",
        descricao=(
            "Metadados do GeoTIFF selecionado."
        ),
    )

    with st.expander(
        "Exibir metadados do arquivo"
    ):
        df_metadados = preparar_metadados_exibicao(
            caminho_mapa
        )

        st.dataframe(
            df_metadados,
            use_container_width=True,
            hide_index=True,
        )

    exibir_rodape()


if __name__ == "__main__":
    main()