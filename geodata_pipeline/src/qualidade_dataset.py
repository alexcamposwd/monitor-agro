"""
qualidade_dataset.py

Gera o dataset consolidado de qualidade das imagens Sentinel-2.

A qualidade é separada em dois níveis:

1. Validade estrutural
   Verifica se a aquisição possui os arquivos necessários e pode
   seguir para o processamento.

2. Qualidade atmosférica
   Depende da existência de um Scene Classification Layer categórico
   oficial do Sentinel-2.

A auditoria atual identificou que os arquivos SCL disponíveis não são
categóricos oficiais. Portanto, a qualidade atmosférica não pode ser
avaliada de maneira confiável.

Saída:

dados/processado/qualidade/qualidade_imagens.csv

Regras:
- sem POO;
- sem classes;
- apenas funções;
- não altera imagens;
- não inventa percentuais de nuvens;
- não atribui qualidade máxima quando o SCL não é avaliável.
"""

from pathlib import Path
from typing import Any

import pandas as pd

from geodata_pipeline.src.inventario import executar_inventario


# ============================================================
# CAMINHOS
# ============================================================

CAMINHO_RAIZ_PROJETO = Path(__file__).resolve().parents[2]

CAMINHO_DADOS_PROCESSADOS = (
    CAMINHO_RAIZ_PROJETO
    / "dados"
    / "processado"
)

CAMINHO_QUALIDADE = (
    CAMINHO_DADOS_PROCESSADOS
    / "qualidade"
)

ARQUIVO_AUDITORIA_SCL = (
    CAMINHO_QUALIDADE
    / "auditoria_scl.csv"
)

ARQUIVO_QUALIDADE_IMAGENS = (
    CAMINHO_QUALIDADE
    / "qualidade_imagens.csv"
)


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def criar_diretorio_qualidade() -> None:
    """
    Cria o diretório de qualidade, caso ainda não exista.
    """

    CAMINHO_QUALIDADE.mkdir(
        parents=True,
        exist_ok=True,
    )


def converter_booleano(
    valor: Any,
) -> bool:
    """
    Converte diferentes representações para booleano.
    """

    if isinstance(valor, bool):
        return valor

    if pd.isna(valor):
        return False

    if isinstance(valor, (int, float)):
        return bool(valor)

    texto = str(valor).strip().lower()

    return texto in {
        "true",
        "1",
        "sim",
        "yes",
        "ok",
        "aprovada",
        "aprovado",
        "aceita",
        "aceito",
    }


def normalizar_data(
    serie: pd.Series,
) -> pd.Series:
    """
    Converte uma série de datas para o formato YYYY-MM-DD.
    """

    datas = pd.to_datetime(
        serie,
        errors="coerce",
    )

    return datas.dt.strftime(
        "%Y-%m-%d"
    )


def ler_auditoria_scl() -> pd.DataFrame:
    """
    Lê o arquivo produzido pela auditoria do SCL.
    """

    if not ARQUIVO_AUDITORIA_SCL.exists():
        raise FileNotFoundError(
            "Arquivo de auditoria SCL não encontrado: "
            f"{ARQUIVO_AUDITORIA_SCL}\n"
            "Execute primeiro:\n"
            "python -m geodata_pipeline.auditar_scl"
        )

    try:
        return pd.read_csv(
            ARQUIVO_AUDITORIA_SCL,
            encoding="utf-8-sig",
        )

    except pd.errors.EmptyDataError as erro:
        raise ValueError(
            "O arquivo auditoria_scl.csv está vazio."
        ) from erro


# ============================================================
# VALIDADE ESTRUTURAL
# ============================================================

def identificar_validade_estrutural(
    df_inventario: pd.DataFrame,
) -> pd.Series:
    """
    Identifica se uma aquisição está estruturalmente válida.

    Prioriza a coluna imagem_completa do inventário. Quando ela não
    estiver disponível, verifica a existência dos caminhos B04, B08 e SCL.
    """

    if "imagem_completa" in df_inventario.columns:
        return (
            df_inventario["imagem_completa"]
            .apply(converter_booleano)
        )

    colunas_caminhos = [
        "caminho_b04",
        "caminho_b08",
        "caminho_scl",
    ]

    if not all(
        coluna in df_inventario.columns
        for coluna in colunas_caminhos
    ):
        return pd.Series(
            [False] * len(df_inventario),
            index=df_inventario.index,
        )

    return (
        df_inventario[colunas_caminhos]
        .fillna("")
        .astype(str)
        .apply(
            lambda linha: all(
                valor.strip() != ""
                for valor in linha
            ),
            axis=1,
        )
    )


# ============================================================
# CONSTRUÇÃO DO DATASET
# ============================================================

def preparar_inventario_qualidade(
    df_inventario: pd.DataFrame,
) -> pd.DataFrame:
    """
    Prepara as colunas do inventário necessárias para a qualidade.
    """

    if df_inventario.empty:
        return pd.DataFrame()

    colunas_base = [
        coluna
        for coluna in [
            "id_imagem",
            "safra",
            "data",
            "imagem_completa",
            "caminho_b04",
            "caminho_b08",
            "caminho_scl",
        ]
        if coluna in df_inventario.columns
    ]

    if "id_imagem" not in colunas_base:
        raise ValueError(
            "O inventário não possui a coluna id_imagem."
        )

    df = df_inventario[
        colunas_base
    ].copy()

    df["imagem_estruturalmente_valida"] = (
        identificar_validade_estrutural(
            df_inventario
        )
    )

    if "imagem_completa" not in df.columns:
        df["imagem_completa"] = (
            df["imagem_estruturalmente_valida"]
        )

    df["imagem_completa"] = (
        df["imagem_completa"]
        .apply(converter_booleano)
    )

    if "data" in df.columns:
        df["data"] = normalizar_data(
            df["data"]
        )

    return df


def preparar_auditoria_para_merge(
    df_auditoria: pd.DataFrame,
) -> pd.DataFrame:
    """
    Seleciona e normaliza as colunas relevantes da auditoria.
    """

    if df_auditoria.empty:
        return pd.DataFrame()

    colunas = [
        coluna
        for coluna in [
            "id_imagem",
            "formato_scl",
            "arquivo_existe",
            "classes_oficiais",
            "normalizado_0_1",
            "qualidade_atmosferica_avaliavel",
            "percentual_nodata_amostra",
            "mensagem_auditoria",
        ]
        if coluna in df_auditoria.columns
    ]

    if "id_imagem" not in colunas:
        raise ValueError(
            "A auditoria SCL não possui a coluna id_imagem."
        )

    df = df_auditoria[
        colunas
    ].copy()

    colunas_booleanas = [
        "arquivo_existe",
        "classes_oficiais",
        "normalizado_0_1",
        "qualidade_atmosferica_avaliavel",
    ]

    for coluna in colunas_booleanas:
        if coluna in df.columns:
            df[coluna] = (
                df[coluna]
                .apply(converter_booleano)
            )

    return df


def definir_status_qualidade(
    linha: pd.Series,
) -> str:
    """
    Define o status oficial de qualidade de uma imagem.
    """

    estruturalmente_valida = bool(
        linha.get(
            "imagem_estruturalmente_valida",
            False,
        )
    )

    atmosfericamente_avaliavel = bool(
        linha.get(
            "qualidade_atmosferica_avaliavel",
            False,
        )
    )

    if not estruturalmente_valida:
        return "INVALIDA_ESTRUTURALMENTE"

    if not atmosfericamente_avaliavel:
        return "QUALIDADE_ATMOSFERICA_NAO_AVALIADA"

    return "QUALIDADE_ATMOSFERICA_AVALIAVEL"


def definir_mensagem_qualidade(
    linha: pd.Series,
) -> str:
    """
    Gera uma mensagem explicativa para o status da imagem.
    """

    status = linha.get(
        "status_qualidade",
        "",
    )

    formato_scl = linha.get(
        "formato_scl",
        "DESCONHECIDO",
    )

    mensagem_auditoria = linha.get(
        "mensagem_auditoria",
        "",
    )

    if status == "INVALIDA_ESTRUTURALMENTE":
        return (
            "Aquisição incompleta ou com arquivos obrigatórios ausentes."
        )

    if status == "QUALIDADE_ATMOSFERICA_NAO_AVALIADA":
        return (
            "Imagem estruturalmente válida, porém a qualidade "
            "atmosférica não pôde ser avaliada. "
            f"Formato do SCL: {formato_scl}. "
            f"{mensagem_auditoria}"
        ).strip()

    return (
        "Imagem estruturalmente válida e com SCL categórico "
        "compatível com avaliação atmosférica."
    )


def gerar_dataset_consolidado(
    df_inventario: pd.DataFrame,
    df_auditoria: pd.DataFrame,
) -> pd.DataFrame:
    """
    Consolida inventário e auditoria SCL.
    """

    df_base = preparar_inventario_qualidade(
        df_inventario
    )

    df_auditoria_merge = preparar_auditoria_para_merge(
        df_auditoria
    )

    df = df_base.merge(
        df_auditoria_merge,
        on="id_imagem",
        how="left",
    )

    valores_padrao = {
        "formato_scl": "AUDITORIA_NAO_DISPONIVEL",
        "arquivo_existe": False,
        "classes_oficiais": False,
        "normalizado_0_1": False,
        "qualidade_atmosferica_avaliavel": False,
        "mensagem_auditoria": "",
    }

    for coluna, valor_padrao in valores_padrao.items():
        if coluna not in df.columns:
            df[coluna] = valor_padrao
        else:
            df[coluna] = df[coluna].fillna(
                valor_padrao
            )

    colunas_booleanas = [
        "arquivo_existe",
        "classes_oficiais",
        "normalizado_0_1",
        "qualidade_atmosferica_avaliavel",
    ]

    for coluna in colunas_booleanas:
        df[coluna] = (
            df[coluna]
            .apply(converter_booleano)
        )

    # Percentuais atmosféricos não são inventados.
    # Permanecem vazios quando o SCL não é avaliável.
    df["percentual_nuvem"] = pd.NA
    df["percentual_sombra"] = pd.NA
    df["score_qualidade"] = pd.NA
    df["qualidade_percentual"] = pd.NA
    df["percentual_pixel_util"] = pd.NA
    df["classificacao_qualidade"] = (
        "NÃO AVALIÁVEL"
    )

    df["status_qualidade"] = df.apply(
        definir_status_qualidade,
        axis=1,
    )

    df["mensagem_qualidade"] = df.apply(
        definir_mensagem_qualidade,
        axis=1,
    )

    df["imagem_aprovada_estruturalmente"] = (
        df["imagem_estruturalmente_valida"]
    )

    df["imagem_aprovada_atmosfericamente"] = pd.NA

    ordem_colunas = [
        "id_imagem",
        "safra",
        "data",
        "imagem_completa",
        "imagem_estruturalmente_valida",
        "imagem_aprovada_estruturalmente",
        "formato_scl",
        "arquivo_existe",
        "classes_oficiais",
        "normalizado_0_1",
        "qualidade_atmosferica_avaliavel",
        "imagem_aprovada_atmosfericamente",
        "percentual_nuvem",
        "percentual_sombra",
        "score_qualidade",
        "qualidade_percentual",
        "percentual_pixel_util",
        "classificacao_qualidade",
        "percentual_nodata_amostra",
        "status_qualidade",
        "mensagem_qualidade",
        "caminho_b04",
        "caminho_b08",
        "caminho_scl",
    ]

    colunas_existentes = [
        coluna
        for coluna in ordem_colunas
        if coluna in df.columns
    ]

    return (
        df[colunas_existentes]
        .sort_values(
            by=["safra", "data"]
        )
        .reset_index(drop=True)
    )


# ============================================================
# EXPORTAÇÃO
# ============================================================

def salvar_dataset_qualidade(
    df_qualidade: pd.DataFrame,
) -> Path:
    """
    Salva o dataset consolidado.
    """

    criar_diretorio_qualidade()

    df_qualidade.to_csv(
        ARQUIVO_QUALIDADE_IMAGENS,
        index=False,
        encoding="utf-8-sig",
    )

    print(
        "[OK] Dataset de qualidade salvo em: "
        f"{ARQUIVO_QUALIDADE_IMAGENS}"
    )

    return ARQUIVO_QUALIDADE_IMAGENS


def imprimir_resumo_qualidade(
    df_qualidade: pd.DataFrame,
) -> None:
    """
    Exibe o resumo correto da qualidade.
    """

    if df_qualidade.empty:
        print(
            "[AVISO] Dataset de qualidade vazio."
        )
        return

    total = len(df_qualidade)

    validas_estruturalmente = int(
        df_qualidade[
            "imagem_estruturalmente_valida"
        ].sum()
    )

    invalidas_estruturalmente = (
        total
        - validas_estruturalmente
    )

    atmosfericamente_avaliaveis = int(
        df_qualidade[
            "qualidade_atmosferica_avaliavel"
        ].sum()
    )

    atmosfericamente_nao_avaliaveis = (
        total
        - atmosfericamente_avaliaveis
    )

    print("\nResumo consolidado:")
    print(f"Total de imagens: {total}")
    print(
        "Estruturalmente válidas: "
        f"{validas_estruturalmente}"
    )
    print(
        "Estruturalmente inválidas: "
        f"{invalidas_estruturalmente}"
    )
    print(
        "Qualidade atmosférica avaliável: "
        f"{atmosfericamente_avaliaveis}"
    )
    print(
        "Qualidade atmosférica não avaliada: "
        f"{atmosfericamente_nao_avaliaveis}"
    )


# ============================================================
# EXECUÇÃO PRINCIPAL
# ============================================================

def gerar_dataset_qualidade() -> pd.DataFrame:
    """
    Gera o dataset oficial de qualidade.
    """

    print(
        "\n=== GERANDO DATASET CONSOLIDADO DE QUALIDADE ===\n"
    )

    df_inventario = executar_inventario()

    if df_inventario.empty:
        print(
            "[ERRO] O inventário está vazio."
        )
        return pd.DataFrame()

    df_auditoria = ler_auditoria_scl()

    if df_auditoria.empty:
        print(
            "[ERRO] A auditoria SCL está vazia."
        )
        return pd.DataFrame()

    df_qualidade = gerar_dataset_consolidado(
        df_inventario=df_inventario,
        df_auditoria=df_auditoria,
    )

    salvar_dataset_qualidade(
        df_qualidade
    )

    imprimir_resumo_qualidade(
        df_qualidade
    )

    print(
        "\n=== DATASET DE QUALIDADE CONCLUÍDO ===\n"
    )

    return df_qualidade