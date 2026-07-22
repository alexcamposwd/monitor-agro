"""
indices.py

Responsável pelos cálculos dos índices espectrais.

Centraliza toda a matemática do Produto 1.
Não faz leitura de arquivos nem processamento espacial.
"""

import numpy as np


# ============================================================
# NDVI
# ============================================================

def calcular_ndvi(b04: np.ndarray, b08: np.ndarray) -> np.ndarray:
    """
    Calcula NDVI.

    NDVI = (NIR - Red) / (NIR + Red)
    """

    b04 = b04.astype("float32")
    b08 = b08.astype("float32")

    denominador = b08 + b04

    return np.where(
        denominador == 0,
        np.nan,
        (b08 - b04) / denominador
    )


# ============================================================
# SAVI
# ============================================================

def calcular_savi(b04: np.ndarray, b08: np.ndarray, L: float = 0.5) -> np.ndarray:
    """
    SAVI = ((NIR - Red) / (NIR + Red + L)) * (1 + L)
    """

    b04 = b04.astype("float32")
    b08 = b08.astype("float32")

    return ((b08 - b04) / (b08 + b04 + L)) * (1 + L)