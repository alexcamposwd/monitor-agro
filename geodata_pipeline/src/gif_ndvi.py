"""
gif_ndvi.py

Geração de uma animação GIF com a evolução mensal do NDVI
ao longo de todas as safras do projeto Monitor Agro.

Características:
- utiliza os GeoTIFFs NDVI já processados;
- seleciona uma imagem representativa por mês;
- percorre todas as safras em sequência;
- mostra safra, mês e ano abaixo do mapa;
- gera GIF contínuo;
- não recalcula NDVI;
- não modifica os GeoTIFFs originais.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

from io import BytesIO
from pathlib import Path
import re
import shutil
import tempfile

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from PIL import Image


# ============================================================
# CAMINHOS
# ============================================================

CAMINHO_RAIZ_PROJETO = Path(__file__).resolve().parents[2]

CAMINHO_DADOS_PROCESSADOS = (
    CAMINHO_RAIZ_PROJETO
    / "dados"
    / "processado"
)

CAMINHO_ANIMACOES = (
    CAMINHO_RAIZ_PROJETO
    / "dados"
    / "dashboard"
    / "animacoes"
)

ARQUIVO_GIF_NDVI = (
    CAMINHO_ANIMACOES
    / "desenvolvimento_ndvi_safras.gif"
)


# ============================================================
# SAFRAS
# ============================================================

SAFRAS = [
    "2020_21",
    "2021_22",
    "2022_23",
    "2023_24",
    "2024_25",
    "2025_26",
]


# ============================================================
# CONFIGURAÇÕES DA ANIMAÇÃO
# ============================================================

DURACAO_FRAME_MS = 1100

DURACAO_TRANSICAO_SAFRA_MS = 1800

TAMANHO_MAXIMO_RASTER = 1000

DPI_FIGURA = 110


# ============================================================
# CORES DO NDVI
# ============================================================

CORES_NDVI = [
    "#7A3E16",
    "#B7791F",
    "#E8C547",
    "#B8D467",
    "#71A95A",
    "#2E7D4F",
    "#163A24",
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


# ============================================================
# NOMES DOS MESES
# ============================================================

MESES_PORTUGUES = {
    1: "Janeiro",
    2: "Fevereiro",
    3: "Março",
    4: "Abril",
    5: "Maio",
    6: "Junho",
    7: "Julho",
    8: "Agosto",
    9: "Setembro",
    10: "Outubro",
    11: "Novembro",
    12: "Dezembro",
}


# ============================================================
# DIRETÓRIOS
# ============================================================

def criar_diretorio_saida() -> None:
    """
    Cria a pasta de saída da animação.
    """

    CAMINHO_ANIMACOES.mkdir(
        parents=True,
        exist_ok=True,
    )


def obter_pasta_ndvi_safra(
    safra: str,
) -> Path:
    """
    Retorna a pasta que contém os mapas NDVI de uma safra.
    """

    return (
        CAMINHO_DADOS_PROCESSADOS
        / safra
        / "ndvi"
    )


# ============================================================
# CATÁLOGO DOS MAPAS
# ============================================================

def listar_arquivos_ndvi(
    safra: str,
) -> list[Path]:
    """
    Lista todos os GeoTIFFs NDVI disponíveis para uma safra.
    """

    pasta = obter_pasta_ndvi_safra(
        safra
    )

    if not pasta.exists():
        return []

    arquivos = []

    arquivos.extend(
        pasta.glob("*.tif")
    )

    arquivos.extend(
        pasta.glob("*.tiff")
    )

    return sorted(
        set(arquivos)
    )


def extrair_data_nome_arquivo(
    caminho: Path,
) -> pd.Timestamp | None:
    """
    Extrai uma data no padrão YYYY-MM-DD do nome do arquivo.

    Aceita nomes como:
    - 2024-10-02_ndvi.tif
    - 2024_25_2024-10-02_ndvi.tif
    - ndvi_2024-10-02.tif
    """

    resultado = re.search(
        r"\d{4}-\d{2}-\d{2}",
        caminho.name,
    )

    if resultado is None:
        return None

    data = pd.to_datetime(
        resultado.group(),
        errors="coerce",
    )

    if pd.isna(data):
        return None

    return data


def criar_catalogo_mapas() -> pd.DataFrame:
    """
    Cria um catálogo com todos os mapas NDVI encontrados.
    """

    registros = []

    for ordem_safra, safra in enumerate(
        SAFRAS,
        start=1,
    ):
        arquivos = listar_arquivos_ndvi(
            safra
        )

        for caminho in arquivos:
            data = extrair_data_nome_arquivo(
                caminho
            )

            if data is None:
                continue

            registros.append({
                "safra": safra,
                "ordem_safra": ordem_safra,
                "data": data,
                "ano": int(data.year),
                "mes": int(data.month),
                "dia": int(data.day),
                "caminho": caminho,
            })

    if not registros:
        return pd.DataFrame()

    return (
        pd.DataFrame(registros)
        .sort_values(
            by=[
                "ordem_safra",
                "data",
            ]
        )
        .reset_index(drop=True)
    )


# ============================================================
# SELEÇÃO DE UMA IMAGEM POR MÊS
# ============================================================

def selecionar_imagem_representativa_mes(
    df_mes: pd.DataFrame,
) -> pd.Series:
    """
    Seleciona a imagem cuja data está mais próxima do dia 15.

    Isso evita escolher arbitrariamente a primeira ou a última
    aquisição do mês.
    """

    df = df_mes.copy()

    df["distancia_dia_15"] = (
        df["dia"] - 15
    ).abs()

    df = df.sort_values(
        by=[
            "distancia_dia_15",
            "data",
        ]
    )

    return df.iloc[0]


def selecionar_mapas_mensais(
    df_catalogo: pd.DataFrame,
) -> pd.DataFrame:
    """
    Seleciona apenas uma imagem NDVI por mês dentro de cada safra.
    """

    if df_catalogo.empty:
        return pd.DataFrame()

    registros = []

    grupos = df_catalogo.groupby(
        [
            "safra",
            "ordem_safra",
            "ano",
            "mes",
        ],
        sort=True,
    )

    for _, df_mes in grupos:
        linha = selecionar_imagem_representativa_mes(
            df_mes
        )

        registros.append(
            linha.to_dict()
        )

    return (
        pd.DataFrame(registros)
        .sort_values(
            by=[
                "ordem_safra",
                "data",
            ]
        )
        .reset_index(drop=True)
    )


# ============================================================
# LEITURA DOS RASTERS
# ============================================================

def ler_ndvi(
    caminho: Path,
) -> np.ndarray:
    """
    Lê um GeoTIFF NDVI e converte pixels inválidos para NaN.
    """

    with rasterio.open(
        caminho
    ) as src:
        ndvi = src.read(
            1
        ).astype(
            "float32"
        )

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

    return ndvi


def reduzir_raster_visualizacao(
    ndvi: np.ndarray,
) -> np.ndarray:
    """
    Reduz rasters grandes apenas para a renderização do GIF.

    O GeoTIFF original não é alterado.
    """

    altura, largura = ndvi.shape

    maior_dimensao = max(
        altura,
        largura,
    )

    if maior_dimensao <= TAMANHO_MAXIMO_RASTER:
        return ndvi

    passo = int(
        np.ceil(
            maior_dimensao
            / TAMANHO_MAXIMO_RASTER
        )
    )

    return ndvi[
        ::passo,
        ::passo,
    ]


# ============================================================
# ESTATÍSTICAS
# ============================================================

def calcular_ndvi_medio(
    ndvi: np.ndarray,
) -> float | None:
    """
    Calcula o NDVI médio dos pixels válidos.
    """

    valores = ndvi[
        np.isfinite(ndvi)
    ]

    if valores.size == 0:
        return None

    return float(
        np.mean(valores)
    )


# ============================================================
# MAPA DE CORES
# ============================================================

def criar_colormap_ndvi():
    """
    Cria o mapa de cores categorizado usado no GIF.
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
# CRIAÇÃO DOS FRAMES
# ============================================================

def formatar_safra(
    safra: str,
) -> str:
    """
    Converte 2024_25 para 2024/25.
    """

    return safra.replace(
        "_",
        "/",
    )


def criar_frame(
    ndvi: np.ndarray,
    safra: str,
    data: pd.Timestamp,
    primeira_imagem_safra: bool,
) -> tuple[Image.Image, int]:
    """
    Cria uma imagem PIL correspondente a um frame do GIF.

    Returns
    -------
    tuple
        Imagem PIL e duração do frame em milissegundos.
    """

    ndvi_visual = reduzir_raster_visualizacao(
        ndvi
    )

    cmap, norma = criar_colormap_ndvi()

    fig, ax = plt.subplots(
        figsize=(7.4, 7.4),
        facecolor="white",
    )

    imagem = ax.imshow(
        ndvi_visual,
        cmap=cmap,
        norm=norma,
        interpolation="nearest",
    )

    ax.set_axis_off()

    ax.set_title(
        "Desenvolvimento Temporal do NDVI",
        fontsize=17,
        fontweight="bold",
        color="#163A24",
        pad=16,
    )

    barra = fig.colorbar(
        imagem,
        ax=ax,
        boundaries=LIMITES_NDVI,
        ticks=LIMITES_NDVI,
        fraction=0.040,
        pad=0.025,
    )

    barra.set_label(
        "NDVI",
        fontsize=10,
        color="#52605A",
    )

    barra.ax.tick_params(
        labelsize=8,
        colors="#52605A",
    )

    ndvi_medio = calcular_ndvi_medio(
        ndvi
    )

    mes = MESES_PORTUGUES[
        int(data.month)
    ]

    safra_texto = formatar_safra(
        safra
    )

    fig.text(
        0.5,
        0.075,
        f"Safra {safra_texto}",
        ha="center",
        va="center",
        fontsize=16,
        fontweight="bold",
        color="#163A24",
    )

    fig.text(
        0.5,
        0.045,
        f"{mes} de {data.year}",
        ha="center",
        va="center",
        fontsize=12,
        color="#52605A",
    )

    if ndvi_medio is not None:
        fig.text(
            0.5,
            0.018,
            f"NDVI médio: {ndvi_medio:.4f}",
            ha="center",
            va="center",
            fontsize=10,
            color="#2E7D4F",
        )

    fig.tight_layout(
        rect=[
            0.02,
            0.10,
            0.98,
            0.96,
        ]
    )

    memoria = BytesIO()

    fig.savefig(
        memoria,
        format="png",
        dpi=DPI_FIGURA,
        bbox_inches="tight",
        facecolor="white",
    )

    plt.close(
        fig
    )

    memoria.seek(
        0
    )

    frame = Image.open(
        memoria
    ).convert(
        "RGB"
    )

    frame_carregado = frame.copy()

    frame.close()
    memoria.close()

    duracao = (
        DURACAO_TRANSICAO_SAFRA_MS
        if primeira_imagem_safra
        else DURACAO_FRAME_MS
    )

    return (
        frame_carregado,
        duracao,
    )


def criar_frames_animacao(
    df_mapas_mensais: pd.DataFrame,
) -> tuple[list[Image.Image], list[int]]:
    """
    Cria todos os frames da animação.
    """

    frames = []
    duracoes = []

    safra_anterior = None

    total = len(
        df_mapas_mensais
    )

    for posicao, linha in df_mapas_mensais.iterrows():
        safra = str(
            linha["safra"]
        )

        caminho = Path(
            linha["caminho"]
        )

        data = pd.to_datetime(
            linha["data"]
        )

        primeira_imagem_safra = (
            safra != safra_anterior
        )

        print(
            f"[FRAME] {posicao + 1}/{total} "
            f"- Safra {safra} "
            f"- {data.strftime('%Y-%m-%d')}"
        )

        try:
            ndvi = ler_ndvi(
                caminho
            )

            valores_validos = ndvi[
                np.isfinite(ndvi)
            ]

            if valores_validos.size == 0:
                print(
                    f"[AVISO] Sem pixels válidos: {caminho.name}"
                )
                continue

            frame, duracao = criar_frame(
                ndvi=ndvi,
                safra=safra,
                data=data,
                primeira_imagem_safra=(
                    primeira_imagem_safra
                ),
            )

            frames.append(
                frame
            )

            duracoes.append(
                duracao
            )

            safra_anterior = safra

        except Exception as erro:
            print(
                f"[ERRO] Não foi possível criar frame "
                f"para {caminho.name}: {erro}"
            )

    return frames, duracoes


# ============================================================
# SALVAMENTO DO GIF
# ============================================================

def salvar_gif(
    frames: list[Image.Image],
    duracoes: list[int],
) -> Path:
    """
    Salva os frames como GIF contínuo.
    """

    if not frames:
        raise ValueError(
            "Nenhum frame válido foi criado."
        )

    criar_diretorio_saida()

    primeiro_frame = frames[0]

    demais_frames = frames[1:]

    primeiro_frame.save(
        ARQUIVO_GIF_NDVI,
        save_all=True,
        append_images=demais_frames,
        duration=duracoes,
        loop=0,
        optimize=True,
        disposal=2,
    )

    for frame in frames:
        frame.close()

    print(
        "\n[OK] GIF criado em:"
    )

    print(
        ARQUIVO_GIF_NDVI
    )

    return ARQUIVO_GIF_NDVI


# ============================================================
# RELATÓRIO
# ============================================================

def exibir_resumo_catalogo(
    df_mapas_mensais: pd.DataFrame,
) -> None:
    """
    Exibe o número de frames selecionados por safra.
    """

    if df_mapas_mensais.empty:
        return

    resumo = (
        df_mapas_mensais
        .groupby("safra")
        .size()
        .reset_index(
            name="total_meses"
        )
    )

    print(
        "\nImagens mensais selecionadas:"
    )

    print(
        resumo.to_string(
            index=False
        )
    )


# ============================================================
# EXECUÇÃO PRINCIPAL
# ============================================================

def gerar_gif_ndvi_safras() -> Path | None:
    """
    Executa todo o processo de geração do GIF.
    """

    print(
        "\n=== GERANDO GIF TEMPORAL DO NDVI ===\n"
    )

    df_catalogo = criar_catalogo_mapas()

    if df_catalogo.empty:
        print(
            "[ERRO] Nenhum mapa NDVI foi encontrado."
        )
        return None

    df_mapas_mensais = selecionar_mapas_mensais(
        df_catalogo
    )

    if df_mapas_mensais.empty:
        print(
            "[ERRO] Nenhum mapa mensal pôde ser selecionado."
        )
        return None

    exibir_resumo_catalogo(
        df_mapas_mensais
    )

    frames, duracoes = criar_frames_animacao(
        df_mapas_mensais
    )

    caminho_gif = salvar_gif(
        frames=frames,
        duracoes=duracoes,
    )

    print(
        "\n=== GIF NDVI CONCLUÍDO ===\n"
    )

    return caminho_gif