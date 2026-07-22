"""
mapas.py

Funções de leitura e apresentação dos mapas NDVI no Agro Dashboard.

Responsabilidades:
- localizar GeoTIFFs NDVI produzidos pelo GeoData Pipeline;
- criar catálogo por safra e data;
- ler os rasters;
- preparar a imagem para visualização;
- calcular apenas estatísticas descritivas do arquivo selecionado;
- apresentar mapa, legenda e histograma.

O módulo não calcula novos índices espectrais e não modifica os arquivos.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

from pathlib import Path
from typing import Optional

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import rasterio
import streamlit as st

from agro_dashboard.src.configuracoes import (
    obter_pasta_ndvi_safra,
)


# ============================================================
# CONFIGURAÇÕES VISUAIS
# ============================================================

CORES_NDVI = [
    "#7A3E16",  # valores negativos
    "#B7791F",  # solo exposto
    "#E8C547",  # vegetação muito baixa
    "#B8D467",  # vegetação baixa
    "#71A95A",  # vegetação moderada
    "#2E7D4F",  # vegetação alta
    "#163A24",  # vegetação muito alta
]


LIMITES_NDVI = [
    -1.0,
    0.0,
    0.2,
    0.35,
    0.5,
    0.65,
    0.8,
    1.0,
]


CLASSES_NDVI = [
    {
        "intervalo": "-1,00 a 0,00",
        "descricao": "Água, sombra ou superfície sem vegetação",
        "cor": "#7A3E16",
    },
    {
        "intervalo": "0,00 a 0,20",
        "descricao": "Solo exposto ou vegetação muito baixa",
        "cor": "#B7791F",
    },
    {
        "intervalo": "0,20 a 0,35",
        "descricao": "Vegetação baixa",
        "cor": "#E8C547",
    },
    {
        "intervalo": "0,35 a 0,50",
        "descricao": "Vegetação moderada",
        "cor": "#B8D467",
    },
    {
        "intervalo": "0,50 a 0,65",
        "descricao": "Vegetação saudável",
        "cor": "#71A95A",
    },
    {
        "intervalo": "0,65 a 0,80",
        "descricao": "Vegetação densa",
        "cor": "#2E7D4F",
    },
    {
        "intervalo": "0,80 a 1,00",
        "descricao": "Vegetação muito densa",
        "cor": "#163A24",
    },
]


# ============================================================
# CATÁLOGO DOS MAPAS
# ============================================================

def listar_mapas_ndvi_safra(
    safra: str,
) -> list[Path]:
    """
    Lista os arquivos GeoTIFF NDVI disponíveis para uma safra.
    """

    pasta_ndvi = obter_pasta_ndvi_safra(
        safra
    )

    if not pasta_ndvi.exists():
        return []

    arquivos_tif = list(
        pasta_ndvi.glob("*_ndvi.tif")
    )

    arquivos_tiff = list(
        pasta_ndvi.glob("*_ndvi.tiff")
    )

    return sorted(
        arquivos_tif + arquivos_tiff
    )


def extrair_data_mapa_ndvi(
    caminho: Path,
) -> Optional[pd.Timestamp]:
    """
    Extrai a data do nome de um arquivo NDVI.

    Exemplos aceitos:
    - 2020-09-03_ndvi.tif
    - 2020-09-03_ndvi.tiff
    """

    nome = caminho.stem

    nome = nome.replace(
        "_ndvi",
        "",
    )

    data = pd.to_datetime(
        nome,
        errors="coerce",
    )

    if pd.isna(data):
        return None

    return data


def criar_catalogo_ndvi(
    safras: list[str],
) -> pd.DataFrame:
    """
    Cria um catálogo com todos os mapas NDVI disponíveis.
    """

    registros = []

    for safra in safras:
        arquivos = listar_mapas_ndvi_safra(
            safra
        )

        for arquivo in arquivos:
            data = extrair_data_mapa_ndvi(
                arquivo
            )

            if data is None:
                continue

            registros.append({
                "safra": str(safra),
                "data": data,
                "data_texto": data.strftime(
                    "%d/%m/%Y"
                ),
                "ano": int(data.year),
                "mes": int(data.month),
                "arquivo": str(arquivo),
                "nome_arquivo": arquivo.name,
            })

    if not registros:
        return pd.DataFrame()

    return (
        pd.DataFrame(registros)
        .sort_values(
            by=["safra", "data"]
        )
        .reset_index(drop=True)
    )


def obter_safras_catalogo(
    df_catalogo: pd.DataFrame,
) -> list[str]:
    """
    Retorna as safras que realmente possuem mapas NDVI.
    """

    if df_catalogo.empty:
        return []

    if "safra" not in df_catalogo.columns:
        return []

    return sorted(
        df_catalogo["safra"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )


def obter_datas_safra(
    df_catalogo: pd.DataFrame,
    safra: str,
) -> list[str]:
    """
    Retorna as datas disponíveis para uma safra.
    """

    if df_catalogo.empty:
        return []

    df_safra = df_catalogo[
        df_catalogo["safra"].astype(str)
        == str(safra)
    ].copy()

    if df_safra.empty:
        return []

    return (
        df_safra
        .sort_values("data")["data_texto"]
        .tolist()
    )


def selecionar_mapa_por_data(
    df_catalogo: pd.DataFrame,
    safra: str,
    data_texto: str,
) -> Optional[Path]:
    """
    Seleciona o caminho do mapa por safra e data.
    """

    if df_catalogo.empty:
        return None

    df_filtrado = df_catalogo[
        (
            df_catalogo["safra"].astype(str)
            == str(safra)
        )
        & (
            df_catalogo["data_texto"]
            == str(data_texto)
        )
    ]

    if df_filtrado.empty:
        return None

    caminho = Path(
        df_filtrado.iloc[0]["arquivo"]
    )

    if not caminho.exists():
        return None

    return caminho


# ============================================================
# LEITURA DO GEOTIFF
# ============================================================

def ler_ndvi_geotiff(
    caminho_ndvi: Path,
) -> tuple[np.ndarray, dict]:
    """
    Lê o raster NDVI e seus metadados.

    Returns
    -------
    tuple
        Array NDVI e dicionário de metadados.
    """

    with rasterio.open(
        caminho_ndvi
    ) as src:
        ndvi = src.read(1).astype(
            "float32"
        )

        metadados = {
            "crs": str(src.crs),
            "largura": int(src.width),
            "altura": int(src.height),
            "resolucao_x": abs(
                float(src.transform.a)
            ),
            "resolucao_y": abs(
                float(src.transform.e)
            ),
            "nodata": src.nodata,
            "bounds": src.bounds,
        }

        if src.nodata is not None:
            ndvi[
                np.isclose(
                    ndvi,
                    src.nodata,
                )
            ] = np.nan

    ndvi[
        ~np.isfinite(ndvi)
    ] = np.nan

    ndvi[
        (ndvi < -1.0)
        | (ndvi > 1.0)
    ] = np.nan

    return ndvi, metadados


def obter_valores_validos(
    ndvi: np.ndarray,
) -> np.ndarray:
    """
    Retorna apenas valores NDVI válidos.
    """

    if ndvi.size == 0:
        return np.array(
            [],
            dtype="float32",
        )

    return ndvi[
        np.isfinite(ndvi)
    ]


# ============================================================
# ESTATÍSTICAS
# ============================================================

def calcular_estatisticas_ndvi_mapa(
    ndvi: np.ndarray,
) -> dict:
    """
    Calcula estatísticas descritivas do mapa selecionado.
    """

    valores = obter_valores_validos(
        ndvi
    )

    if valores.size == 0:
        return {
            "media": None,
            "mediana": None,
            "minimo": None,
            "maximo": None,
            "desvio": None,
            "pixels_validos": 0,
            "percentual_vegetacao": None,
        }

    percentual_vegetacao = (
        np.sum(valores >= 0.35)
        / valores.size
        * 100
    )

    return {
        "media": round(
            float(np.mean(valores)),
            4,
        ),
        "mediana": round(
            float(np.median(valores)),
            4,
        ),
        "minimo": round(
            float(np.min(valores)),
            4,
        ),
        "maximo": round(
            float(np.max(valores)),
            4,
        ),
        "desvio": round(
            float(np.std(valores)),
            4,
        ),
        "pixels_validos": int(
            valores.size
        ),
        "percentual_vegetacao": round(
            float(percentual_vegetacao),
            2,
        ),
    }


def classificar_ndvi_medio(
    valor: Optional[float],
) -> str:
    """
    Retorna uma classificação simples para o NDVI médio.
    """

    if valor is None:
        return "Não disponível"

    if valor < 0.20:
        return "Solo exposto ou cobertura muito baixa"

    if valor < 0.35:
        return "Vegetação baixa"

    if valor < 0.50:
        return "Vegetação moderada"

    if valor < 0.65:
        return "Vegetação saudável"

    if valor < 0.80:
        return "Vegetação densa"

    return "Vegetação muito densa"


# ============================================================
# PREPARAÇÃO PARA EXIBIÇÃO
# ============================================================

def reduzir_array_visualizacao(
    ndvi: np.ndarray,
    tamanho_maximo: int = 1200,
) -> np.ndarray:
    """
    Reduz um raster grande apenas para apresentação.

    O arquivo original não é modificado.
    """

    altura, largura = ndvi.shape

    maior_dimensao = max(
        altura,
        largura,
    )

    if maior_dimensao <= tamanho_maximo:
        return ndvi

    passo = int(
        np.ceil(
            maior_dimensao
            / tamanho_maximo
        )
    )

    return ndvi[
        ::passo,
        ::passo,
    ]


def criar_colormap_ndvi():
    """
    Cria o mapa de cores categorizado do NDVI.
    """

    cmap = mcolors.ListedColormap(
        CORES_NDVI
    )

    norma = mcolors.BoundaryNorm(
        LIMITES_NDVI,
        cmap.N,
    )

    return cmap, norma


# ============================================================
# EXIBIÇÃO DO MAPA
# ============================================================

def exibir_mapa_ndvi(
    caminho_ndvi: Path,
    titulo: str = "",
) -> None:
    """
    Exibe o mapa NDVI selecionado.
    """

    if (
        caminho_ndvi is None
        or not caminho_ndvi.exists()
    ):
        st.warning(
            "Mapa NDVI não encontrado."
        )
        return

    ndvi, _ = ler_ndvi_geotiff(
        caminho_ndvi
    )

    valores = obter_valores_validos(
        ndvi
    )

    if valores.size == 0:
        st.warning(
            "O mapa selecionado não possui pixels NDVI válidos."
        )
        return

    ndvi_visual = reduzir_array_visualizacao(
        ndvi
    )

    cmap, norma = criar_colormap_ndvi()

    fig, ax = plt.subplots(
        figsize=(11, 7.5),
        facecolor="white",
    )

    imagem = ax.imshow(
        ndvi_visual,
        cmap=cmap,
        norm=norma,
        interpolation="nearest",
    )

    titulo_mapa = (
        titulo
        if titulo
        else caminho_ndvi.name
    )

    ax.set_title(
        titulo_mapa,
        fontsize=16,
        fontweight="bold",
        color="#163A24",
        pad=18,
    )

    ax.set_axis_off()

    barra = fig.colorbar(
        imagem,
        ax=ax,
        boundaries=LIMITES_NDVI,
        ticks=LIMITES_NDVI,
        fraction=0.035,
        pad=0.03,
    )

    barra.set_label(
        "Índice de Vegetação por Diferença Normalizada",
        fontsize=10,
        color="#52605A",
        labelpad=12,
    )

    barra.ax.tick_params(
        labelsize=9,
        colors="#52605A",
    )

    fig.tight_layout()

    st.pyplot(
        fig,
        use_container_width=True,
    )

    plt.close(fig)


# ============================================================
# HISTOGRAMA
# ============================================================

def exibir_histograma_ndvi(
    caminho_ndvi: Path,
) -> None:
    """
    Exibe histograma interativo dos valores NDVI.
    """

    if (
        caminho_ndvi is None
        or not caminho_ndvi.exists()
    ):
        return

    ndvi, _ = ler_ndvi_geotiff(
        caminho_ndvi
    )

    valores = obter_valores_validos(
        ndvi
    )

    if valores.size == 0:
        return

    limite_amostra = 200_000

    if valores.size > limite_amostra:
        rng = np.random.default_rng(
            seed=42
        )

        indices = rng.choice(
            valores.size,
            size=limite_amostra,
            replace=False,
        )

        valores_plot = valores[
            indices
        ]

    else:
        valores_plot = valores

    df_histograma = pd.DataFrame({
        "NDVI": valores_plot,
    })

    figura = px.histogram(
        df_histograma,
        x="NDVI",
        nbins=60,
        range_x=[-1, 1],
        color_discrete_sequence=[
            "#2E7D4F"
        ],
    )

    figura.update_traces(
        hovertemplate=(
            "<b>Faixa NDVI:</b> %{x}<br>"
            "<b>Pixels:</b> %{y:,}"
            "<extra></extra>"
        ),
        marker_line_width=0,
    )

    figura.update_layout(
        title={
            "text": "Distribuição dos valores NDVI",
            "x": 0.01,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": "#163A24",
            },
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        bargap=0.04,
        margin={
            "l": 30,
            "r": 25,
            "t": 70,
            "b": 35,
        },
        font={
            "color": "#52605A",
        },
    )

    figura.update_xaxes(
        title="NDVI",
        gridcolor="rgba(82,96,90,0.10)",
    )

    figura.update_yaxes(
        title="Frequência de pixels",
        gridcolor="rgba(82,96,90,0.10)",
    )

    st.plotly_chart(
        figura,
        use_container_width=True,
    )


# ============================================================
# LEGENDA
# ============================================================

def gerar_html_legenda_ndvi() -> str:
    """
    Gera o HTML da legenda interpretativa do NDVI.
    """

    itens = []

    for classe in CLASSES_NDVI:
        itens.append(
            (
                '<div class="item-legenda-ndvi">'
                '<span class="cor-legenda-ndvi" '
                f'style="background:{classe["cor"]};">'
                "</span>"
                '<div class="texto-legenda-ndvi">'
                f'<strong>{classe["intervalo"]}</strong>'
                f'<span>{classe["descricao"]}</span>'
                "</div>"
                "</div>"
            )
        )

    return (
        '<div class="legenda-ndvi">'
        + "".join(itens)
        + "</div>"
    )


def exibir_legenda_ndvi() -> None:
    """
    Exibe a legenda interpretativa do NDVI.
    """

    st.html(
        gerar_html_legenda_ndvi()
    )


# ============================================================
# METADADOS
# ============================================================

def preparar_metadados_exibicao(
    caminho_ndvi: Path,
) -> pd.DataFrame:
    """
    Prepara os metadados técnicos para uma tabela recolhível.
    """

    if (
        caminho_ndvi is None
        or not caminho_ndvi.exists()
    ):
        return pd.DataFrame()

    _, metadados = ler_ndvi_geotiff(
        caminho_ndvi
    )

    registros = [
        {
            "Informação": "Arquivo",
            "Valor": caminho_ndvi.name,
        },
        {
            "Informação": "CRS",
            "Valor": metadados["crs"],
        },
        {
            "Informação": "Dimensão",
            "Valor": (
                f'{metadados["largura"]} × '
                f'{metadados["altura"]} pixels'
            ),
        },
        {
            "Informação": "Resolução espacial",
            "Valor": (
                f'{metadados["resolucao_x"]:.2f} × '
                f'{metadados["resolucao_y"]:.2f}'
            ),
        },
        {
            "Informação": "NoData",
            "Valor": str(
                metadados["nodata"]
            ),
        },
    ]

    return pd.DataFrame(
        registros
    )