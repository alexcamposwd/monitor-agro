"""
configuracoes.py

Configurações do Produto 2: Agro Analytics.
"""

from pathlib import Path


CAMINHO_RAIZ_PROJETO = Path(__file__).resolve().parents[2]

CAMINHO_DADOS = CAMINHO_RAIZ_PROJETO / "dados"

CAMINHO_DADOS_PROCESSADOS = CAMINHO_DADOS / "processado"
CAMINHO_DADOS_ANALYTICS = CAMINHO_DADOS / "analytics"

CAMINHO_INVENTARIO = CAMINHO_DADOS_PROCESSADOS / "inventario"
CAMINHO_RESULTADOS_ANALYTICS = CAMINHO_DADOS_ANALYTICS

ARQUIVO_INVENTARIO = CAMINHO_INVENTARIO / "inventario_sentinel.csv"
ARQUIVO_RELATORIO_SAFRAS = CAMINHO_INVENTARIO / "relatorio_conferencia_safras.csv"

ARQUIVO_ANALISE_TEMPORAL = CAMINHO_RESULTADOS_ANALYTICS / "analise_temporal.csv"
ARQUIVO_COMPARACAO_SAFRAS = CAMINHO_RESULTADOS_ANALYTICS / "comparacao_safras.csv"
ARQUIVO_INDICADORES_AGRICOLAS = CAMINHO_RESULTADOS_ANALYTICS / "indicadores_agricolas.csv"
ARQUIVO_RESUMO_FAZENDA = CAMINHO_RESULTADOS_ANALYTICS / "resumo_fazenda.csv"
ARQUIVO_DATASET_DASHBOARD = CAMINHO_RESULTADOS_ANALYTICS / "dataset_dashboard.csv"
ARQUIVO_SERIE_NDVI = CAMINHO_RESULTADOS_ANALYTICS / "serie_ndvi.csv"

SAFRAS = [
    "2020_21",
    "2021_22",
    "2022_23",
    "2023_24",
    "2024_25",
    "2025_26",
]


def obter_pasta_csv_safra(safra: str) -> Path:
    """
    Retorna a pasta onde ficam os CSVs estatísticos de uma safra.
    """

    return CAMINHO_DADOS_PROCESSADOS / safra / "csv"


def listar_caminhos_saida() -> dict:
    """
    Retorna arquivos de saída do Produto 2.
    """

    return {
        "analise_temporal": ARQUIVO_ANALISE_TEMPORAL,
        "comparacao_safras": ARQUIVO_COMPARACAO_SAFRAS,
        "indicadores_agricolas": ARQUIVO_INDICADORES_AGRICOLAS,
        "resumo_fazenda": ARQUIVO_RESUMO_FAZENDA,
        "dataset_dashboard": ARQUIVO_DATASET_DASHBOARD,
        "serie_ndvi": ARQUIVO_SERIE_NDVI,
    }