"""
leitura.py

Leitura dos arquivos produzidos pelo Produto 1: GeoData Pipeline.
"""

from pathlib import Path

import pandas as pd

from agro_analytics.src.configuracoes import (
    ARQUIVO_INVENTARIO,
    ARQUIVO_RELATORIO_SAFRAS,
    SAFRAS,
    obter_pasta_csv_safra,
)


def arquivo_existe(caminho: Path) -> bool:
    """
    Verifica se um arquivo existe.
    """

    return caminho.exists() and caminho.is_file()


def ler_csv(caminho: Path) -> pd.DataFrame:
    """
    Lê um arquivo CSV.
    """

    if not arquivo_existe(caminho):
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    return pd.read_csv(caminho, encoding="utf-8-sig")


def ler_inventario() -> pd.DataFrame:
    """
    Lê o inventário gerado pelo GeoData Pipeline.
    """

    return ler_csv(ARQUIVO_INVENTARIO)


def ler_relatorio_safras() -> pd.DataFrame:
    """
    Lê o relatório de conferência por safra.
    """

    return ler_csv(ARQUIVO_RELATORIO_SAFRAS)


def extrair_data_nome_stats(nome_arquivo: str) -> str:
    """
    Extrai a data do nome do arquivo de estatísticas.

    Exemplo:
    2020-09-03_stats.csv -> 2020-09-03
    """

    return nome_arquivo.replace("_stats.csv", "")


def ler_estatisticas_por_safra(safra: str) -> pd.DataFrame:
    """
    Lê todos os CSVs de estatísticas de uma safra.
    """

    pasta_csv = obter_pasta_csv_safra(safra)

    if not pasta_csv.exists():
        return pd.DataFrame()

    arquivos = sorted(pasta_csv.glob("*_stats.csv"))

    registros = []

    for arquivo in arquivos:
        df = pd.read_csv(arquivo, encoding="utf-8-sig")

        if df.empty:
            continue

        df["safra"] = safra
        df["data"] = extrair_data_nome_stats(arquivo.name)
        df["arquivo_origem"] = str(arquivo)

        registros.append(df)

    if not registros:
        return pd.DataFrame()

    return pd.concat(registros, ignore_index=True)


def ler_estatisticas_produto_1() -> pd.DataFrame:
    """
    Lê e consolida todos os CSVs de estatísticas gerados pelo Produto 1.
    """

    registros = []

    for safra in SAFRAS:
        df_safra = ler_estatisticas_por_safra(safra)

        if not df_safra.empty:
            registros.append(df_safra)

    if not registros:
        return pd.DataFrame()

    df_estatisticas = pd.concat(registros, ignore_index=True)

    df_estatisticas["data"] = pd.to_datetime(df_estatisticas["data"])

    return df_estatisticas


def carregar_dados_entrada() -> dict:
    """
    Carrega os principais dados de entrada do Produto 2.
    """

    inventario = ler_inventario()
    relatorio_safras = ler_relatorio_safras()
    estatisticas_indices = ler_estatisticas_produto_1()

    return {
        "inventario": inventario,
        "relatorio_safras": relatorio_safras,
        "estatisticas_indices": estatisticas_indices,
    }


def exibir_resumo_entrada(dados: dict) -> None:
    """
    Exibe resumo simples dos dados carregados.
    """

    inventario = dados["inventario"]
    relatorio_safras = dados["relatorio_safras"]
    estatisticas_indices = dados["estatisticas_indices"]

    print("\nResumo dos dados de entrada:")

    print("\nInventário:")
    print(f"Linhas: {len(inventario)}")
    print(f"Colunas: {list(inventario.columns)}")

    print("\nRelatório de safras:")
    print(relatorio_safras.to_string(index=False))

    print("\nEstatísticas dos índices:")
    print(f"Linhas: {len(estatisticas_indices)}")

    if not estatisticas_indices.empty:
        print(f"Colunas: {list(estatisticas_indices.columns)}")