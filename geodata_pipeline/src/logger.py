"""
logger.py

Módulo responsável pelo registro simples de eventos do Produto 1:
GeoData Pipeline.

Este módulo registra eventos gerais do pipeline, como:
- início de execução;
- validações;
- erros;
- avisos;
- etapas concluídas;
- mensagens informativas.

Regra do projeto:
- Não utilizar POO;
- Não utilizar classes;
- Apenas funções simples e bem documentadas.
"""

from pathlib import Path
from typing import List, Dict, Optional
import pandas as pd

from geodata_pipeline.src.configuracoes import ARQUIVO_LOG_PROCESSAMENTO
from geodata_pipeline.src.utilitarios import (
    criar_diretorio,
    obter_data_hora_atual,
)


# ============================================================
# ESTRUTURA PADRÃO DO LOG
# ============================================================

COLUNAS_LOG = [
    "data_hora",
    "etapa",
    "status",
    "id_imagem",
    "safra",
    "mensagem",
]


# ============================================================
# CRIAÇÃO E INICIALIZAÇÃO
# ============================================================

def criar_arquivo_log(caminho_log: Path = ARQUIVO_LOG_PROCESSAMENTO) -> None:
    """
    Cria o arquivo de log caso ele ainda não exista.

    Parameters
    ----------
    caminho_log : Path
        Caminho do arquivo CSV de log.
    """

    criar_diretorio(caminho_log.parent)

    if not caminho_log.exists():
        df_log = pd.DataFrame(columns=COLUNAS_LOG)
        df_log.to_csv(caminho_log, index=False, encoding="utf-8-sig")


def criar_evento_log(
    etapa: str,
    status: str,
    mensagem: str,
    id_imagem: Optional[str] = None,
    safra: Optional[str] = None,
) -> Dict[str, str]:
    """
    Cria um registro de log em formato de dicionário.

    Parameters
    ----------
    etapa : str
        Nome da etapa do pipeline.

    status : str
        Status do evento. Exemplo: INICIO, OK, ERRO, AVISO.

    mensagem : str
        Mensagem descritiva do evento.

    id_imagem : str, optional
        Identificador da imagem, quando existir.

    safra : str, optional
        Safra relacionada ao evento, quando existir.

    Returns
    -------
    dict
        Evento padronizado de log.
    """

    return {
        "data_hora": obter_data_hora_atual(),
        "etapa": etapa,
        "status": status,
        "id_imagem": id_imagem if id_imagem else "",
        "safra": safra if safra else "",
        "mensagem": mensagem,
    }


# ============================================================
# REGISTRO EM MEMÓRIA
# ============================================================

def adicionar_evento(
    eventos: List[Dict[str, str]],
    etapa: str,
    status: str,
    mensagem: str,
    id_imagem: Optional[str] = None,
    safra: Optional[str] = None,
) -> List[Dict[str, str]]:
    """
    Adiciona um evento à lista de eventos em memória.

    Parameters
    ----------
    eventos : list[dict]
        Lista de eventos já registrados.

    etapa : str
        Nome da etapa do pipeline.

    status : str
        Status do evento.

    mensagem : str
        Mensagem do evento.

    id_imagem : str, optional
        Identificador da imagem.

    safra : str, optional
        Nome da safra.

    Returns
    -------
    list[dict]
        Lista atualizada de eventos.
    """

    evento = criar_evento_log(
        etapa=etapa,
        status=status,
        mensagem=mensagem,
        id_imagem=id_imagem,
        safra=safra,
    )

    eventos.append(evento)

    print(f"[{status}] {etapa} - {mensagem}")

    return eventos


# ============================================================
# SALVAMENTO
# ============================================================

def salvar_eventos_log(
    eventos: List[Dict[str, str]],
    caminho_log: Path = ARQUIVO_LOG_PROCESSAMENTO,
) -> None:
    """
    Salva os eventos registrados em memória no arquivo CSV de log.

    Parameters
    ----------
    eventos : list[dict]
        Lista de eventos registrados.

    caminho_log : Path
        Caminho do arquivo CSV de log.
    """

    criar_arquivo_log(caminho_log)

    if not eventos:
        return

    df_novos_eventos = pd.DataFrame(eventos, columns=COLUNAS_LOG)

    df_novos_eventos.to_csv(
        caminho_log,
        mode="a",
        header=False,
        index=False,
        encoding="utf-8-sig",
    )


def ler_log(caminho_log: Path = ARQUIVO_LOG_PROCESSAMENTO) -> pd.DataFrame:
    """
    Lê o arquivo de log do pipeline.

    Parameters
    ----------
    caminho_log : Path
        Caminho do arquivo CSV de log.

    Returns
    -------
    pandas.DataFrame
        DataFrame com os registros de log.
    """

    criar_arquivo_log(caminho_log)

    return pd.read_csv(caminho_log, encoding="utf-8-sig")


# ============================================================
# FUNÇÕES DE ATALHO
# ============================================================

def registrar_inicio(
    eventos: List[Dict[str, str]],
    etapa: str,
    mensagem: str,
) -> List[Dict[str, str]]:
    """
    Registra evento de início de etapa.
    """

    return adicionar_evento(
        eventos=eventos,
        etapa=etapa,
        status="INICIO",
        mensagem=mensagem,
    )


def registrar_sucesso(
    eventos: List[Dict[str, str]],
    etapa: str,
    mensagem: str,
    id_imagem: Optional[str] = None,
    safra: Optional[str] = None,
) -> List[Dict[str, str]]:
    """
    Registra evento de sucesso.
    """

    return adicionar_evento(
        eventos=eventos,
        etapa=etapa,
        status="OK",
        mensagem=mensagem,
        id_imagem=id_imagem,
        safra=safra,
    )


def registrar_aviso(
    eventos: List[Dict[str, str]],
    etapa: str,
    mensagem: str,
    id_imagem: Optional[str] = None,
    safra: Optional[str] = None,
) -> List[Dict[str, str]]:
    """
    Registra evento de aviso.
    """

    return adicionar_evento(
        eventos=eventos,
        etapa=etapa,
        status="AVISO",
        mensagem=mensagem,
        id_imagem=id_imagem,
        safra=safra,
    )


def registrar_erro(
    eventos: List[Dict[str, str]],
    etapa: str,
    mensagem: str,
    id_imagem: Optional[str] = None,
    safra: Optional[str] = None,
) -> List[Dict[str, str]]:
    """
    Registra evento de erro.
    """

    return adicionar_evento(
        eventos=eventos,
        etapa=etapa,
        status="ERRO",
        mensagem=mensagem,
        id_imagem=id_imagem,
        safra=safra,
    )