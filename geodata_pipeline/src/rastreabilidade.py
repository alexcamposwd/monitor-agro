"""
rastreabilidade.py

Sistema simples de auditoria do pipeline.

Registra:
- etapas
- status
- imagem
- safra
- detalhes
"""

import pandas as pd
from datetime import datetime

from geodata_pipeline.src.configuracoes import CAMINHO_LOGS
from geodata_pipeline.src.utilitarios import criar_diretorio


ARQUIVO_RASTREIO = CAMINHO_LOGS / "rastreabilidade.csv"


# ============================================================
# INICIALIZAÇÃO
# ============================================================

def inicializar_rastreio():
    """
    Cria arquivo de rastreio se não existir.
    """

    criar_diretorio(CAMINHO_LOGS)

    if not ARQUIVO_RASTREIO.exists():
        df = pd.DataFrame(columns=[
            "data_hora",
            "id_imagem",
            "safra",
            "etapa",
            "status",
            "detalhe"
        ])
        df.to_csv(ARQUIVO_RASTREIO, index=False)


# ============================================================
# REGISTRO
# ============================================================

def registrar_evento(id_imagem, safra, etapa, status, detalhe=""):
    """
    Registra evento no CSV de rastreabilidade.
    """

    inicializar_rastreio()

    novo_evento = {
        "data_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "id_imagem": id_imagem,
        "safra": safra,
        "etapa": etapa,
        "status": status,
        "detalhe": detalhe
    }

    df = pd.read_csv(ARQUIVO_RASTREIO)
    df = pd.concat([df, pd.DataFrame([novo_evento])], ignore_index=True)

    df.to_csv(ARQUIVO_RASTREIO, index=False)