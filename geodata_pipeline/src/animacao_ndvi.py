"""
animacao_ndvi.py

Módulo responsável pela criação de animações temporais
utilizando mapas NDVI gerados pelo GeoData Pipeline.

Objetivo:

Transformar uma sequência de mapas NDVI GeoTIFF em um
arquivo GIF animado para visualização da evolução
vegetativa ao longo das safras.

Responsabilidades:

- localizar mapas NDVI processados;
- organizar imagens cronologicamente;
- ler arquivos raster;
- converter NDVI para imagem visual;
- criar frames;
- gerar GIF final.

Este módulo NÃO:

- calcula NDVI;
- processa Sentinel-2 bruto;
- altera GeoTIFFs originais;
- realiza análise agronômica.

Arquitetura:
    GeoData Pipeline
            |
            v
    Mapas NDVI (.tif)
            |
            v
    Animacao NDVI
            |
            v
    GIF temporal
"""


from pathlib import Path
from io import BytesIO

import numpy as np
import rasterio

import matplotlib.pyplot as plt
import matplotlib.colors as colors

from PIL import Image


# ============================================================
# CONFIGURAÇÕES
# ============================================================


CAMINHO_RAIZ = Path(__file__).resolve().parents[2]


CAMINHO_PROCESSADO = (
    CAMINHO_RAIZ
    / "dados"
    / "processado"
)


CAMINHO_SAIDA = (
    CAMINHO_RAIZ
    / "dados"
    / "dashboard"
    / "animacoes"
)


ARQUIVO_GIF = (
    CAMINHO_SAIDA
    / "animacao_ndvi.gif"
)


SAFRAS = [
    "2020_21",
    "2021_22",
    "2022_23",
    "2023_24",
    "2024_25",
    "2025_26",
]


TEMPO_FRAME = 1200


# ============================================================
# PALETA NDVI
# ============================================================


CORES_NDVI = [
    "#8B4513",
    "#D2B48C",
    "#FFFF99",
    "#ADFF2F",
    "#32CD32",
    "#228B22",
    "#006400",
]


LIMITES_NDVI = [
    -1,
    0,
    0.2,
    0.4,
    0.6,
    0.8,
    1,
    1.2,
]


def criar_colormap_ndvi():
    """
    Cria escala visual do NDVI.
    """

    mapa = colors.ListedColormap(
        CORES_NDVI
    )


    normalizacao = colors.BoundaryNorm(
        LIMITES_NDVI,
        mapa.N
    )


    return mapa, normalizacao



# ============================================================
# BUSCA DE ARQUIVOS
# ============================================================


def listar_mapas_ndvi():
    """
    Localiza todos os mapas NDVI disponíveis.

    Retorno:

    [
        caminho1,
        caminho2,
        ...
    ]
    """

    arquivos = []


    for safra in SAFRAS:

        pasta = (
            CAMINHO_PROCESSADO
            / safra
            / "ndvi"
        )


        if not pasta.exists():
            continue


        imagens = list(
            pasta.glob("*.tif")
        )


        imagens += list(
            pasta.glob("*.tiff")
        )


        arquivos.extend(
            imagens
        )


    return sorted(
        arquivos
    )



# ============================================================
# LEITURA RASTER
# ============================================================


def carregar_ndvi(
    caminho: Path
):
    """
    Lê raster NDVI.

    Retorna:
        numpy.ndarray
    """


    with rasterio.open(
        caminho
    ) as raster:

        imagem = raster.read(
            1
        ).astype(
            "float32"
        )


        if raster.nodata is not None:

            imagem[
                imagem == raster.nodata
            ] = np.nan



    imagem[
        imagem < -1
    ] = np.nan


    imagem[
        imagem > 1
    ] = np.nan


    return imagem



# ============================================================
# CRIAÇÃO DE FRAME
# ============================================================


def criar_frame_ndvi(
    ndvi,
    titulo
):
    """
    Converte um raster NDVI
    em uma imagem PNG temporária.
    """


    cmap, norm = criar_colormap_ndvi()


    figura, eixo = plt.subplots(
        figsize=(7,7)
    )


    imagem = eixo.imshow(
        ndvi,
        cmap=cmap,
        norm=norm
    )


    eixo.axis(
        "off"
    )


    eixo.set_title(
        titulo,
        fontsize=16,
        fontweight="bold"
    )


    barra = figura.colorbar(
        imagem,
        ax=eixo,
        fraction=0.046
    )


    barra.set_label(
        "NDVI"
    )


    memoria = BytesIO()


    plt.savefig(
        memoria,
        format="png",
        bbox_inches="tight",
        dpi=120
    )


    plt.close(
        figura
    )


    memoria.seek(
        0
    )


    frame = Image.open(
        memoria
    ).convert(
        "RGB"
    )


    return frame



# ============================================================
# GERAÇÃO DOS FRAMES
# ============================================================


def gerar_frames():
    """
    Cria todos os frames da animação.
    """


    arquivos = listar_mapas_ndvi()


    if not arquivos:

        raise FileNotFoundError(
            "Nenhum mapa NDVI encontrado."
        )


    frames = []


    total = len(
        arquivos
    )


    for indice, arquivo in enumerate(
        arquivos,
        start=1
    ):


        print(
            f"Processando {indice}/{total}: {arquivo.name}"
        )


        ndvi = carregar_ndvi(
            arquivo
        )


        titulo = (
            "Monitor Agro - NDVI\n"
            f"{arquivo.parent.parent.name}\n"
            f"{arquivo.stem}"
        )


        frame = criar_frame_ndvi(
            ndvi,
            titulo
        )


        frames.append(
            frame
        )


    return frames



# ============================================================
# SALVAR GIF
# ============================================================


def salvar_gif(
    frames
):
    """
    Salva animação GIF.
    """


    CAMINHO_SAIDA.mkdir(
        parents=True,
        exist_ok=True
    )


    primeiro = frames[0]


    primeiro.save(
        ARQUIVO_GIF,
        save_all=True,
        append_images=frames[1:],
        duration=TEMPO_FRAME,
        loop=0
    )


    return ARQUIVO_GIF



# ============================================================
# FUNÇÃO PRINCIPAL DO MÓDULO
# ============================================================


def gerar_gif_ndvi():
    """
    Função pública utilizada pelo launcher.

    Exemplo:

    python -m geodata_pipeline.gerar_animacao_ndvi
    """


    print(
        "\n=== GERANDO ANIMAÇÃO NDVI ===\n"
    )


    frames = gerar_frames()


    caminho = salvar_gif(
        frames
    )


    print(
        "\nGIF criado:"
    )


    print(
        caminho
    )


    return caminho