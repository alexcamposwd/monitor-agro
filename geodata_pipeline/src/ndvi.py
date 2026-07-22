"""
ndvi.py

Responsável pelo cálculo do NDVI.

Regra:
- somente funções
- sem POO
- cálculo simples e direto
"""

import numpy as np


# ============================================================
# CÁLCULO NDVI
# ============================================================

def calcular_ndvi(b04: np.ndarray, b08: np.ndarray) -> np.ndarray:
    """
    Calcula o NDVI.

    NDVI = (NIR - Red) / (NIR + Red)

    Parameters
    ----------
    b04 : np.ndarray
        Banda Red (vermelho)

    b08 : np.ndarray
        Banda NIR (infravermelho próximo)

    Returns
    -------
    np.ndarray
        Matriz NDVI
    """

    b04 = b04.astype("float32")
    b08 = b08.astype("float32")

    denominador = b08 + b04

    # evitar divisão por zero
    ndvi = np.where(
        denominador == 0,
        np.nan,
        (b08 - b04) / denominador
    )

    return ndvi


# ============================================================
# ESTATÍSTICAS DO NDVI
# ============================================================

def estatisticas_ndvi(ndvi: np.ndarray) -> dict:
    """
    Calcula estatísticas básicas do NDVI.
    """

    ndvi_valido = ndvi[~np.isnan(ndvi)]

    if ndvi_valido.size == 0:
        return {
            "media": 0,
            "min": 0,
            "max": 0,
            "desvio": 0,
            "pixels_validos": 0
        }

    return {
        "media": float(np.mean(ndvi_valido)),
        "min": float(np.min(ndvi_valido)),
        "max": float(np.max(ndvi_valido)),
        "desvio": float(np.std(ndvi_valido)),
        "pixels_validos": int(ndvi_valido.size)
    }