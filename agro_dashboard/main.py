"""
main.py

Página inicial do Produto 3: Agro Dashboard.

Esta página apresenta:
- identidade do projeto;
- visão geral;
- principais métricas;
- resumo do pipeline;
- atalhos de navegação.
"""

from datetime import datetime

import pandas as pd
import streamlit as st

from agro_dashboard.src.estilo import (
    aplicar_estilo_dashboard,
    configurar_pagina_streamlit,
)

from agro_dashboard.src.layout import (
    exibir_aviso_limitacao,
    exibir_cabecalho_principal,
    exibir_cards_resumo,
    exibir_card_texto,
    exibir_rodape,
    exibir_status_dados,
    exibir_titulo_secao,
)

from agro_dashboard.src.leitura import carregar_datasets

from agro_dashboard.src.graficos import (
    grafico_ndvi_medio_por_safra,
)

from agro_dashboard.src.configuracoes import (
    ARQUIVO_GIF_NDVI_SAFRAS,
)


def obter_total_imagens(dados: dict) -> int:
    """
    Retorna o total de imagens processadas.
    """

    serie_ndvi = dados.get(
        "serie_ndvi",
        pd.DataFrame(),
    )

    if serie_ndvi.empty:
        return 0

    return len(serie_ndvi)


def obter_total_safras(dados: dict) -> int:
    """
    Retorna o total de safras analisadas.
    """

    resumo = dados.get(
        "resumo_fazenda",
        pd.DataFrame(),
    )

    if not resumo.empty:
        valor = resumo.iloc[0].get(
            "total_safras_analisadas"
        )

        if pd.notna(valor):
            return int(valor)

    serie_ndvi = dados.get(
        "serie_ndvi",
        pd.DataFrame(),
    )

    if (
        not serie_ndvi.empty
        and "safra" in serie_ndvi.columns
    ):
        return int(
            serie_ndvi["safra"].nunique()
        )

    return 0


def obter_ndvi_medio_geral(dados: dict) -> float:
    """
    Retorna o NDVI médio geral.
    """

    resumo = dados.get(
        "resumo_fazenda",
        pd.DataFrame(),
    )

    if not resumo.empty:
        valor = resumo.iloc[0].get(
            "ndvi_medio_geral"
        )

        if pd.notna(valor):
            return float(valor)

    serie_ndvi = dados.get(
        "serie_ndvi",
        pd.DataFrame(),
    )

    if (
        not serie_ndvi.empty
        and "ndvi_medio" in serie_ndvi.columns
    ):
        return float(
            serie_ndvi["ndvi_medio"].mean()
        )

    return 0.0


def obter_melhor_safra(dados: dict) -> str:
    """
    Retorna a safra com maior NDVI médio.
    """

    resumo = dados.get(
        "resumo_fazenda",
        pd.DataFrame(),
    )

    if not resumo.empty:
        valor = resumo.iloc[0].get(
            "melhor_safra"
        )

        if pd.notna(valor):
            return str(valor)

    comparacao = dados.get(
        "comparacao_safras",
        pd.DataFrame(),
    )

    if (
        not comparacao.empty
        and "ndvi_medio" in comparacao.columns
    ):
        linha = comparacao.loc[
            comparacao["ndvi_medio"].idxmax()
        ]

        return str(linha["safra"])

    return "Não disponível"


def obter_ultima_observacao(dados: dict) -> str:
    """
    Retorna a data mais recente da série NDVI.
    """

    serie_ndvi = dados.get(
        "serie_ndvi",
        pd.DataFrame(),
    )

    if (
        serie_ndvi.empty
        or "data" not in serie_ndvi.columns
    ):
        return "Não disponível"

    datas = pd.to_datetime(
        serie_ndvi["data"],
        errors="coerce",
    )

    datas = datas.dropna()

    if datas.empty:
        return "Não disponível"

    ultima_data = datas.max()

    return ultima_data.strftime(
        "%d/%m/%Y"
    )


def obter_qualidade_media(dados: dict):
    """
    Obtém a qualidade média, quando disponível.

    Nesta fase, o dataset de qualidade ainda será preparado.
    """

    qualidade = dados.get(
        "qualidade_imagens",
        pd.DataFrame(),
    )

    if qualidade.empty:
        return None

    colunas_possiveis = [
        "score_qualidade",
        "qualidade_media",
        "percentual_valido",
    ]

    for coluna in colunas_possiveis:
        if coluna in qualidade.columns:
            valores = pd.to_numeric(
                qualidade[coluna],
                errors="coerce",
            ).dropna()

            if not valores.empty:
                return round(
                    float(valores.mean()),
                    2,
                )

    return None


def exibir_visao_pipeline() -> None:
    """
    Exibe uma visão resumida dos três produtos.
    """

    col1, col2, col3 = st.columns(3)

    with col1:
        exibir_card_texto(
            titulo="1. GeoData Pipeline",
            texto=(
                "Prepara imagens Sentinel-2, realiza o recorte "
                "da fazenda, calcula índices espectrais e "
                "gera os dados processados."
            ),
        )

    with col2:
        exibir_card_texto(
            titulo="2. Agro Analytics",
            texto=(
                "Organiza as séries temporais, consolida "
                "estatísticas e produz indicadores agrícolas "
                "para cada safra."
            ),
        )

    with col3:
        exibir_card_texto(
            titulo="3. Agro Dashboard",
            texto=(
                "Apresenta os resultados em indicadores, "
                "gráficos interativos e mapas NDVI."
            ),
        )


def exibir_navegacao() -> None:
    """
    Exibe atalhos para as principais páginas.
    """

    col1, col2 = st.columns(2)

    with col1:
        st.page_link(
            "pages/01_Indicadores.py",
            label="Indicadores agrícolas",
            icon="📊",
        )

        st.page_link(
            "pages/02_Mapas_NDVI.py",
            label="Mapas NDVI",
            icon="🗺️",
        )

    with col2:
        st.page_link(
            "pages/03_Series_Temporais.py",
            label="Séries temporais",
            icon="📈",
        )

        st.page_link(
            "pages/04_Qualidade_Imagens.py",
            label="Qualidade das imagens",
            icon="🛰️",
        )


def exibir_animacao_ndvi() -> None:
    """
    Exibe a animação contínua com a evolução mensal do NDVI.

    O Dashboard apenas apresenta o GIF previamente gerado.
    """

    exibir_titulo_secao(
        titulo="Evolução mensal do NDVI",
        descricao=(
            "A animação percorre todas as safras em sequência, "
            "utilizando uma imagem representativa de cada mês."
        ),
    )

    if not ARQUIVO_GIF_NDVI_SAFRAS.exists():
        st.info(
            "A animação NDVI ainda não foi gerada."
        )

        st.code(
            "python -m geodata_pipeline.gerar_gif_ndvi",
            language="powershell",
        )

        return

    coluna_esquerda, coluna_centro, coluna_direita = st.columns(
        [1, 3.2, 1]
    )

    with coluna_centro:
        st.image(
            str(ARQUIVO_GIF_NDVI_SAFRAS),
            width=960,
        )


def main() -> None:
    """
    Exibe a página inicial profissional.
    """

    configurar_pagina_streamlit(
        titulo="Monitor Agro",
        icone="🌱",
    )

    aplicar_estilo_dashboard()

    dados = carregar_datasets()

    exibir_cabecalho_principal(
        titulo="Monitor Agro",
        subtitulo=(
            "Monitoramento temporal da vegetação "
            "com imagens Sentinel-2"
        ),
        descricao=(
            "Plataforma de Ciência de Dados aplicada ao "
            "Agronegócio, integrando processamento geoespacial, "
            "análises temporais e visualização interativa."
        ),
    )

    exibir_animacao_ndvi()

    total_imagens = obter_total_imagens(
        dados
    )

    total_safras = obter_total_safras(
        dados
    )

    ndvi_medio = obter_ndvi_medio_geral(
        dados
    )

    melhor_safra = obter_melhor_safra(
        dados
    )

    ultima_observacao = obter_ultima_observacao(
        dados
    )

    qualidade_media = obter_qualidade_media(
        dados
    )

    exibir_titulo_secao(
        titulo="Visão geral",
        descricao=(
            "Resumo dos principais resultados disponíveis "
            "para a área agrícola monitorada."
        ),
    )

    exibir_cards_resumo(
        total_imagens=total_imagens,
        total_safras=total_safras,
        ndvi_medio=ndvi_medio,
        melhor_safra=melhor_safra,
        ultima_data=ultima_observacao,
        qualidade_media=qualidade_media,
    )

    exibir_titulo_secao(
        titulo="Comparação entre safras",
        descricao=(
            "NDVI médio consolidado para cada período agrícola."
        ),
    )

    comparacao_safras = dados.get(
        "comparacao_safras",
        pd.DataFrame(),
    )

    grafico_ndvi_medio_por_safra(
        comparacao_safras
    )

    exibir_titulo_secao(
        titulo="Arquitetura do Monitor Agro",
        descricao=(
            "O projeto está dividido em três produtos "
            "independentes e integrados por arquivos."
        ),
    )

    exibir_visao_pipeline()

    exibir_titulo_secao(
        titulo="Navegação",
        descricao=(
            "Acesse os módulos analíticos do Dashboard."
        ),
    )

    exibir_navegacao()

    exibir_titulo_secao(
        titulo="Status dos dados",
        descricao=(
            "Verificação dos datasets carregados pelo Dashboard."
        ),
    )

    exibir_status_dados(
        dados
    )

    exibir_aviso_limitacao(
        titulo="Qualidade das imagens",
        mensagem=(
            "A página de qualidade será concluída após a "
            "consolidação do dataset de qualidade produzido "
            "pelo GeoData Pipeline."
        ),
    )

    exibir_rodape()


if __name__ == "__main__":
    main()
