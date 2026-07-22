"""
configuracoes.py

Configurações do Produto 3: Agro Dashboard.

Centraliza:
- caminhos do projeto;
- arquivos produzidos pelo Agro Analytics;
- arquivos de qualidade produzidos pelo GeoData Pipeline;
- diretórios dos mapas NDVI.

Regras:
- sem POO;
- sem classes;
- apenas constantes e funções simples.
"""

from pathlib import Path


# ============================================================
# CAMINHO RAIZ
# ============================================================

CAMINHO_RAIZ_PROJETO = Path(__file__).resolve().parents[2]


# ============================================================
# DIRETÓRIOS PRINCIPAIS
# ============================================================

CAMINHO_DADOS = CAMINHO_RAIZ_PROJETO / "dados"

CAMINHO_DADOS_BRUTOS = CAMINHO_DADOS / "bruto"
CAMINHO_DADOS_PROCESSADOS = CAMINHO_DADOS / "processado"
CAMINHO_DADOS_ANALYTICS = CAMINHO_DADOS / "analytics"
CAMINHO_DADOS_DASHBOARD = CAMINHO_DADOS / "dashboard"

# ============================================================
# ANIMAÇÃO TEMPORAL DO NDVI
# ============================================================

CAMINHO_ANIMACOES_DASHBOARD = (
    CAMINHO_DADOS_DASHBOARD
    / "animacoes"
)

ARQUIVO_GIF_NDVI_SAFRAS = (
    CAMINHO_ANIMACOES_DASHBOARD
    / "desenvolvimento_ndvi_safras.gif"
)


# ============================================================
# ARQUIVOS DO PRODUTO 2 — AGRO ANALYTICS
# ============================================================

ARQUIVO_ANALISE_TEMPORAL = (
    CAMINHO_DADOS_ANALYTICS
    / "analise_temporal.csv"
)

ARQUIVO_SERIE_NDVI = (
    CAMINHO_DADOS_ANALYTICS
    / "serie_ndvi.csv"
)

ARQUIVO_COMPARACAO_SAFRAS = (
    CAMINHO_DADOS_ANALYTICS
    / "comparacao_safras.csv"
)

ARQUIVO_INDICADORES_AGRICOLAS = (
    CAMINHO_DADOS_ANALYTICS
    / "indicadores_agricolas.csv"
)

ARQUIVO_RESUMO_FAZENDA = (
    CAMINHO_DADOS_ANALYTICS
    / "resumo_fazenda.csv"
)

ARQUIVO_DATASET_DASHBOARD = (
    CAMINHO_DADOS_ANALYTICS
    / "dataset_dashboard.csv"
)

ARQUIVO_ANOMALIAS = (
    CAMINHO_DADOS_ANALYTICS
    / "anomalias.csv"
)

ARQUIVO_RASTREABILIDADE = (
    CAMINHO_DADOS_ANALYTICS
    / "rastreabilidade_analytics.csv"
)


# ============================================================
# ARQUIVO DO PRODUTO 1 — QUALIDADE
# ============================================================

CAMINHO_QUALIDADE = (
    CAMINHO_DADOS_PROCESSADOS
    / "qualidade"
)

ARQUIVO_QUALIDADE_IMAGENS = (
    CAMINHO_QUALIDADE
    / "qualidade_imagens.csv"
)


# ============================================================
# SAFRAS OFICIAIS
# ============================================================

SAFRAS = [
    "2020_21",
    "2021_22",
    "2022_23",
    "2023_24",
    "2024_25",
    "2025_26",
]


# ============================================================
# CAMINHOS DOS MAPAS NDVI
# ============================================================

def obter_pasta_ndvi_safra(
    safra: str,
) -> Path:
    """
    Retorna a pasta dos mapas NDVI de uma safra.

    Exemplo:
    dados/processado/2024_25/ndvi/
    """

    return (
        CAMINHO_DADOS_PROCESSADOS
        / safra
        / "ndvi"
    )


# ============================================================
# LISTAGEM DOS ARQUIVOS
# ============================================================

def listar_arquivos_entrada() -> dict:
    """
    Retorna todos os arquivos de entrada utilizados pelo Dashboard.
    """

    return {
        "analise_temporal": ARQUIVO_ANALISE_TEMPORAL,
        "serie_ndvi": ARQUIVO_SERIE_NDVI,
        "comparacao_safras": ARQUIVO_COMPARACAO_SAFRAS,
        "indicadores_agricolas": ARQUIVO_INDICADORES_AGRICOLAS,
        "resumo_fazenda": ARQUIVO_RESUMO_FAZENDA,
        "dataset_dashboard": ARQUIVO_DATASET_DASHBOARD,
        "anomalias": ARQUIVO_ANOMALIAS,
        "rastreabilidade": ARQUIVO_RASTREABILIDADE,
        "qualidade_imagens": ARQUIVO_QUALIDADE_IMAGENS,
        "gif_ndvi_safras": ARQUIVO_GIF_NDVI_SAFRAS,
    }