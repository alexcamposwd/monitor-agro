"""
inventario.py

Responsável por localizar as imagens Sentinel-2 disponíveis no projeto.

O inventário trabalha em dois níveis:

1. Arquivos:
   Cada banda Sentinel-2 é um arquivo separado.

2. Aquisições/datas:
   Uma imagem completa para análise NDVI precisa ter:
   - B04
   - B08
   - SCL

Por isso, uma safra pode ter centenas de arquivos, mas um número menor
de imagens completas para processamento.

Exemplo:
13 arquivos de uma mesma data = 1 aquisição Sentinel-2.
"""

from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd

from geodata_pipeline.src.configuracoes import (
    SAFRAS,
    CAMINHO_SATELITE,
    CAMINHO_SAIDA_INVENTARIO,
)

from geodata_pipeline.src.utilitarios import (
    criar_diretorio,
    listar_arquivos_por_extensao,
    extrair_data_do_nome_arquivo,
    imprimir_sucesso,
    imprimir_aviso,
)


def identificar_banda(nome_arquivo: str) -> Optional[str]:
    """
    Identifica a banda Sentinel-2 a partir do nome do arquivo.

    Nesta versão, o inventário registra apenas as bandas necessárias
    para o primeiro pipeline:
    - B04
    - B08
    - SCL
    """

    if "_B04_" in nome_arquivo:
        return "B04"

    if "_B08_" in nome_arquivo:
        return "B08"

    if "Scene_classification_map" in nome_arquivo:
        return "SCL"

    return None


def criar_registro_vazio(safra: str, data: str) -> Dict[str, str]:
    """
    Cria um registro vazio para uma data/safra.
    """

    id_imagem = f"{safra}_{data}"

    return {
        "id_imagem": id_imagem,
        "safra": safra,
        "data": data,
        "caminho_b04": "",
        "caminho_b08": "",
        "caminho_scl": "",
        "imagem_completa": False,
    }


def inventariar_safra(safra: str) -> List[Dict[str, str]]:
    """
    Inventaria as aquisições completas de uma safra.

    Cada linha representa uma data Sentinel-2.
    """

    caminho_safra = CAMINHO_SATELITE / safra

    arquivos = listar_arquivos_por_extensao(
        caminho_pasta=caminho_safra,
        extensoes=[".tif", ".tiff"],
        recursivo=False,
    )

    registros_por_data = {}

    for arquivo in arquivos:
        nome_arquivo = arquivo.name

        data = extrair_data_do_nome_arquivo(nome_arquivo)
        banda = identificar_banda(nome_arquivo)

        if data is None or banda is None:
            continue

        if data not in registros_por_data:
            registros_por_data[data] = criar_registro_vazio(
                safra=safra,
                data=data,
            )

        if banda == "B04":
            registros_por_data[data]["caminho_b04"] = str(arquivo)

        elif banda == "B08":
            registros_por_data[data]["caminho_b08"] = str(arquivo)

        elif banda == "SCL":
            registros_por_data[data]["caminho_scl"] = str(arquivo)

    registros = []

    for registro in registros_por_data.values():
        tem_b04 = registro["caminho_b04"] != ""
        tem_b08 = registro["caminho_b08"] != ""
        tem_scl = registro["caminho_scl"] != ""

        registro["imagem_completa"] = tem_b04 and tem_b08 and tem_scl

        registros.append(registro)

    return sorted(registros, key=lambda item: item["data"])


def contar_arquivos_safra(safra: str) -> int:
    """
    Conta todos os arquivos raster de uma safra.

    Aqui entram todas as bandas:
    B01, B02, B03, B04, B05, B06, B07, B08, B8A, B09, B11, B12 e SCL.
    """

    caminho_safra = CAMINHO_SATELITE / safra

    arquivos = listar_arquivos_por_extensao(
        caminho_pasta=caminho_safra,
        extensoes=[".tif", ".tiff"],
        recursivo=False,
    )

    return len(arquivos)


def gerar_inventario() -> pd.DataFrame:
    """
    Gera o inventário completo de todas as safras.
    """

    todos_registros = []

    for safra in SAFRAS:
        registros_safra = inventariar_safra(safra)
        todos_registros.extend(registros_safra)

        imprimir_sucesso(
            f"Safra {safra}: {len(registros_safra)} datas encontradas."
        )

    df_inventario = pd.DataFrame(todos_registros)

    if df_inventario.empty:
        imprimir_aviso("Nenhuma imagem foi encontrada no inventário.")
        return df_inventario

    df_inventario = df_inventario.sort_values(
        by=["safra", "data"]
    ).reset_index(drop=True)

    return df_inventario


def gerar_relatorio_conferencia(df_inventario: pd.DataFrame) -> pd.DataFrame:
    """
    Gera relatório de conferência por safra.

    Campos:
    - total_arquivos
    - total_datas
    - total_imagens_completas
    - total_imagens_incompletas
    """

    registros = []

    for safra in SAFRAS:
        df_safra = df_inventario[df_inventario["safra"] == safra]

        total_arquivos = contar_arquivos_safra(safra)
        total_datas = len(df_safra)

        if df_safra.empty:
            total_imagens_completas = 0
            total_imagens_incompletas = 0
        else:
            total_imagens_completas = int(df_safra["imagem_completa"].sum())
            total_imagens_incompletas = int(total_datas - total_imagens_completas)

        registros.append({
            "safra": safra,
            "total_arquivos": total_arquivos,
            "total_datas": total_datas,
            "total_imagens_completas": total_imagens_completas,
            "total_imagens_incompletas": total_imagens_incompletas,
        })

    return pd.DataFrame(registros)


def salvar_inventario(df_inventario: pd.DataFrame) -> Path:
    """
    Salva o inventário em CSV.
    """

    criar_diretorio(CAMINHO_SAIDA_INVENTARIO)

    caminho_saida = CAMINHO_SAIDA_INVENTARIO / "inventario_sentinel.csv"

    df_inventario.to_csv(
        caminho_saida,
        index=False,
        encoding="utf-8-sig",
    )

    imprimir_sucesso(f"Inventário salvo em: {caminho_saida}")

    return caminho_saida


def salvar_relatorio_conferencia(df_relatorio: pd.DataFrame) -> Path:
    """
    Salva o relatório de conferência por safra.
    """

    criar_diretorio(CAMINHO_SAIDA_INVENTARIO)

    caminho_saida = CAMINHO_SAIDA_INVENTARIO / "relatorio_conferencia_safras.csv"

    df_relatorio.to_csv(
        caminho_saida,
        index=False,
        encoding="utf-8-sig",
    )

    imprimir_sucesso(f"Relatório de conferência salvo em: {caminho_saida}")

    return caminho_saida


def imprimir_resumo_conferencia(df_relatorio: pd.DataFrame) -> None:
    """
    Exibe o resumo de conferência no terminal.
    """

    print("\nResumo de conferência por safra:")
    print(df_relatorio.to_string(index=False))


def executar_inventario() -> pd.DataFrame:
    """
    Executa o processo completo de inventário.
    """

    imprimir_sucesso("Iniciando inventário das imagens Sentinel-2.")

    df_inventario = gerar_inventario()

    if df_inventario.empty:
        return df_inventario

    salvar_inventario(df_inventario)

    df_relatorio = gerar_relatorio_conferencia(df_inventario)
    salvar_relatorio_conferencia(df_relatorio)
    imprimir_resumo_conferencia(df_relatorio)

    total_arquivos = int(df_relatorio["total_arquivos"].sum())
    total_datas = int(df_relatorio["total_datas"].sum())
    total_completas = int(df_relatorio["total_imagens_completas"].sum())
    total_incompletas = int(df_relatorio["total_imagens_incompletas"].sum())

    imprimir_sucesso(f"Total de arquivos raster: {total_arquivos}")
    imprimir_sucesso(f"Total de datas/aquisições: {total_datas}")
    imprimir_sucesso(f"Total de imagens completas: {total_completas}")

    if total_incompletas > 0:
        imprimir_aviso(f"Total de imagens incompletas: {total_incompletas}")

    return df_inventario