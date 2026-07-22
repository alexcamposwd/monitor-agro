"""
rastreabilidade.py

Rastreabilidade simples do Produto 2: Agro Analytics.

Registra eventos importantes da execução:
- início;
- validação;
- análises;
- exportações;
- erros.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

from datetime import datetime
import pandas as pd

from agro_analytics.src.configuracoes import CAMINHO_RESULTADOS_ANALYTICS


ARQUIVO_RASTREABILIDADE = CAMINHO_RESULTADOS_ANALYTICS / "rastreabilidade_analytics.csv"


def criar_arquivo_rastreabilidade() -> None:
    """
    Cria o arquivo de rastreabilidade se ele ainda não existir.
    """

    CAMINHO_RESULTADOS_ANALYTICS.mkdir(parents=True, exist_ok=True)

    if not ARQUIVO_RASTREABILIDADE.exists():
        df = pd.DataFrame(columns=[
            "data_hora",
            "produto",
            "etapa",
            "status",
            "mensagem",
        ])

        df.to_csv(
            ARQUIVO_RASTREABILIDADE,
            index=False,
            encoding="utf-8-sig",
        )


def registrar_evento(etapa: str, status: str, mensagem: str) -> None:
    """
    Registra um evento no arquivo de rastreabilidade.
    """

    criar_arquivo_rastreabilidade()

    novo_evento = {
        "data_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "produto": "agro_analytics",
        "etapa": etapa,
        "status": status,
        "mensagem": mensagem,
    }

    df = pd.read_csv(
        ARQUIVO_RASTREABILIDADE,
        encoding="utf-8-sig",
    )

    df = pd.concat(
        [df, pd.DataFrame([novo_evento])],
        ignore_index=True,
    )

    df.to_csv(
        ARQUIVO_RASTREABILIDADE,
        index=False,
        encoding="utf-8-sig",
    )


def registrar_inicio_pipeline() -> None:
    """
    Registra início do pipeline.
    """

    registrar_evento(
        etapa="pipeline",
        status="INICIO",
        mensagem="Pipeline Agro Analytics iniciado.",
    )


def registrar_fim_pipeline() -> None:
    """
    Registra fim do pipeline.
    """

    registrar_evento(
        etapa="pipeline",
        status="OK",
        mensagem="Pipeline Agro Analytics finalizado com sucesso.",
    )


def registrar_erro_pipeline(mensagem: str) -> None:
    """
    Registra erro no pipeline.
    """

    registrar_evento(
        etapa="pipeline",
        status="ERRO",
        mensagem=mensagem,
    )