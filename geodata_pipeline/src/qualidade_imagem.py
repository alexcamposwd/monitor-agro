"""
qualidade_imagem.py

Avaliação simplificada da qualidade das imagens Sentinel-2.

Foco:
- nuvem
- sombra
- proporção real de vegetação

Regra:
- sem POO
- simples e direto
"""

import numpy as np
import pandas as pd
import rasterio

from geodata_pipeline.src.configuracoes import (
    PERCENTUAL_MAXIMO_NUVEM,
    SCORE_MINIMO_QUALIDADE,
)

from geodata_pipeline.src.utilitarios import imprimir_sucesso, imprimir_aviso


# ============================================================
# LEITURA SCL
# ============================================================

def ler_scl(caminho_scl: str) -> np.ndarray:
    with rasterio.open(caminho_scl) as src:
        return src.read(1)


# ============================================================
# MÉTRICAS SIMPLES
# ============================================================

def calcular_percentual_pixels(scl: np.ndarray, classes: list) -> float:
    total = scl.size
    if total == 0:
        return 0.0

    return round(float(np.sum(np.isin(scl, classes)) / total * 100), 2)


def calcular_percentual_nao_vegetacao(scl: np.ndarray) -> float:
    """
    Tudo que NÃO é vegetação (classe 4).
    """
    total = scl.size
    vegetacao = np.sum(np.isin(scl, [4]))

    return round(float((1 - vegetacao / total) * 100), 2)


# ============================================================
# SCORE SIMPLES E MAIS REALISTA
# ============================================================

def calcular_score(percentual_nuvem: float, percentual_sombra: float) -> float:
    """
    Score simples:
    - nuvem pesa mais
    - sombra pesa menos
    """

    penalidade = (percentual_nuvem * 1.0) + (percentual_sombra * 0.5)

    score = 1 - (penalidade / 100)

    if score < 0:
        score = 0

    return round(float(score), 4)


def imagem_aprovada(percentual_nuvem: float, score: float) -> bool:
    return (
        percentual_nuvem <= PERCENTUAL_MAXIMO_NUVEM
        and score >= SCORE_MINIMO_QUALIDADE
    )


# ============================================================
# AVALIAÇÃO LINHA
# ============================================================

def avaliar_qualidade_linha(linha: pd.Series) -> dict:
    id_imagem = linha["id_imagem"]
    safra = linha["safra"]
    data = linha["data"]

    scl = ler_scl(linha["caminho_scl"])

    percentual_nuvem = calcular_percentual_pixels(scl, [8, 9, 10])
    percentual_sombra = calcular_percentual_pixels(scl, [3])
    percentual_nao_veg = calcular_percentual_nao_vegetacao(scl)

    score = calcular_score(percentual_nuvem, percentual_sombra)

    aprovado = imagem_aprovada(percentual_nuvem, score)

    return {
        "id_imagem": id_imagem,
        "safra": safra,
        "data": data,
        "percentual_nuvem": percentual_nuvem,
        "percentual_sombra": percentual_sombra,
        "percentual_nao_vegetacao": percentual_nao_veg,
        "score_qualidade": score,
        "imagem_aprovada": aprovado,
        "mensagem": "OK" if aprovado else "REJEITADA",
    }


# ============================================================
# PIPELINE
# ============================================================

def avaliar_qualidade_imagens(df: pd.DataFrame) -> pd.DataFrame:
    resultados = []

    for _, linha in df.iterrows():
        resultados.append(avaliar_qualidade_linha(linha))

    df_resultado = pd.DataFrame(resultados)

    total = len(df_resultado)
    aprovadas = df_resultado["imagem_aprovada"].sum()

    imprimir_sucesso(f"Total: {total}")
    imprimir_sucesso(f"Aprovadas: {aprovadas}")

    if total - aprovadas > 0:
        imprimir_aviso(f"Rejeitadas: {total - aprovadas}")

    return df_resultado


def executar_qualidade(df: pd.DataFrame) -> pd.DataFrame:
    imprimir_sucesso("Iniciando qualidade das imagens")
    return avaliar_qualidade_imagens(df)