"""
utilitarios.py

Funções auxiliares simples do Produto 2: Agro Analytics.

Este módulo reúne apenas funções genéricas e reutilizáveis.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

from pathlib import Path
from datetime import datetime
import pandas as pd


def criar_diretorio(caminho: Path) -> None:
    """
    Cria um diretório se ele ainda não existir.
    """

    caminho.mkdir(parents=True, exist_ok=True)


def arquivo_existe(caminho: Path) -> bool:
    """
    Verifica se um arquivo existe.
    """

    return caminho.exists() and caminho.is_file()


def diretorio_existe(caminho: Path) -> bool:
    """
    Verifica se um diretório existe.
    """

    return caminho.exists() and caminho.is_dir()


def obter_data_hora_atual() -> str:
    """
    Retorna data e hora atual como texto.
    """

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def converter_coluna_data(df: pd.DataFrame, coluna: str = "data") -> pd.DataFrame:
    """
    Converte uma coluna para datetime.
    """

    df_copia = df.copy()

    df_copia[coluna] = pd.to_datetime(df_copia[coluna])

    return df_copia


def ordenar_por_safra_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ordena um DataFrame por safra e data.
    """

    df_copia = df.copy()

    if "data" in df_copia.columns:
        df_copia["data"] = pd.to_datetime(df_copia["data"])

    return df_copia.sort_values(
        by=["safra", "data"]
    ).reset_index(drop=True)


def salvar_csv(df: pd.DataFrame, caminho_saida: Path) -> None:
    """
    Salva um DataFrame em CSV.
    """

    criar_diretorio(caminho_saida.parent)

    df.to_csv(
        caminho_saida,
        index=False,
        encoding="utf-8-sig",
    )


def imprimir_titulo(titulo: str) -> None:
    """
    Imprime um título simples no terminal.
    """

    print("\n" + "=" * 60)
    print(titulo)
    print("=" * 60)


def imprimir_ok(mensagem: str) -> None:
    """
    Imprime mensagem de sucesso.
    """

    print(f"[OK] {mensagem}")


def imprimir_aviso(mensagem: str) -> None:
    """
    Imprime mensagem de aviso.
    """

    print(f"[AVISO] {mensagem}")


def imprimir_erro(mensagem: str) -> None:
    """
    Imprime mensagem de erro.
    """

    print(f"[ERRO] {mensagem}")