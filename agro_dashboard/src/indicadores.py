"""
indicadores.py

Preparação dos indicadores exibidos no Agro Dashboard.

Este módulo:
- não calcula NDVI;
- não processa imagens;
- não realiza análises agronômicas novas;
- apenas organiza os resultados produzidos pelo Agro Analytics.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

from typing import Any, Dict

import pandas as pd


def obter_total_safras(
    df_indicadores: pd.DataFrame,
) -> int:
    """
    Retorna a quantidade de safras disponíveis.
    """

    if df_indicadores.empty:
        return 0

    if "safra" not in df_indicadores.columns:
        return 0

    return int(
        df_indicadores["safra"]
        .dropna()
        .nunique()
    )


def obter_melhor_safra(
    df_indicadores: pd.DataFrame,
) -> Dict[str, Any]:
    """
    Retorna a safra com maior NDVI médio.
    """

    resultado = {
        "safra": "Não disponível",
        "ndvi_medio": None,
    }

    if df_indicadores.empty:
        return resultado

    colunas = [
        "safra",
        "ndvi_medio_safra",
    ]

    if not all(
        coluna in df_indicadores.columns
        for coluna in colunas
    ):
        return resultado

    df_valido = df_indicadores.dropna(
        subset=colunas
    )

    if df_valido.empty:
        return resultado

    indice = df_valido[
        "ndvi_medio_safra"
    ].idxmax()

    linha = df_valido.loc[indice]

    return {
        "safra": str(linha["safra"]),
        "ndvi_medio": float(
            linha["ndvi_medio_safra"]
        ),
    }


def obter_pior_safra(
    df_indicadores: pd.DataFrame,
) -> Dict[str, Any]:
    """
    Retorna a safra com menor NDVI médio.
    """

    resultado = {
        "safra": "Não disponível",
        "ndvi_medio": None,
    }

    if df_indicadores.empty:
        return resultado

    colunas = [
        "safra",
        "ndvi_medio_safra",
    ]

    if not all(
        coluna in df_indicadores.columns
        for coluna in colunas
    ):
        return resultado

    df_valido = df_indicadores.dropna(
        subset=colunas
    )

    if df_valido.empty:
        return resultado

    indice = df_valido[
        "ndvi_medio_safra"
    ].idxmin()

    linha = df_valido.loc[indice]

    return {
        "safra": str(linha["safra"]),
        "ndvi_medio": float(
            linha["ndvi_medio_safra"]
        ),
    }


def obter_maior_pico_ndvi(
    df_indicadores: pd.DataFrame,
) -> Dict[str, Any]:
    """
    Retorna o maior pico de NDVI entre as safras.
    """

    resultado = {
        "safra": "Não disponível",
        "valor": None,
        "data": "Não disponível",
    }

    if df_indicadores.empty:
        return resultado

    colunas = [
        "safra",
        "valor_pico_ndvi",
        "data_pico_ndvi",
    ]

    if not all(
        coluna in df_indicadores.columns
        for coluna in colunas
    ):
        return resultado

    df_valido = df_indicadores.dropna(
        subset=[
            "safra",
            "valor_pico_ndvi",
        ]
    )

    if df_valido.empty:
        return resultado

    indice = df_valido[
        "valor_pico_ndvi"
    ].idxmax()

    linha = df_valido.loc[indice]

    data = pd.to_datetime(
        linha["data_pico_ndvi"],
        errors="coerce",
    )

    data_formatada = (
        data.strftime("%d/%m/%Y")
        if pd.notna(data)
        else str(linha["data_pico_ndvi"])
    )

    return {
        "safra": str(linha["safra"]),
        "valor": float(
            linha["valor_pico_ndvi"]
        ),
        "data": data_formatada,
    }


def obter_maior_amplitude(
    df_indicadores: pd.DataFrame,
) -> Dict[str, Any]:
    """
    Retorna a safra com maior amplitude de NDVI.
    """

    resultado = {
        "safra": "Não disponível",
        "amplitude": None,
    }

    if df_indicadores.empty:
        return resultado

    colunas = [
        "safra",
        "amplitude_ndvi",
    ]

    if not all(
        coluna in df_indicadores.columns
        for coluna in colunas
    ):
        return resultado

    df_valido = df_indicadores.dropna(
        subset=colunas
    )

    if df_valido.empty:
        return resultado

    indice = df_valido[
        "amplitude_ndvi"
    ].idxmax()

    linha = df_valido.loc[indice]

    return {
        "safra": str(linha["safra"]),
        "amplitude": float(
            linha["amplitude_ndvi"]
        ),
    }


def calcular_ndvi_medio_geral(
    df_indicadores: pd.DataFrame,
) -> float | None:
    """
    Calcula a média dos valores médios de NDVI por safra.
    """

    if df_indicadores.empty:
        return None

    if (
        "ndvi_medio_safra"
        not in df_indicadores.columns
    ):
        return None

    valores = pd.to_numeric(
        df_indicadores[
            "ndvi_medio_safra"
        ],
        errors="coerce",
    ).dropna()

    if valores.empty:
        return None

    return float(valores.mean())


def preparar_indicadores_para_exibicao(
    df_indicadores: pd.DataFrame,
) -> pd.DataFrame:
    """
    Prepara a tabela de indicadores para exibição.

    Converte datas e arredonda valores numéricos.
    """

    if df_indicadores.empty:
        return pd.DataFrame()

    df = df_indicadores.copy()

    colunas_data = [
        "data_pico_ndvi",
        "data_menor_ndvi",
    ]

    for coluna in colunas_data:
        if coluna in df.columns:
            datas = pd.to_datetime(
                df[coluna],
                errors="coerce",
            )

            df[coluna] = datas.dt.strftime(
                "%d/%m/%Y"
            )

    colunas_numericas = [
        "ndvi_medio_safra",
        "valor_pico_ndvi",
        "valor_menor_ndvi",
        "amplitude_ndvi",
    ]

    for coluna in colunas_numericas:
        if coluna in df.columns:
            df[coluna] = pd.to_numeric(
                df[coluna],
                errors="coerce",
            ).round(4)

    nomes_colunas = {
        "safra": "Safra",
        "ndvi_medio_safra": "NDVI médio",
        "data_pico_ndvi": "Data do pico",
        "valor_pico_ndvi": "Pico NDVI",
        "data_menor_ndvi": "Data do menor NDVI",
        "valor_menor_ndvi": "Menor NDVI",
        "amplitude_ndvi": "Amplitude NDVI",
        "total_observacoes": "Observações",
        "classificacao_vigor": "Vigor",
        "classificacao_safra": "Classificação",
    }

    colunas_existentes = {
        coluna: nome
        for coluna, nome in nomes_colunas.items()
        if coluna in df.columns
    }

    return df[
        list(colunas_existentes.keys())
    ].rename(
        columns=colunas_existentes
    )


def gerar_resumo_indicadores(
    df_indicadores: pd.DataFrame,
) -> dict:
    """
    Gera resumo com os principais indicadores.
    """

    return {
        "total_safras": obter_total_safras(
            df_indicadores
        ),
        "ndvi_medio_geral": (
            calcular_ndvi_medio_geral(
                df_indicadores
            )
        ),
        "melhor_safra": obter_melhor_safra(
            df_indicadores
        ),
        "pior_safra": obter_pior_safra(
            df_indicadores
        ),
        "maior_pico": obter_maior_pico_ndvi(
            df_indicadores
        ),
        "maior_amplitude": (
            obter_maior_amplitude(
                df_indicadores
            )
        ),
    }