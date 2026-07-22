"""
exportacao.py

Responsável por salvar os resultados do pipeline.

Saídas:
- GeoTIFF (NDVI)
- CSV (estatísticas)
- organização por safra

Sem POO
Sem classes
"""

from pathlib import Path
import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import from_bounds


from geodata_pipeline.src.configuracoes import CAMINHO_DADOS_PROCESSADOS
from geodata_pipeline.src.utilitarios import criar_diretorio, imprimir_sucesso


# ============================================================
# EXPORTAR NDVI COMO GEOTIFF
# ============================================================

def salvar_ndvi_geotiff(ndvi: np.ndarray, meta: dict, caminho_saida: Path) -> None:
    """
    Salva o NDVI como arquivo GeoTIFF.
    """

    criar_diretorio(caminho_saida.parent)

    meta_update = meta.copy()
    meta_update.update({
        "count": 1,
        "dtype": "float32"
    })

    with rasterio.open(caminho_saida, "w", **meta_update) as dst:
        dst.write(ndvi.astype("float32"), 1)

    imprimir_sucesso(f"NDVI salvo em: {caminho_saida}")


# ============================================================
# EXPORTAR CSV DE ESTATÍSTICAS
# ============================================================

def salvar_estatisticas_csv(estatisticas: dict, caminho_saida: Path) -> None:
    """
    Salva estatísticas em CSV.
    """

    criar_diretorio(caminho_saida.parent)

    df = pd.DataFrame([estatisticas])

    df.to_csv(caminho_saida, index=False)

    imprimir_sucesso(f"Estatísticas salvas em: {caminho_saida}")


# ============================================================
# EXPORTAÇÃO POR SAFRA
# ============================================================

def exportar_resultado_safra(
    safra: str,
    data: str,
    ndvi: np.ndarray,
    estatisticas: dict,
    meta: dict
) -> None:
    """
    Exporta todos os resultados de uma imagem.
    """

    pasta_saida = CAMINHO_DADOS_PROCESSADOS / safra

    # NDVI
    caminho_ndvi = pasta_saida / "ndvi" / f"{data}_ndvi.tif"

    # Estatísticas
    caminho_csv = pasta_saida / "csv" / f"{data}_stats.csv"

    salvar_ndvi_geotiff(ndvi, meta, caminho_ndvi)
    salvar_estatisticas_csv(estatisticas, caminho_csv)


# ============================================================
# EXPORTAÇÃO EM LOTE
# ============================================================

def exportar_lote(resultados: list) -> None:
    """
    Exporta múltiplos resultados processados.
    """

    for item in resultados:
        exportar_resultado_safra(
            safra=item["safra"],
            data=item["data"],
            ndvi=item["ndvi"],
            estatisticas=item["estatisticas"],
            meta=item["meta"]
        )