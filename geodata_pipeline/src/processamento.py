"""
processamento.py
"""

import rasterio
from rasterio.mask import mask
import geopandas as gpd

from geodata_pipeline.src.configuracoes import CAMINHO_SHAPEFILE_FAZENDA
from geodata_pipeline.src.utilitarios import imprimir_sucesso


def carregar_fazenda_no_crs_do_raster(caminho_raster: str):
    """
    Carrega o shapefile e reprojeta para o CRS do raster.
    """

    gdf = gpd.read_file(CAMINHO_SHAPEFILE_FAZENDA)

    with rasterio.open(caminho_raster) as src:
        crs_raster = src.crs

    if gdf.crs != crs_raster:
        gdf = gdf.to_crs(crs_raster)

    return gdf.geometry.values


def recortar_raster(caminho_raster: str, geometria):
    """
    Recorta um raster pela geometria da fazenda.
    """

    with rasterio.open(caminho_raster) as src:
        imagem, transform = mask(
            src,
            geometria,
            crop=True,
            filled=True
        )

        meta = src.meta.copy()

        meta.update({
            "height": imagem.shape[1],
            "width": imagem.shape[2],
            "transform": transform
        })

    return imagem[0], meta


def processar_imagem(linha):
    """
    Processa uma imagem completa.
    """

    caminho_b04 = linha.get("caminho_b04")
    caminho_b08 = linha.get("caminho_b08")
    caminho_scl = linha.get("caminho_scl")

    if not all([caminho_b04, caminho_b08, caminho_scl]):
        print(f"[ERRO] Caminhos faltando: {linha['id_imagem']}")
        return None

    geometria = carregar_fazenda_no_crs_do_raster(caminho_b04)

    b04, meta = recortar_raster(caminho_b04, geometria)
    b08, _ = recortar_raster(caminho_b08, geometria)
    scl, _ = recortar_raster(caminho_scl, geometria)

    return {
        "id_imagem": linha["id_imagem"],
        "safra": linha["safra"],
        "data": linha["data"],
        "b04": b04,
        "b08": b08,
        "scl": scl,
        "meta": meta
    }


def executar_processamento(df):
    """
    Executa processamento espacial.
    """

    resultados = []

    for _, linha in df.iterrows():
        resultado = processar_imagem(linha)

        if resultado is not None:
            resultados.append(resultado)

    imprimir_sucesso(f"Processamento concluído: {len(resultados)} imagens")

    return resultados