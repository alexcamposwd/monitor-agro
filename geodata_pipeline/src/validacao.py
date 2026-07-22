"""
validacao.py

Validação simples das imagens inventariadas.

Nesta primeira versão, o módulo verifica:
- se os arquivos existem;
- se os arquivos podem ser abertos com rasterio;
- se B04, B08 e SCL possuem dimensões compatíveis.

Projeto simples:
- sem POO;
- sem classes;
- apenas funções.
"""

from pathlib import Path

import pandas as pd
import rasterio

from geodata_pipeline.src.utilitarios import (
    arquivo_existe,
    imprimir_sucesso,
    imprimir_aviso,
    imprimir_erro,
)


def validar_existencia_arquivo(caminho: str) -> bool:
    """
    Verifica se um arquivo existe.
    """

    return arquivo_existe(Path(caminho))


def obter_dimensoes_raster(caminho: str) -> tuple:
    """
    Retorna largura e altura de um raster.
    """

    with rasterio.open(caminho) as src:
        return src.width, src.height


def validar_raster_abre(caminho: str) -> bool:
    """
    Verifica se o raster pode ser aberto.
    """

    try:
        with rasterio.open(caminho):
            return True
    except Exception:
        return False


def validar_linha_inventario(linha: pd.Series) -> dict:
    """
    Valida uma linha do inventário.
    """

    id_imagem = linha["id_imagem"]

    caminho_b04 = linha["caminho_b04"]
    caminho_b08 = linha["caminho_b08"]
    caminho_scl = linha["caminho_scl"]

    mensagens = []
    valido = True

    for nome_banda, caminho in {
        "B04": caminho_b04,
        "B08": caminho_b08,
        "SCL": caminho_scl,
    }.items():
        if not validar_existencia_arquivo(caminho):
            valido = False
            mensagens.append(f"{nome_banda} não encontrada")
            continue

        if not validar_raster_abre(caminho):
            valido = False
            mensagens.append(f"{nome_banda} não abriu com rasterio")

    if valido:
        try:
            dim_b04 = obter_dimensoes_raster(caminho_b04)
            dim_b08 = obter_dimensoes_raster(caminho_b08)
            dim_scl = obter_dimensoes_raster(caminho_scl)

            if dim_b04 != dim_b08:
                valido = False
                mensagens.append("B04 e B08 possuem dimensões diferentes")

            if dim_b04 != dim_scl:
                valido = False
                mensagens.append("B04 e SCL possuem dimensões diferentes")

        except Exception as erro:
            valido = False
            mensagens.append(f"Erro ao verificar dimensões: {erro}")

    if not mensagens:
        mensagens.append("Imagem válida")

    return {
        "id_imagem": id_imagem,
        "safra": linha["safra"],
        "data": linha["data"],
        "imagem_valida": valido,
        "mensagem_validacao": " | ".join(mensagens),
    }


def validar_inventario(df_inventario: pd.DataFrame) -> pd.DataFrame:
    """
    Valida todas as imagens do inventário.
    """

    if df_inventario.empty:
        imprimir_aviso("Inventário vazio. Nada para validar.")
        return pd.DataFrame()

    resultados = []

    for _, linha in df_inventario.iterrows():
        resultado = validar_linha_inventario(linha)
        resultados.append(resultado)

    df_validacao = pd.DataFrame(resultados)

    total = len(df_validacao)
    validas = df_validacao["imagem_valida"].sum()
    invalidas = total - validas

    imprimir_sucesso(f"Validação concluída. Total: {total}")
    imprimir_sucesso(f"Imagens válidas: {validas}")

    if invalidas > 0:
        imprimir_aviso(f"Imagens inválidas: {invalidas}")

    return df_validacao


def executar_validacao(df_inventario: pd.DataFrame) -> pd.DataFrame:
    """
    Executa a validação do inventário.
    """

    imprimir_sucesso("Iniciando validação das imagens.")

    df_validacao = validar_inventario(df_inventario)

    return df_validacao