"""
teste_diferenca_ndvi.py

Teste de integração do recurso de diferença NDVI.

O teste utiliza dois mapas NDVI reais já processados.

Valida:

- localização dos rasters;
- leitura dos arquivos;
- compatibilidade espacial;
- cálculo da diferença;
- classificação dos pixels;
- soma das classes;
- geração dos GeoTIFFs;
- geração do resumo CSV;
- consistência dos metadados de saída.

Execução:

python -m geodata_pipeline.testes.teste_diferenca_ndvi

A safra e as datas podem ser ajustadas nas constantes abaixo.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

from geodata_pipeline.src.diferenca_ndvi import (
    CLASSE_AUMENTO,
    CLASSE_ESTAVEL,
    CLASSE_NODATA,
    CLASSE_REDUCAO,
    gerar_diferenca_ndvi,
    localizar_mapa_ndvi,
)


# ============================================================
# CONFIGURAÇÃO DO TESTE
# ============================================================

SAFRA_TESTE = "2024_25"

DATA_INICIAL_TESTE = "2024-10-02"

DATA_FINAL_TESTE = "2025-05-17"

LIMIAR_ESTABILIDADE_TESTE = 0.10


# ============================================================
# VALIDAÇÕES AUXILIARES
# ============================================================

def validar_arquivo_existente(
    caminho: Path,
    descricao: str,
) -> None:
    """
    Valida se um arquivo foi criado.
    """

    assert caminho is not None, (
        f"Caminho ausente: {descricao}"
    )

    assert caminho.exists(), (
        f"Arquivo não encontrado: {descricao}\n"
        f"Caminho: {caminho}"
    )

    assert caminho.is_file(), (
        f"O caminho não representa um arquivo: {caminho}"
    )

    assert caminho.stat().st_size > 0, (
        f"Arquivo vazio: {caminho}"
    )


def validar_raster_diferenca(
    caminho: Path,
) -> None:
    """
    Valida o GeoTIFF contínuo da diferença.
    """

    validar_arquivo_existente(
        caminho,
        "raster contínuo da diferença",
    )

    with rasterio.open(
        caminho
    ) as src:
        assert src.count == 1, (
            "O raster de diferença deve possuir uma banda."
        )

        assert src.dtypes[0] == "float32", (
            "O raster de diferença deve usar float32."
        )

        assert src.nodata is not None, (
            "O raster de diferença deve possuir NoData."
        )

        array = src.read(1)

        mascara_valida = (
            array != src.nodata
        )

        valores = array[
            mascara_valida
        ]

        assert valores.size > 0, (
            "Raster de diferença sem pixels válidos."
        )

        assert np.isfinite(
            valores
        ).all(), (
            "O raster de diferença possui valores não finitos."
        )

        assert (
            valores.min() >= -2.0
        ), (
            "Diferença menor que o limite teórico -2."
        )

        assert (
            valores.max() <= 2.0
        ), (
            "Diferença maior que o limite teórico 2."
        )


def validar_raster_classificacao(
    caminho: Path,
) -> None:
    """
    Valida o GeoTIFF categórico da diferença.
    """

    validar_arquivo_existente(
        caminho,
        "raster de classificação",
    )

    with rasterio.open(
        caminho
    ) as src:
        assert src.count == 1, (
            "O raster classificado deve possuir uma banda."
        )

        assert src.dtypes[0] == "uint8", (
            "O raster classificado deve usar uint8."
        )

        array = src.read(1)

        classes = set(
            np.unique(array).tolist()
        )

        classes_permitidas = {
            CLASSE_NODATA,
            CLASSE_REDUCAO,
            CLASSE_ESTAVEL,
            CLASSE_AUMENTO,
        }

        assert classes.issubset(
            classes_permitidas
        ), (
            "Classes inválidas encontradas no raster: "
            f"{sorted(classes)}"
        )

        pixels_classificados = int(
            np.sum(
                array
                != CLASSE_NODATA
            )
        )

        assert pixels_classificados > 0, (
            "Raster sem pixels classificados."
        )


def validar_resumo_csv(
    caminho: Path,
) -> pd.DataFrame:
    """
    Valida o CSV de resumo.
    """

    validar_arquivo_existente(
        caminho,
        "resumo CSV",
    )

    df = pd.read_csv(
        caminho,
        encoding="utf-8-sig",
    )

    assert len(df) == 1, (
        "O resumo deve possuir exatamente uma linha."
    )

    colunas_obrigatorias = {
        "safra",
        "data_inicial",
        "data_final",
        "limiar_estabilidade",
        "ndvi_medio_inicial",
        "ndvi_medio_final",
        "diferenca_media",
        "pixels_comparados",
        "pixels_reducao",
        "pixels_estaveis",
        "pixels_aumento",
        "percentual_reducao",
        "percentual_estavel",
        "percentual_aumento",
    }

    colunas_ausentes = (
        colunas_obrigatorias
        - set(df.columns)
    )

    assert not colunas_ausentes, (
        "Colunas ausentes no resumo: "
        f"{sorted(colunas_ausentes)}"
    )

    linha = df.iloc[0]

    pixels_comparados = int(
        linha["pixels_comparados"]
    )

    soma_classes = (
        int(linha["pixels_reducao"])
        + int(linha["pixels_estaveis"])
        + int(linha["pixels_aumento"])
    )

    assert pixels_comparados > 0, (
        "O resumo não possui pixels comparados."
    )

    assert soma_classes == pixels_comparados, (
        "A soma das classes não corresponde "
        "aos pixels comparados."
    )

    soma_percentuais = (
        float(
            linha["percentual_reducao"]
        )
        + float(
            linha["percentual_estavel"]
        )
        + float(
            linha["percentual_aumento"]
        )
    )

    assert np.isclose(
        soma_percentuais,
        100.0,
        atol=0.02,
    ), (
        "Os percentuais das classes não totalizam 100%. "
        f"Resultado: {soma_percentuais}"
    )

    return df


def validar_compatibilidade_saidas(
    caminho_diferenca: Path,
    caminho_classificacao: Path,
) -> None:
    """
    Confirma que os rasters de saída compartilham a mesma grade.
    """

    with rasterio.open(
        caminho_diferenca
    ) as src_diferenca:
        with rasterio.open(
            caminho_classificacao
        ) as src_classificacao:
            assert (
                src_diferenca.width
                == src_classificacao.width
            ), (
                "Larguras diferentes entre os produtos."
            )

            assert (
                src_diferenca.height
                == src_classificacao.height
            ), (
                "Alturas diferentes entre os produtos."
            )

            assert (
                src_diferenca.crs
                == src_classificacao.crs
            ), (
                "CRS diferente entre os produtos."
            )

            assert (
                src_diferenca.transform
                == src_classificacao.transform
            ), (
                "Transformações diferentes entre os produtos."
            )


# ============================================================
# TESTE PRINCIPAL
# ============================================================

def executar_teste_diferenca_ndvi() -> None:
    """
    Executa o teste completo.
    """

    print(
        "\n===================================="
    )

    print(
        " TESTE DE INTEGRAÇÃO - DIFERENÇA NDVI "
    )

    print(
        "====================================\n"
    )

    caminho_inicial = localizar_mapa_ndvi(
        safra=SAFRA_TESTE,
        data=DATA_INICIAL_TESTE,
    )

    caminho_final = localizar_mapa_ndvi(
        safra=SAFRA_TESTE,
        data=DATA_FINAL_TESTE,
    )

    assert caminho_inicial is not None, (
        "Mapa inicial não localizado. "
        f"Safra: {SAFRA_TESTE}; "
        f"data: {DATA_INICIAL_TESTE}."
    )

    assert caminho_final is not None, (
        "Mapa final não localizado. "
        f"Safra: {SAFRA_TESTE}; "
        f"data: {DATA_FINAL_TESTE}."
    )

    print(
        f"Mapa inicial: {caminho_inicial.name}"
    )

    print(
        f"Mapa final: {caminho_final.name}"
    )

    resultado = gerar_diferenca_ndvi(
        safra=SAFRA_TESTE,
        data_inicial=(
            DATA_INICIAL_TESTE
        ),
        data_final=(
            DATA_FINAL_TESTE
        ),
        limiar_estabilidade=(
            LIMIAR_ESTABILIDADE_TESTE
        ),
        sobrescrever=True,
    )

    caminho_diferenca = resultado[
        "caminho_diferenca"
    ]

    caminho_classificacao = resultado[
        "caminho_classificacao"
    ]

    caminho_resumo = resultado[
        "caminho_resumo"
    ]

    validar_raster_diferenca(
        caminho_diferenca
    )

    validar_raster_classificacao(
        caminho_classificacao
    )

    df_resumo = validar_resumo_csv(
        caminho_resumo
    )

    validar_compatibilidade_saidas(
        caminho_diferenca=(
            caminho_diferenca
        ),
        caminho_classificacao=(
            caminho_classificacao
        ),
    )

    linha = df_resumo.iloc[0]

    print(
        "\nResultados validados:"
    )

    print(
        "Pixels comparados: "
        f"{int(linha['pixels_comparados'])}"
    )

    print(
        "Redução: "
        f"{float(linha['percentual_reducao']):.2f}%"
    )

    print(
        "Estabilidade: "
        f"{float(linha['percentual_estavel']):.2f}%"
    )

    print(
        "Aumento: "
        f"{float(linha['percentual_aumento']):.2f}%"
    )

    print(
        "Diferença média: "
        f"{float(linha['diferenca_media']):.4f}"
    )

    print(
        "\n===================================="
    )

    print(
        " TESTE DE DIFERENÇA NDVI CONCLUÍDO "
    )

    print(
        "====================================\n"
    )


if __name__ == "__main__":
    executar_teste_diferenca_ndvi()