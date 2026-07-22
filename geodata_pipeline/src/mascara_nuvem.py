"""
mascara_nuvem.py

Máscara simples para imagens Sentinel-2.

Regra:
- se o SCL tiver classes oficiais, usa o SCL;
- se o SCL estiver em formato visualizado/normalizado, usa B04 e B08 para remover pixels vazios.
"""

import numpy as np


CLASSES_SCL_VALIDAS = [4, 5, 6, 7]


def scl_tem_classes_oficiais(scl: np.ndarray) -> bool:
    """
    Verifica se o SCL parece estar no formato oficial Sentinel-2.
    """

    valores = np.unique(scl)

    return np.nanmax(valores) > 1


def criar_mascara_valida_scl(scl: np.ndarray) -> np.ndarray:
    """
    Cria máscara usando classes oficiais do SCL.
    """

    return np.isin(scl, CLASSES_SCL_VALIDAS)


def criar_mascara_valida_bandas(b04: np.ndarray, b08: np.ndarray) -> np.ndarray:
    """
    Cria máscara alternativa usando B04 e B08.

    Mantém apenas pixels onde ambas as bandas possuem valores positivos.
    """

    return (b04 > 0) & (b08 > 0)


def aplicar_mascara(banda: np.ndarray, mascara: np.ndarray) -> np.ndarray:
    """
    Aplica máscara em uma banda.
    """

    banda_float = banda.astype("float32")

    return np.where(mascara, banda_float, np.nan)


def mascarar_imagem(b04: np.ndarray, b08: np.ndarray, scl: np.ndarray) -> dict:
    """
    Aplica máscara nas bandas B04 e B08.
    """

    if scl_tem_classes_oficiais(scl):
        mascara = criar_mascara_valida_scl(scl)
        tipo_mascara = "SCL oficial"
    else:
        mascara = criar_mascara_valida_bandas(b04, b08)
        tipo_mascara = "Bandas B04/B08"

    b04_limpo = aplicar_mascara(b04, mascara)
    b08_limpo = aplicar_mascara(b08, mascara)

    return {
        "b04": b04_limpo,
        "b08": b08_limpo,
        "scl": scl,
        "mascara": mascara,
        "tipo_mascara": tipo_mascara,
    }


def calcular_percentual_pixels_validos(mascara: np.ndarray) -> float:
    """
    Calcula percentual de pixels válidos.
    """

    total = mascara.size

    if total == 0:
        return 0.0

    validos = np.sum(mascara)

    return round(float((validos / total) * 100), 2)


def listar_classes_scl(scl: np.ndarray) -> list:
    """
    Lista valores encontrados no SCL.
    """

    return sorted(np.unique(scl).tolist())