"""
indicadores.py

Geração de indicadores agrícolas do Produto 2: Agro Analytics.

Este módulo transforma estatísticas em indicadores simples e úteis.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

import pandas as pd


def calcular_indicadores_por_safra(df_estatisticas: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula indicadores agrícolas por safra.
    """

    if df_estatisticas.empty:
        print("[AVISO] Nenhuma estatística encontrada para gerar indicadores.")
        return pd.DataFrame()

    indicadores = []

    for safra, grupo in df_estatisticas.groupby("safra"):
        grupo = grupo.sort_values("data")

        linha_pico = grupo.loc[grupo["media"].idxmax()]
        linha_menor = grupo.loc[grupo["media"].idxmin()]

        ndvi_medio = grupo["media"].mean()
        ndvi_maximo = grupo["media"].max()
        ndvi_minimo = grupo["media"].min()
        amplitude = ndvi_maximo - ndvi_minimo

        indicadores.append({
            "safra": safra,
            "ndvi_medio_safra": round(float(ndvi_medio), 4),
            "data_pico_ndvi": linha_pico["data"],
            "valor_pico_ndvi": round(float(linha_pico["media"]), 4),
            "data_menor_ndvi": linha_menor["data"],
            "valor_menor_ndvi": round(float(linha_menor["media"]), 4),
            "amplitude_ndvi": round(float(amplitude), 4),
            "total_observacoes": len(grupo),
        })

    return pd.DataFrame(indicadores)


def classificar_vigor_medio(ndvi_medio: float) -> str:
    """
    Classifica o vigor médio da safra de forma simples.
    """

    if ndvi_medio < 0.25:
        return "baixo"

    if ndvi_medio < 0.50:
        return "medio"

    return "alto"


def adicionar_classificacao_vigor(df_indicadores: pd.DataFrame) -> pd.DataFrame:
    """
    Adiciona classificação simples de vigor.
    """

    if df_indicadores.empty:
        return df_indicadores

    df = df_indicadores.copy()

    df["classificacao_vigor"] = df["ndvi_medio_safra"].apply(
        classificar_vigor_medio
    )

    return df


def executar_indicadores(dados: dict) -> dict:
    """
    Executa a geração de indicadores agrícolas.
    """

    print("\n=== GERANDO INDICADORES AGRÍCOLAS ===\n")

    df_estatisticas = dados["estatisticas_indices"]

    df_indicadores = calcular_indicadores_por_safra(df_estatisticas)
    df_indicadores = adicionar_classificacao_vigor(df_indicadores)

    if not df_indicadores.empty:
        print("[OK] Indicadores agrícolas gerados.")
        print(df_indicadores.to_string(index=False))
    else:
        print("[AVISO] Nenhum indicador foi gerado.")

    dados["indicadores_agricolas"] = df_indicadores

    return dados