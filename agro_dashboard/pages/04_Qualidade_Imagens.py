"""
04_Qualidade_Imagens.py

Página de validade estrutural e disponibilidade de avaliação
atmosférica das imagens Sentinel-2.

A página não apresenta percentuais de nuvens ou scores de qualidade
quando o arquivo SCL não permite uma avaliação confiável.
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

from agro_dashboard.src.layout import (
    exibir_aviso_limitacao,
    exibir_cabecalho_principal,
    exibir_card_metrica,
    exibir_rodape,
    exibir_titulo_secao,
)

from agro_dashboard.src.leitura import (
    carregar_datasets,
)

from agro_dashboard.src.qualidade import (
    calcular_resumo_qualidade,
    grafico_avaliacao_atmosferica_por_safra,
    grafico_formatos_scl,
    grafico_validade_estrutural_por_safra,
    preparar_dados_qualidade,
    preparar_resumo_safras_exibicao,
    preparar_tabela_qualidade,
)


def formatar_percentual(
    valor,
) -> str:
    """
    Formata percentuais.
    """

    if valor is None:
        return "Não avaliável"

    return f"{float(valor):.2f}%"


def exibir_cards_qualidade(
    resumo: dict,
) -> None:
    """
    Exibe os cards corretos de qualidade.
    """

    linha_1 = st.columns(3)

    with linha_1[0]:
        exibir_card_metrica(
            titulo="Imagens auditadas",
            valor=resumo["total_imagens"],
            descricao=(
                "Total de aquisições incluídas "
                "na auditoria"
            ),
        )

    with linha_1[1]:
        exibir_card_metrica(
            titulo="Estruturalmente válidas",
            valor=(
                resumo[
                    "validas_estruturalmente"
                ]
            ),
            destaque=formatar_percentual(
                resumo[
                    "percentual_validade_estrutural"
                ]
            ),
            descricao=(
                "Aquisições completas e disponíveis "
                "para o processamento"
            ),
        )

    with linha_1[2]:
        exibir_card_metrica(
            titulo="Estruturalmente inválidas",
            valor=(
                resumo[
                    "invalidas_estruturalmente"
                ]
            ),
            descricao=(
                "Aquisições incompletas ou "
                "com arquivos ausentes"
            ),
        )

    linha_2 = st.columns(3)

    with linha_2[0]:
        exibir_card_metrica(
            titulo="Atmosfera avaliável",
            valor=(
                resumo[
                    "atmosfericamente_avaliaveis"
                ]
            ),
            destaque=formatar_percentual(
                resumo[
                    "percentual_avaliavel"
                ]
            ),
            descricao=(
                "Imagens com SCL categórico oficial"
            ),
        )

    with linha_2[1]:
        exibir_card_metrica(
            titulo="Atmosfera não avaliada",
            valor=(
                resumo[
                    "atmosfericamente_nao_avaliadas"
                ]
            ),
            descricao=(
                "Imagens sem SCL oficial compatível"
            ),
        )

    with linha_2[2]:
        exibir_card_metrica(
            titulo="SCL normalizados",
            valor=resumo["scl_normalizados"],
            destaque=(
                f'{resumo["total_safras"]} safras'
            ),
            descricao=(
                "Arquivos identificados com valores "
                "decimais entre 0 e 1"
            ),
        )


def main() -> None:
    """
    Exibe a página de qualidade.
    """

    configurar_pagina_streamlit(
        titulo="Qualidade das Imagens",
        icone="🛰️",
    )

    aplicar_estilo_dashboard()

    dados = carregar_datasets()

    df_qualidade = dados.get(
        "qualidade_imagens",
        pd.DataFrame(),
    )

    exibir_cabecalho_principal(
        titulo="Qualidade das Imagens",
        subtitulo=(
            "Validade estrutural e auditoria do SCL"
        ),
        descricao=(
            "Acompanhe a consistência das aquisições e "
            "a disponibilidade de informações para uma "
            "avaliação atmosférica confiável."
        ),
    )

    if df_qualidade.empty:
        st.error(
            "O arquivo qualidade_imagens.csv não foi encontrado "
            "ou está vazio."
        )

        st.code(
            "python -m geodata_pipeline.gerar_qualidade",
            language="powershell",
        )

        return

    df_qualidade = preparar_dados_qualidade(
        df_qualidade
    )

    st.sidebar.markdown(
        "## Filtros"
    )

    safras_selecionadas = filtro_safra(
        df=df_qualidade,
        texto="Safras exibidas",
        chave="qualidade_filtro_safras",
    )

    df_filtrado = aplicar_filtro_safra(
        df=df_qualidade,
        safras_selecionadas=(
            safras_selecionadas
        ),
    )

    if df_filtrado.empty:
        st.warning(
            "Nenhuma imagem foi encontrada "
            "para as safras selecionadas."
        )
        return

    apenas_validas = st.sidebar.checkbox(
        "Somente estruturalmente válidas",
        value=False,
    )

    if (
        apenas_validas
        and "imagem_estruturalmente_valida"
        in df_filtrado.columns
    ):
        df_filtrado = df_filtrado[
            df_filtrado[
                "imagem_estruturalmente_valida"
            ]
        ].copy()

    resumo = calcular_resumo_qualidade(
        df_filtrado
    )

    exibir_titulo_secao(
        titulo="Resumo da auditoria",
        descricao=(
            "Separação entre validade estrutural "
            "e avaliação atmosférica."
        ),
    )

    exibir_cards_qualidade(
        resumo
    )

    exibir_titulo_secao(
        titulo="Validade estrutural",
        descricao=(
            "Verificação da presença e consistência "
            "dos arquivos necessários ao pipeline."
        ),
    )

    grafico_validade_estrutural_por_safra(
        df_filtrado
    )

    coluna_1, coluna_2 = st.columns(2)

    with coluna_1:
        grafico_avaliacao_atmosferica_por_safra(
            df_filtrado
        )

    with coluna_2:
        grafico_formatos_scl(
            df_filtrado
        )

    exibir_aviso_limitacao(
        titulo="Qualidade atmosférica não avaliada",
        mensagem=(
            "A auditoria identificou que nenhum dos 132 arquivos "
            "SCL apresenta classes categóricas oficiais do "
            "Sentinel-2. Os arquivos possuem valores normalizados "
            "e não permitem calcular percentuais confiáveis de "
            "nuvens, sombras ou pixels atmosféricos inválidos. "
            "As imagens permanecem estruturalmente utilizáveis, "
            "mas a qualidade atmosférica deve ser tratada como "
            "não avaliada até que o SCL Raw oficial seja obtido."
        ),
    )

    exibir_titulo_secao(
        titulo="Resumo por safra",
        descricao=(
            "Consolidação da validade estrutural "
            "e do formato dos arquivos SCL."
        ),
    )

    with st.expander(
        "Exibir resumo por safra"
    ):
        df_resumo = (
            preparar_resumo_safras_exibicao(
                df_filtrado
            )
        )

        st.dataframe(
            df_resumo,
            use_container_width=True,
            hide_index=True,
        )

    exibir_titulo_secao(
        titulo="Auditoria individual",
        descricao=(
            "Resultado detalhado para cada aquisição."
        ),
    )

    with st.expander(
        "Exibir tabela completa da auditoria"
    ):
        df_tabela = preparar_tabela_qualidade(
            df_filtrado
        )

        st.dataframe(
            df_tabela,
            use_container_width=True,
            hide_index=True,
        )

    exibir_rodape()


if __name__ == "__main__":
    main()