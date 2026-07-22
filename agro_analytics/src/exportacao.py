"""
exportacao.py

Exportação dos resultados do Produto 2: Agro Analytics.
"""

import pandas as pd

from agro_analytics.src.configuracoes import (
    CAMINHO_RESULTADOS_ANALYTICS,
    ARQUIVO_ANALISE_TEMPORAL,
    ARQUIVO_COMPARACAO_SAFRAS,
    ARQUIVO_INDICADORES_AGRICOLAS,
    ARQUIVO_RESUMO_FAZENDA,
    ARQUIVO_DATASET_DASHBOARD,
    ARQUIVO_SERIE_NDVI,
)


def criar_diretorio_saida() -> None:
    """
    Cria a pasta de saída do Produto 2.
    """

    CAMINHO_RESULTADOS_ANALYTICS.mkdir(parents=True, exist_ok=True)


def salvar_csv(df: pd.DataFrame, caminho_saida) -> None:
    """
    Salva um DataFrame em CSV.
    """

    criar_diretorio_saida()

    df.to_csv(
        caminho_saida,
        index=False,
        encoding="utf-8-sig",
    )

    print(f"[OK] Arquivo salvo: {caminho_saida}")


def classificar_ndvi(valor: float) -> str:
    """
    Classifica o NDVI médio de forma simples.
    """

    if valor < 0.25:
        return "baixo_vigor"

    if valor < 0.50:
        return "vigor_moderado"

    return "alto_vigor"


def criar_serie_ndvi(dados: dict) -> pd.DataFrame:
    """
    Cria dataset temporal oficial de NDVI para o dashboard.
    """

    df_estatisticas = dados.get("estatisticas_indices", pd.DataFrame())

    if df_estatisticas.empty:
        print("[AVISO] estatisticas_indices vazio. serie_ndvi.csv não será criado.")
        return pd.DataFrame()

    colunas_necessarias = [
        "safra",
        "data",
        "media",
        "min",
        "max",
        "desvio",
        "pixels_validos",
    ]

    for coluna in colunas_necessarias:
        if coluna not in df_estatisticas.columns:
            print(f"[ERRO] Coluna ausente para serie_ndvi.csv: {coluna}")
            return pd.DataFrame()

    df = df_estatisticas[colunas_necessarias].copy()

    df = df.rename(columns={
        "media": "ndvi_medio",
        "min": "ndvi_minimo",
        "max": "ndvi_maximo",
        "desvio": "ndvi_desvio",
    })

    df["data"] = pd.to_datetime(df["data"])
    df = df.sort_values(by=["safra", "data"]).reset_index(drop=True)

    df["classificacao_ndvi"] = df["ndvi_medio"].apply(classificar_ndvi)

    return df


def criar_dataset_dashboard(dados: dict) -> pd.DataFrame:
    """
    Cria dataset principal para o dashboard.
    """

    df_classificacao = dados.get("classificacao_safras", pd.DataFrame())

    if df_classificacao.empty:
        return pd.DataFrame()

    return df_classificacao.copy()


def criar_resumo_fazenda(dados: dict) -> pd.DataFrame:
    """
    Cria um resumo geral da fazenda.
    """

    df_indicadores = dados.get("indicadores_agricolas", pd.DataFrame())

    if df_indicadores.empty:
        return pd.DataFrame()

    melhor_safra = df_indicadores.sort_values(
        by="ndvi_medio_safra",
        ascending=False,
    ).iloc[0]

    pior_safra = df_indicadores.sort_values(
        by="ndvi_medio_safra",
        ascending=True,
    ).iloc[0]

    resumo = {
        "total_safras_analisadas": len(df_indicadores),
        "melhor_safra": melhor_safra["safra"],
        "melhor_ndvi_medio": melhor_safra["ndvi_medio_safra"],
        "pior_safra": pior_safra["safra"],
        "pior_ndvi_medio": pior_safra["ndvi_medio_safra"],
        "ndvi_medio_geral": round(float(df_indicadores["ndvi_medio_safra"].mean()), 4),
    }

    return pd.DataFrame([resumo])


def executar_exportacao(dados: dict) -> dict:
    """
    Executa a exportação dos datasets analíticos.
    """

    print("\n=== EXPORTANDO RESULTADOS ANALÍTICOS ===\n")

    df_serie = dados.get("serie_temporal", pd.DataFrame())
    df_estatisticas_safra = dados.get("estatisticas_por_safra", pd.DataFrame())
    df_indicadores = dados.get("indicadores_agricolas", pd.DataFrame())
    df_resumo = criar_resumo_fazenda(dados)
    df_dashboard = criar_dataset_dashboard(dados)
    df_serie_ndvi = criar_serie_ndvi(dados)

    if not df_serie.empty:
        salvar_csv(df_serie, ARQUIVO_ANALISE_TEMPORAL)

    if not df_estatisticas_safra.empty:
        salvar_csv(df_estatisticas_safra, ARQUIVO_COMPARACAO_SAFRAS)

    if not df_indicadores.empty:
        salvar_csv(df_indicadores, ARQUIVO_INDICADORES_AGRICOLAS)

    if not df_resumo.empty:
        salvar_csv(df_resumo, ARQUIVO_RESUMO_FAZENDA)

    if not df_dashboard.empty:
        salvar_csv(df_dashboard, ARQUIVO_DATASET_DASHBOARD)

    if not df_serie_ndvi.empty:
        salvar_csv(df_serie_ndvi, ARQUIVO_SERIE_NDVI)
    else:
        print("[AVISO] serie_ndvi.csv não foi gerado.")

    dados["resumo_fazenda"] = df_resumo
    dados["dataset_dashboard"] = df_dashboard
    dados["serie_ndvi"] = df_serie_ndvi

    print("\n[OK] Exportação concluída.")

    return dados