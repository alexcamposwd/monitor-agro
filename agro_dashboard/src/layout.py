"""
layout.py

Componentes visuais reutilizáveis do Agro Dashboard.

Responsável por:
- renderização segura de HTML;
- cabeçalhos;
- títulos de seção;
- cards;
- métricas;
- avisos;
- status dos dados;
- rodapé.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

from html import escape
from textwrap import dedent
from typing import Optional

import pandas as pd
import streamlit as st


# ============================================================
# RENDERIZAÇÃO HTML
# ============================================================

def limpar_html(conteudo_html: str) -> str:
    """
    Normaliza uma string HTML.

    Além de remover a indentação comum, elimina linhas vazias
    entre as tags para impedir que o Markdown encerre o bloco HTML.
    """

    conteudo = dedent(conteudo_html).strip()

    linhas = [
        linha.strip()
        for linha in conteudo.splitlines()
        if linha.strip()
    ]

    return "".join(linhas)


def renderizar_html(conteudo_html: str) -> None:
    """
    Renderiza HTML no Streamlit.

    Usa st.html quando disponível. Para versões antigas do Streamlit,
    utiliza st.markdown com o HTML convertido para uma única linha.
    """

    html_limpo = limpar_html(conteudo_html)

    if hasattr(st, "html"):
        st.html(html_limpo)
        return

    st.markdown(
        html_limpo,
        unsafe_allow_html=True,
    )


# ============================================================
# FORMATAÇÃO
# ============================================================

def formatar_valor_metrica(valor) -> str:
    """
    Formata valores usados nos cards.
    """

    if valor is None:
        return "Não disponível"

    if isinstance(valor, bool):
        return "Sim" if valor else "Não"

    if isinstance(valor, float):
        return f"{valor:.4f}"

    if isinstance(valor, int):
        return f"{valor:,}".replace(",", ".")

    return str(valor)


# ============================================================
# CABEÇALHO PRINCIPAL
# ============================================================

def exibir_cabecalho_principal(
    titulo: str,
    subtitulo: str,
    descricao: Optional[str] = None,
) -> None:
    """
    Exibe o cabeçalho principal da página.
    """

    titulo_seguro = escape(str(titulo))
    subtitulo_seguro = escape(str(subtitulo))

    descricao_html = ""

    if descricao:
        descricao_segura = escape(str(descricao))

        descricao_html = (
            '<p class="cabecalho-descricao">'
            f"{descricao_segura}"
            "</p>"
        )

    html = (
        '<section class="cabecalho-principal">'
        '<div class="cabecalho-etiqueta">'
        "MONITOR AGRO"
        "</div>"
        f"<h1>{titulo_seguro}</h1>"
        f"<h2>{subtitulo_seguro}</h2>"
        f"{descricao_html}"
        "</section>"
    )

    renderizar_html(html)


# ============================================================
# TÍTULOS DE SEÇÃO
# ============================================================

def exibir_titulo_secao(
    titulo: str,
    descricao: Optional[str] = None,
) -> None:
    """
    Exibe título padronizado de seção.
    """

    titulo_seguro = escape(str(titulo))
    descricao_html = ""

    if descricao:
        descricao_segura = escape(str(descricao))

        descricao_html = (
            '<p class="secao-descricao">'
            f"{descricao_segura}"
            "</p>"
        )

    html = (
        '<div class="titulo-secao">'
        f"<h3>{titulo_seguro}</h3>"
        f"{descricao_html}"
        "</div>"
    )

    renderizar_html(html)


# ============================================================
# CARDS DE MÉTRICAS
# ============================================================

def criar_card_html(
    titulo: str,
    valor: str,
    descricao: str = "",
    destaque: str = "",
) -> str:
    """
    Cria o HTML de um card de métrica.
    """

    titulo_seguro = escape(str(titulo))
    valor_seguro = escape(str(valor))

    destaque_html = ""

    if destaque:
        destaque_seguro = escape(str(destaque))

        destaque_html = (
            '<span class="card-destaque">'
            f"{destaque_seguro}"
            "</span>"
        )

    descricao_html = ""

    if descricao:
        descricao_segura = escape(str(descricao))

        descricao_html = (
            '<p class="card-descricao">'
            f"{descricao_segura}"
            "</p>"
        )

    return (
        '<div class="card-metrica">'
        f'<div class="card-titulo">{titulo_seguro}</div>'
        f'<div class="card-valor">{valor_seguro}</div>'
        f"{destaque_html}"
        f"{descricao_html}"
        "</div>"
    )


def exibir_card_metrica(
    titulo: str,
    valor,
    descricao: str = "",
    destaque: str = "",
) -> None:
    """
    Exibe um card visual de métrica.
    """

    valor_formatado = formatar_valor_metrica(valor)

    html = criar_card_html(
        titulo=titulo,
        valor=valor_formatado,
        descricao=descricao,
        destaque=destaque,
    )

    renderizar_html(html)


def exibir_cards_resumo(
    total_imagens: int,
    total_safras: int,
    ndvi_medio: float,
    melhor_safra: str,
    ultima_data: str,
    qualidade_media: Optional[float] = None,
) -> None:
    """
    Exibe os seis principais cards da página inicial.
    """

    linha_1 = st.columns(3)

    with linha_1[0]:
        exibir_card_metrica(
            titulo="Imagens processadas",
            valor=total_imagens,
            descricao="Aquisições disponíveis para análise.",
        )

    with linha_1[1]:
        exibir_card_metrica(
            titulo="Safras analisadas",
            valor=total_safras,
            descricao="Períodos agrícolas consolidados.",
        )

    with linha_1[2]:
        exibir_card_metrica(
            titulo="NDVI médio geral",
            valor=ndvi_medio,
            descricao="Média dos períodos avaliados.",
        )

    linha_2 = st.columns(3)

    with linha_2[0]:
        exibir_card_metrica(
            titulo="Melhor safra",
            valor=melhor_safra,
            descricao="Safra com maior NDVI médio.",
        )

    with linha_2[1]:
        exibir_card_metrica(
            titulo="Última observação",
            valor=ultima_data,
            descricao="Data mais recente disponível.",
        )

    with linha_2[2]:
        valor_qualidade = (
            qualidade_media
            if qualidade_media is not None
            else "Não avaliável"
        )

        exibir_card_metrica(
            titulo="Qualidade média",
            valor=valor_qualidade,
            descricao="Indicador de qualidade das imagens.",
        )


# ============================================================
# CARDS DE CONTEÚDO
# ============================================================

def exibir_card_texto(
    titulo: str,
    texto: str,
) -> None:
    """
    Exibe um card com conteúdo textual.
    """

    titulo_seguro = escape(str(titulo))
    texto_seguro = escape(str(texto))

    html = (
        '<div class="card-conteudo">'
        f"<h4>{titulo_seguro}</h4>"
        f"<p>{texto_seguro}</p>"
        "</div>"
    )

    renderizar_html(html)


# ============================================================
# STATUS DOS DATASETS
# ============================================================

def exibir_status_dados(
    dados: dict,
) -> None:
    """
    Exibe o status de carregamento dos datasets.
    """

    total_datasets = len(dados)

    datasets_carregados = sum(
        1
        for dataframe in dados.values()
        if isinstance(dataframe, pd.DataFrame)
        and not dataframe.empty
    )

    percentual = (
        datasets_carregados / total_datasets
        if total_datasets > 0
        else 0
    )

    st.progress(
        percentual,
        text=(
            f"{datasets_carregados} de "
            f"{total_datasets} datasets carregados"
        ),
    )


# ============================================================
# AVISOS
# ============================================================

def exibir_aviso_limitacao(
    titulo: str,
    mensagem: str,
) -> None:
    """
    Exibe aviso visual de limitação conhecida.
    """

    titulo_seguro = escape(str(titulo))
    mensagem_segura = escape(str(mensagem))

    html = (
        '<div class="card-aviso">'
        f"<strong>{titulo_seguro}</strong>"
        f"<p>{mensagem_segura}</p>"
        "</div>"
    )

    renderizar_html(html)


# ============================================================
# ELEMENTOS AUXILIARES
# ============================================================

def exibir_linha_divisoria() -> None:
    """
    Exibe uma linha divisória.
    """

    st.markdown("---")


def exibir_mensagem_sem_dados(
    nome_arquivo: str,
) -> None:
    """
    Exibe mensagem padrão para dados ausentes.
    """

    st.warning(
        f"Arquivo não encontrado ou vazio: {nome_arquivo}"
    )


# ============================================================
# RODAPÉ
# ============================================================

def exibir_rodape() -> None:
    """
    Exibe o rodapé padrão do Dashboard.
    """

    html = (
        '<div class="rodape-dashboard">'
        "<strong>Monitor Agro</strong><br>"
        "Ciência de Dados, Sensoriamento Remoto "
        "e Agricultura Digital"
        "</div>"
    )

    renderizar_html(html)