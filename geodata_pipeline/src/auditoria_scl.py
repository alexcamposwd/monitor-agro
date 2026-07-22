"""
auditoria_scl.py

Auditoria dos arquivos Scene Classification Layer utilizados pelo projeto.

O objetivo é verificar se os arquivos SCL disponíveis são realmente
rasters categóricos oficiais do Sentinel-2 L2A ou imagens visualizadas
e normalizadas.

Este módulo não altera os arquivos e não aprova ou rejeita imagens.

Saídas:

- dados/processado/qualidade/auditoria_scl.csv
- dados/processado/qualidade/resumo_auditoria_scl.csv

Regras:
- programação estruturada;
- sem POO;
- apenas funções;
- leitura por amostragem para reduzir uso de memória.
"""

from pathlib import Path
from typing import Any, Optional

import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling

from geodata_pipeline.src.inventario import executar_inventario


# ============================================================
# CAMINHOS
# ============================================================

CAMINHO_RAIZ_PROJETO = Path(__file__).resolve().parents[2]

CAMINHO_QUALIDADE = (
    CAMINHO_RAIZ_PROJETO
    / "dados"
    / "processado"
    / "qualidade"
)

ARQUIVO_AUDITORIA_SCL = (
    CAMINHO_QUALIDADE
    / "auditoria_scl.csv"
)

ARQUIVO_RESUMO_AUDITORIA_SCL = (
    CAMINHO_QUALIDADE
    / "resumo_auditoria_scl.csv"
)


# ============================================================
# CONSTANTES
# ============================================================

CLASSES_SCL_OFICIAIS = set(range(12))

CLASSES_ATMOSFERICAS_SCL = {
    0,   # No Data
    1,   # Saturated or defective
    2,   # Dark area pixels
    3,   # Cloud shadows
    8,   # Clouds medium probability
    9,   # Clouds high probability
    10,  # Thin cirrus
    11,  # Snow or ice
}

CLASSES_VALIDAS_SCL = {
    4,  # Vegetation
    5,  # Bare soil
    6,  # Water
    7,  # Unclassified
}

TAMANHO_MAXIMO_AMOSTRA = 600


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def criar_diretorio_saida() -> None:
    """
    Cria a pasta de resultados de qualidade.
    """

    CAMINHO_QUALIDADE.mkdir(
        parents=True,
        exist_ok=True,
    )


def caminho_valido(
    caminho: Any,
) -> bool:
    """
    Verifica se um valor representa um arquivo existente.
    """

    if caminho is None:
        return False

    if pd.isna(caminho):
        return False

    texto = str(caminho).strip()

    if not texto:
        return False

    return Path(texto).exists()


def converter_valores_para_texto(
    valores: np.ndarray,
    limite: int = 30,
) -> str:
    """
    Converte valores únicos em texto para salvar no CSV.
    """

    if valores.size == 0:
        return ""

    valores_ordenados = np.sort(valores)

    valores_limitados = valores_ordenados[:limite]

    textos = []

    for valor in valores_limitados:
        if np.isclose(valor, round(float(valor))):
            textos.append(str(int(round(float(valor)))))
        else:
            textos.append(f"{float(valor):.8f}")

    resultado = " | ".join(textos)

    if valores_ordenados.size > limite:
        resultado += " | ..."

    return resultado


def valores_sao_inteiros(
    valores: np.ndarray,
    tolerancia: float = 1e-6,
) -> bool:
    """
    Verifica se todos os valores estão próximos de números inteiros.
    """

    if valores.size == 0:
        return False

    return bool(
        np.all(
            np.isclose(
                valores,
                np.round(valores),
                atol=tolerancia,
            )
        )
    )


def valores_dentro_classes_oficiais(
    valores: np.ndarray,
) -> bool:
    """
    Verifica se todos os valores pertencem às classes SCL de 0 a 11.
    """

    if valores.size == 0:
        return False

    if not valores_sao_inteiros(valores):
        return False

    valores_inteiros = set(
        np.round(valores)
        .astype(int)
        .tolist()
    )

    return valores_inteiros.issubset(
        CLASSES_SCL_OFICIAIS
    )


def valores_normalizados(
    valores: np.ndarray,
) -> bool:
    """
    Verifica se os valores parecem estar normalizados entre 0 e 1.
    """

    if valores.size == 0:
        return False

    minimo = float(np.nanmin(valores))
    maximo = float(np.nanmax(valores))

    possui_decimais = not valores_sao_inteiros(
        valores
    )

    return (
        minimo >= 0.0
        and maximo <= 1.0
        and possui_decimais
    )


def classificar_formato_scl(
    valores: np.ndarray,
    quantidade_bandas: int,
) -> str:
    """
    Classifica o formato aparente do arquivo SCL.
    """

    if quantidade_bandas > 1:
        return "VISUALIZACAO_MULTIBANDA"

    if valores.size == 0:
        return "SEM_DADOS"

    if valores_dentro_classes_oficiais(
        valores
    ):
        return "SCL_CATEGORICO_OFICIAL"

    if valores_normalizados(
        valores
    ):
        return "SCL_NORMALIZADO"

    return "FORMATO_DESCONHECIDO"


# ============================================================
# LEITURA POR AMOSTRAGEM
# ============================================================

def calcular_dimensao_amostra(
    largura: int,
    altura: int,
) -> tuple[int, int]:
    """
    Define as dimensões da amostra preservando a proporção.
    """

    maior_dimensao = max(
        largura,
        altura,
    )

    if maior_dimensao <= TAMANHO_MAXIMO_AMOSTRA:
        return largura, altura

    fator = (
        TAMANHO_MAXIMO_AMOSTRA
        / maior_dimensao
    )

    largura_amostra = max(
        1,
        int(largura * fator),
    )

    altura_amostra = max(
        1,
        int(altura * fator),
    )

    return (
        largura_amostra,
        altura_amostra,
    )


def ler_amostra_scl(
    caminho_scl: Path,
) -> tuple[np.ndarray, dict]:
    """
    Lê uma amostra reduzida do arquivo SCL.
    """

    with rasterio.open(
        caminho_scl
    ) as src:
        largura_amostra, altura_amostra = (
            calcular_dimensao_amostra(
                largura=src.width,
                altura=src.height,
            )
        )

        amostra = src.read(
            1,
            out_shape=(
                altura_amostra,
                largura_amostra,
            ),
            resampling=Resampling.nearest,
        ).astype("float64")

        metadados = {
            "dtype": str(src.dtypes[0]),
            "quantidade_bandas": int(src.count),
            "largura": int(src.width),
            "altura": int(src.height),
            "crs": str(src.crs),
            "nodata": src.nodata,
            "largura_amostra": largura_amostra,
            "altura_amostra": altura_amostra,
        }

    return amostra, metadados


def preparar_valores_validos(
    amostra: np.ndarray,
    nodata: Optional[float],
) -> tuple[np.ndarray, float]:
    """
    Remove NoData e calcula seu percentual na amostra.
    """

    total_pixels = amostra.size

    if total_pixels == 0:
        return np.array([]), 100.0

    mascara_invalida = ~np.isfinite(
        amostra
    )

    if nodata is not None:
        mascara_invalida |= np.isclose(
            amostra,
            nodata,
        )

    quantidade_invalidos = int(
        mascara_invalida.sum()
    )

    percentual_nodata = (
        quantidade_invalidos
        / total_pixels
        * 100
    )

    valores_validos = amostra[
        ~mascara_invalida
    ]

    return (
        valores_validos,
        round(
            float(percentual_nodata),
            4,
        ),
    )


# ============================================================
# AUDITORIA INDIVIDUAL
# ============================================================

def auditar_arquivo_scl(
    id_imagem: str,
    safra: str,
    data: str,
    caminho_scl: Any,
) -> dict:
    """
    Audita um único arquivo SCL.
    """

    registro_base = {
        "id_imagem": id_imagem,
        "safra": safra,
        "data": data,
        "caminho_scl": str(
            caminho_scl
            if caminho_scl is not None
            else ""
        ),
        "arquivo_existe": False,
        "formato_scl": "ARQUIVO_AUSENTE",
        "dtype": "",
        "quantidade_bandas": 0,
        "largura": 0,
        "altura": 0,
        "crs": "",
        "nodata": "",
        "valor_minimo": None,
        "valor_maximo": None,
        "quantidade_valores_unicos": 0,
        "valores_unicos_amostra": "",
        "valores_inteiros": False,
        "classes_oficiais": False,
        "normalizado_0_1": False,
        "percentual_nodata_amostra": None,
        "qualidade_atmosferica_avaliavel": False,
        "mensagem_auditoria": "",
    }

    if not caminho_valido(
        caminho_scl
    ):
        registro_base[
            "mensagem_auditoria"
        ] = "Arquivo SCL não encontrado."

        return registro_base

    caminho = Path(
        str(caminho_scl)
    )

    registro_base[
        "arquivo_existe"
    ] = True

    try:
        amostra, metadados = ler_amostra_scl(
            caminho
        )

        valores_validos, percentual_nodata = (
            preparar_valores_validos(
                amostra=amostra,
                nodata=metadados["nodata"],
            )
        )

        valores_unicos = np.unique(
            valores_validos
        )

        formato = classificar_formato_scl(
            valores=valores_unicos,
            quantidade_bandas=(
                metadados[
                    "quantidade_bandas"
                ]
            ),
        )

        classes_oficiais = (
            formato
            == "SCL_CATEGORICO_OFICIAL"
        )

        registro_base.update({
            "formato_scl": formato,
            "dtype": metadados["dtype"],
            "quantidade_bandas": (
                metadados[
                    "quantidade_bandas"
                ]
            ),
            "largura": metadados["largura"],
            "altura": metadados["altura"],
            "crs": metadados["crs"],
            "nodata": str(
                metadados["nodata"]
            ),
            "valor_minimo": (
                float(
                    np.min(valores_validos)
                )
                if valores_validos.size > 0
                else None
            ),
            "valor_maximo": (
                float(
                    np.max(valores_validos)
                )
                if valores_validos.size > 0
                else None
            ),
            "quantidade_valores_unicos": int(
                valores_unicos.size
            ),
            "valores_unicos_amostra": (
                converter_valores_para_texto(
                    valores_unicos
                )
            ),
            "valores_inteiros": (
                valores_sao_inteiros(
                    valores_unicos
                )
            ),
            "classes_oficiais": (
                classes_oficiais
            ),
            "normalizado_0_1": (
                valores_normalizados(
                    valores_unicos
                )
            ),
            "percentual_nodata_amostra": (
                percentual_nodata
            ),
            "qualidade_atmosferica_avaliavel": (
                classes_oficiais
            ),
        })

        if formato == "SCL_CATEGORICO_OFICIAL":
            mensagem = (
                "Arquivo compatível com classes "
                "categóricas oficiais do SCL."
            )

        elif formato == "SCL_NORMALIZADO":
            mensagem = (
                "Arquivo possui valores decimais "
                "normalizados entre 0 e 1."
            )

        elif formato == "VISUALIZACAO_MULTIBANDA":
            mensagem = (
                "Arquivo possui múltiplas bandas e "
                "aparenta ser uma visualização."
            )

        elif formato == "SEM_DADOS":
            mensagem = (
                "A amostra não possui pixels válidos."
            )

        else:
            mensagem = (
                "Formato não reconhecido como SCL "
                "categórico oficial."
            )

        registro_base[
            "mensagem_auditoria"
        ] = mensagem

    except Exception as erro:
        registro_base[
            "formato_scl"
        ] = "ERRO_LEITURA"

        registro_base[
            "mensagem_auditoria"
        ] = str(erro)

    return registro_base


# ============================================================
# AUDITORIA COMPLETA
# ============================================================

def auditar_inventario_scl(
    df_inventario: pd.DataFrame,
) -> pd.DataFrame:
    """
    Audita todos os arquivos SCL presentes no inventário.
    """

    if df_inventario.empty:
        return pd.DataFrame()

    coluna_scl = None

    for nome in [
        "caminho_scl",
        "scl",
    ]:
        if nome in df_inventario.columns:
            coluna_scl = nome
            break

    if coluna_scl is None:
        raise ValueError(
            "O inventário não possui uma coluna "
            "com o caminho do SCL."
        )

    registros = []

    total = len(
        df_inventario
    )

    for posicao, (
        _,
        linha,
    ) in enumerate(
        df_inventario.iterrows(),
        start=1,
    ):
        registro = auditar_arquivo_scl(
            id_imagem=str(
                linha.get(
                    "id_imagem",
                    "",
                )
            ),
            safra=str(
                linha.get(
                    "safra",
                    "",
                )
            ),
            data=str(
                linha.get(
                    "data",
                    "",
                )
            ),
            caminho_scl=linha.get(
                coluna_scl
            ),
        )

        registros.append(
            registro
        )

        print(
            f"[AUDITORIA] {posicao}/{total} "
            f"- {registro['id_imagem']} "
            f"- {registro['formato_scl']}"
        )

    return pd.DataFrame(
        registros
    )


# ============================================================
# RESUMO
# ============================================================

def gerar_resumo_auditoria(
    df_auditoria: pd.DataFrame,
) -> pd.DataFrame:
    """
    Gera resumo por formato SCL.
    """

    if df_auditoria.empty:
        return pd.DataFrame()

    resumo = (
        df_auditoria
        .groupby(
            "formato_scl",
            dropna=False,
        )
        .agg(
            total_arquivos=(
                "id_imagem",
                "count",
            ),
            arquivos_existentes=(
                "arquivo_existe",
                "sum",
            ),
            qualidade_atmosferica_avaliavel=(
                "qualidade_atmosferica_avaliavel",
                "sum",
            ),
            percentual_nodata_medio=(
                "percentual_nodata_amostra",
                "mean",
            ),
        )
        .reset_index()
    )

    total_geral = len(
        df_auditoria
    )

    resumo[
        "percentual_do_total"
    ] = (
        resumo["total_arquivos"]
        / total_geral
        * 100
    ).round(2)

    resumo[
        "percentual_nodata_medio"
    ] = resumo[
        "percentual_nodata_medio"
    ].round(4)

    return resumo


def imprimir_resumo_auditoria(
    df_auditoria: pd.DataFrame,
    df_resumo: pd.DataFrame,
) -> None:
    """
    Exibe o resumo da auditoria no terminal.
    """

    print(
        "\n=== RESUMO DA AUDITORIA SCL ===\n"
    )

    if df_resumo.empty:
        print(
            "[AVISO] Nenhum resultado disponível."
        )
        return

    print(
        df_resumo.to_string(
            index=False
        )
    )

    total = len(
        df_auditoria
    )

    total_oficiais = int(
        df_auditoria[
            "qualidade_atmosferica_avaliavel"
        ].sum()
    )

    total_nao_avaliaveis = (
        total
        - total_oficiais
    )

    print()
    print(
        f"Total auditado: {total}"
    )
    print(
        "SCL oficial avaliável: "
        f"{total_oficiais}"
    )
    print(
        "Qualidade atmosférica não avaliável: "
        f"{total_nao_avaliaveis}"
    )


# ============================================================
# EXPORTAÇÃO
# ============================================================

def salvar_auditoria(
    df_auditoria: pd.DataFrame,
    df_resumo: pd.DataFrame,
) -> None:
    """
    Salva os resultados da auditoria.
    """

    criar_diretorio_saida()

    df_auditoria.to_csv(
        ARQUIVO_AUDITORIA_SCL,
        index=False,
        encoding="utf-8-sig",
    )

    df_resumo.to_csv(
        ARQUIVO_RESUMO_AUDITORIA_SCL,
        index=False,
        encoding="utf-8-sig",
    )

    print(
        "\n[OK] Auditoria salva em:"
    )
    print(
        ARQUIVO_AUDITORIA_SCL
    )

    print(
        "\n[OK] Resumo salvo em:"
    )
    print(
        ARQUIVO_RESUMO_AUDITORIA_SCL
    )


# ============================================================
# EXECUÇÃO PRINCIPAL
# ============================================================

def executar_auditoria_scl() -> pd.DataFrame:
    """
    Executa toda a auditoria dos arquivos SCL.
    """

    print(
        "\n=== INICIANDO AUDITORIA DOS ARQUIVOS SCL ===\n"
    )

    df_inventario = executar_inventario()

    if df_inventario.empty:
        print(
            "[ERRO] O inventário está vazio."
        )

        return pd.DataFrame()

    df_auditoria = auditar_inventario_scl(
        df_inventario
    )

    df_resumo = gerar_resumo_auditoria(
        df_auditoria
    )

    salvar_auditoria(
        df_auditoria=df_auditoria,
        df_resumo=df_resumo,
    )

    imprimir_resumo_auditoria(
        df_auditoria=df_auditoria,
        df_resumo=df_resumo,
    )

    print(
        "\n=== AUDITORIA SCL CONCLUÍDA ===\n"
    )

    return df_auditoria