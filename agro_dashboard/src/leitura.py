"""
leitura.py

Leitura dos datasets utilizados pelo Produto 3: Agro Dashboard.

O Dashboard consome:

- dados analíticos gerados pelo Agro Analytics;
- dados de qualidade gerados pelo GeoData Pipeline.

O Dashboard não processa imagens e não recalcula indicadores.
Ele apenas lê os arquivos já produzidos.
"""

from pathlib import Path

import pandas as pd

from agro_dashboard.src.configuracoes import (
    ARQUIVO_ANALISE_TEMPORAL,
    ARQUIVO_SERIE_NDVI,
    ARQUIVO_COMPARACAO_SAFRAS,
    ARQUIVO_INDICADORES_AGRICOLAS,
    ARQUIVO_RESUMO_FAZENDA,
    ARQUIVO_DATASET_DASHBOARD,
    ARQUIVO_ANOMALIAS,
    ARQUIVO_RASTREABILIDADE,
    ARQUIVO_QUALIDADE_IMAGENS,
)


def ler_csv(caminho: Path) -> pd.DataFrame:
    """
    Lê um arquivo CSV.

    Caso o arquivo não exista, não seja um arquivo válido
    ou esteja vazio, retorna um DataFrame vazio.
    """

    if not caminho.exists():
        print(f"[AVISO] Arquivo não encontrado: {caminho}")
        return pd.DataFrame()

    if not caminho.is_file():
        print(f"[AVISO] Caminho não é um arquivo: {caminho}")
        return pd.DataFrame()

    try:
        return pd.read_csv(
            caminho,
            encoding="utf-8-sig",
        )

    except pd.errors.EmptyDataError:
        print(f"[AVISO] Arquivo CSV vazio: {caminho}")
        return pd.DataFrame()

    except Exception as erro:
        print(f"[ERRO] Falha ao ler {caminho}: {erro}")
        return pd.DataFrame()


def converter_coluna_data(
    df: pd.DataFrame,
    coluna: str,
) -> pd.DataFrame:
    """
    Converte uma coluna para datetime, quando disponível.
    """

    if df.empty or coluna not in df.columns:
        return df

    df_convertido = df.copy()

    df_convertido[coluna] = pd.to_datetime(
        df_convertido[coluna],
        errors="coerce",
    )

    return df_convertido


def preparar_datas_datasets(dados: dict) -> dict:
    """
    Converte as colunas de data dos datasets carregados.
    """

    configuracao_datas = {
        "analise_temporal": ["data"],
        "serie_ndvi": ["data"],
        "indicadores_agricolas": [
            "data_pico_ndvi",
            "data_menor_ndvi",
        ],
        "anomalias": ["data"],
        "rastreabilidade": ["data_hora"],
        "qualidade_imagens": ["data"],
    }

    for nome_dataset, colunas in configuracao_datas.items():
        df = dados.get(nome_dataset, pd.DataFrame())

        for coluna in colunas:
            df = converter_coluna_data(
                df=df,
                coluna=coluna,
            )

        dados[nome_dataset] = df

    return dados


def carregar_datasets() -> dict:
    """
    Carrega todos os datasets usados pelo Dashboard.
    """

    dados = {
        "analise_temporal": ler_csv(
            ARQUIVO_ANALISE_TEMPORAL
        ),
        "serie_ndvi": ler_csv(
            ARQUIVO_SERIE_NDVI
        ),
        "comparacao_safras": ler_csv(
            ARQUIVO_COMPARACAO_SAFRAS
        ),
        "indicadores_agricolas": ler_csv(
            ARQUIVO_INDICADORES_AGRICOLAS
        ),
        "resumo_fazenda": ler_csv(
            ARQUIVO_RESUMO_FAZENDA
        ),
        "dataset_dashboard": ler_csv(
            ARQUIVO_DATASET_DASHBOARD
        ),
        "anomalias": ler_csv(
            ARQUIVO_ANOMALIAS
        ),
        "rastreabilidade": ler_csv(
            ARQUIVO_RASTREABILIDADE
        ),
        "qualidade_imagens": ler_csv(
            ARQUIVO_QUALIDADE_IMAGENS
        ),
    }

    return preparar_datas_datasets(dados)