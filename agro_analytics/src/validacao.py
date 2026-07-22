"""
validacao.py

Validação dos dados de entrada do Produto 2: Agro Analytics.

Este módulo verifica se os arquivos gerados pelo Produto 1 possuem
a estrutura mínima necessária para as análises.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

import pandas as pd


COLUNAS_OBRIGATORIAS_INVENTARIO = [
    "id_imagem",
    "safra",
    "data",
    "caminho_b04",
    "caminho_b08",
    "caminho_scl",
    "imagem_completa",
]


COLUNAS_OBRIGATORIAS_RELATORIO = [
    "safra",
    "total_arquivos",
    "total_datas",
    "total_imagens_completas",
    "total_imagens_incompletas",
]


def validar_colunas(
    df: pd.DataFrame,
    colunas_obrigatorias: list,
    nome_dataframe: str,
) -> bool:
    """
    Verifica se um DataFrame possui todas as colunas obrigatórias.
    """

    colunas_ausentes = []

    for coluna in colunas_obrigatorias:
        if coluna not in df.columns:
            colunas_ausentes.append(coluna)

    if colunas_ausentes:
        print(f"[ERRO] {nome_dataframe}: colunas ausentes: {colunas_ausentes}")
        return False

    print(f"[OK] {nome_dataframe}: colunas obrigatórias encontradas.")
    return True


def validar_dataframe_vazio(
    df: pd.DataFrame,
    nome_dataframe: str,
) -> bool:
    """
    Verifica se um DataFrame está vazio.
    """

    if df.empty:
        print(f"[ERRO] {nome_dataframe}: DataFrame vazio.")
        return False

    print(f"[OK] {nome_dataframe}: possui {len(df)} linhas.")
    return True


def validar_datas_inventario(df_inventario: pd.DataFrame) -> bool:
    """
    Valida se a coluna data pode ser convertida para datetime.
    """

    try:
        pd.to_datetime(df_inventario["data"])
        print("[OK] Inventário: coluna data válida.")
        return True

    except Exception as erro:
        print(f"[ERRO] Inventário: problema na coluna data: {erro}")
        return False


def validar_duplicidades_inventario(df_inventario: pd.DataFrame) -> bool:
    """
    Verifica se existem IDs de imagem duplicados.
    """

    duplicados = df_inventario["id_imagem"].duplicated().sum()

    if duplicados > 0:
        print(f"[ERRO] Inventário: {duplicados} id_imagem duplicados.")
        return False

    print("[OK] Inventário: sem duplicidades em id_imagem.")
    return True


def validar_imagens_completas(df_inventario: pd.DataFrame) -> bool:
    """
    Verifica se existem imagens completas disponíveis.
    """

    total_completas = df_inventario["imagem_completa"].sum()

    if total_completas == 0:
        print("[ERRO] Inventário: nenhuma imagem completa encontrada.")
        return False

    print(f"[OK] Inventário: {total_completas} imagens completas.")
    return True


def validar_consistencia_relatorio(
    df_inventario: pd.DataFrame,
    df_relatorio: pd.DataFrame,
) -> bool:
    """
    Verifica se o total de datas do relatório bate com o inventário.
    """

    total_datas_inventario = len(df_inventario)
    total_datas_relatorio = df_relatorio["total_datas"].sum()

    if total_datas_inventario != total_datas_relatorio:
        print("[ERRO] Relatório: total de datas diferente do inventário.")
        print(f"Inventário: {total_datas_inventario}")
        print(f"Relatório: {total_datas_relatorio}")
        return False

    print("[OK] Relatório: total de datas consistente com inventário.")
    return True


def validar_dados_entrada(dados: dict) -> bool:
    """
    Executa todas as validações dos dados de entrada.
    """

    print("\n=== VALIDANDO DADOS DE ENTRADA ===\n")

    df_inventario = dados["inventario"]
    df_relatorio = dados["relatorio_safras"]

    validacoes = []

    validacoes.append(
        validar_dataframe_vazio(df_inventario, "Inventário")
    )

    validacoes.append(
        validar_dataframe_vazio(df_relatorio, "Relatório de safras")
    )

    validacoes.append(
        validar_colunas(
            df=df_inventario,
            colunas_obrigatorias=COLUNAS_OBRIGATORIAS_INVENTARIO,
            nome_dataframe="Inventário",
        )
    )

    validacoes.append(
        validar_colunas(
            df=df_relatorio,
            colunas_obrigatorias=COLUNAS_OBRIGATORIAS_RELATORIO,
            nome_dataframe="Relatório de safras",
        )
    )

    validacoes.append(
        validar_datas_inventario(df_inventario)
    )

    validacoes.append(
        validar_duplicidades_inventario(df_inventario)
    )

    validacoes.append(
        validar_imagens_completas(df_inventario)
    )

    validacoes.append(
        validar_consistencia_relatorio(
            df_inventario=df_inventario,
            df_relatorio=df_relatorio,
        )
    )

    tudo_ok = all(validacoes)

    if tudo_ok:
        print("\n[OK] Dados de entrada validados com sucesso.")
    else:
        print("\n[ERRO] Existem problemas nos dados de entrada.")

    return tudo_ok