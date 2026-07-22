"""
configuracoes.py

Arquivo central de configurações do Produto 1: GeoData Pipeline.

Este módulo concentra:
- caminhos principais do projeto;
- nomes das safras;
- bandas Sentinel-2 utilizadas;
- parâmetros de qualidade;
- caminhos de entrada e saída.

Regra do projeto:
- Não utilizar POO;
- Não utilizar classes;
- Apenas constantes e funções simples quando necessário.
"""

from pathlib import Path


# ============================================================
# CAMINHO RAIZ DO PROJETO
# ============================================================

# Este arquivo está em:
# monitor_agro/geodata_pipeline/src/configuracoes.py
#
# Portanto:
# parents[0] = src
# parents[1] = geodata_pipeline
# parents[2] = monitor_agro

CAMINHO_RAIZ_PROJETO = Path(__file__).resolve().parents[2]


# ============================================================
# CAMINHOS PRINCIPAIS
# ============================================================

CAMINHO_DADOS = CAMINHO_RAIZ_PROJETO / "dados"

CAMINHO_DADOS_BRUTOS = CAMINHO_DADOS / "bruto"
CAMINHO_DADOS_PROCESSADOS = CAMINHO_DADOS / "processado"
CAMINHO_DADOS_ANALYTICS = CAMINHO_DADOS / "analytics"
CAMINHO_DADOS_DASHBOARD = CAMINHO_DADOS / "dashboard"
CAMINHO_LOGS = CAMINHO_DADOS / "logs"

CAMINHO_FAZENDA = CAMINHO_DADOS_BRUTOS / "fazenda"
CAMINHO_SATELITE = CAMINHO_DADOS_BRUTOS / "satelite"


# ============================================================
# ARQUIVOS DA FAZENDA
# ============================================================

NOME_SHAPEFILE_FAZENDA = "area_fazenda_colorado.shp"

CAMINHO_SHAPEFILE_FAZENDA = CAMINHO_FAZENDA / NOME_SHAPEFILE_FAZENDA


# ============================================================
# SAFRAS OFICIAIS DO PROJETO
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
# BANDAS SENTINEL-2
# ============================================================

BANDA_AZUL = "B02"
BANDA_VERDE = "B03"
BANDA_VERMELHO = "B04"
BANDA_RED_EDGE = "B05"
BANDA_NIR = "B08"
BANDA_NIR_ESTREITA = "B8A"
BANDA_SWIR_1 = "B11"
BANDA_SWIR_2 = "B12"
BANDA_SCL = "SCL"


# Bandas mínimas para o processamento inicial
BANDAS_OBRIGATORIAS = [
    BANDA_VERMELHO,
    BANDA_NIR,
    BANDA_SCL,
]


# Bandas preparadas para índices futuros
BANDAS_OPCIONAIS = [
    BANDA_AZUL,
    BANDA_VERDE,
    BANDA_RED_EDGE,
    BANDA_NIR_ESTREITA,
    BANDA_SWIR_1,
    BANDA_SWIR_2,
]


# ============================================================
# ÍNDICES ESPECTRAIS
# ============================================================

INDICES_INICIAIS = [
    "NDVI",
    "SAVI",
]


INDICES_FUTUROS = [
    "NDWI",
    "GNDVI",
    "NDRE",
    "EVI",
    "MSI",
    "NBR",
]


# ============================================================
# PARÂMETROS DE QUALIDADE
# ============================================================

# Percentual máximo de nuvens permitido para uma imagem seguir no pipeline
PERCENTUAL_MAXIMO_NUVEM = 20.0

# Score mínimo de qualidade
SCORE_MINIMO_QUALIDADE = 0.70

# Valor usado para pixels sem dados
VALOR_NODATA = -9999


# ============================================================
# CLASSES SCL DO SENTINEL-2
# ============================================================

"""
Classes oficiais comuns da Scene Classification Layer:

0  - No data
1  - Saturated or defective
2  - Dark area pixels
3  - Cloud shadows
4  - Vegetation
5  - Bare soils
6  - Water
7  - Unclassified
8  - Cloud medium probability
9  - Cloud high probability
10 - Thin cirrus
11 - Snow or ice
"""

CLASSES_SCL_INVALIDAS = [
    0,   # No data
    1,   # Saturated or defective
    3,   # Cloud shadows
    8,   # Cloud medium probability
    9,   # Cloud high probability
    10,  # Thin cirrus
    11,  # Snow or ice
]


CLASSES_SCL_NUVEM = [
    8,
    9,
    10,
]


CLASSES_SCL_SOMBRA = [
    3,
]


# ============================================================
# CAMINHOS DE LOGS
# ============================================================

ARQUIVO_LOG_PROCESSAMENTO = CAMINHO_LOGS / "processamento_log.csv"
ARQUIVO_IMAGENS_ACEITAS = CAMINHO_LOGS / "imagens_aceitas.csv"
ARQUIVO_IMAGENS_REJEITADAS = CAMINHO_LOGS / "imagens_rejeitadas.csv"


# ============================================================
# CAMINHOS DE SAÍDA
# ============================================================

CAMINHO_SAIDA_INVENTARIO = CAMINHO_DADOS_PROCESSADOS / "inventario"
CAMINHO_SAIDA_METADADOS = CAMINHO_DADOS_PROCESSADOS / "metadados"
CAMINHO_SAIDA_INDICES = CAMINHO_DADOS_PROCESSADOS / "indices"
CAMINHO_SAIDA_QUALIDADE = CAMINHO_DADOS_PROCESSADOS / "qualidade"


# ============================================================
# FUNÇÕES AUXILIARES DE CONFIGURAÇÃO
# ============================================================

def obter_caminho_safra_bruta(safra: str) -> Path:
    """
    Retorna o caminho da pasta de imagens brutas de uma safra.

    Parameters
    ----------
    safra : str
        Nome da safra. Exemplo: "2024_25".

    Returns
    -------
    Path
        Caminho da pasta da safra dentro de dados/bruto/satelite.
    """

    return CAMINHO_SATELITE / safra


def obter_caminho_safra_processada(safra: str) -> Path:
    """
    Retorna o caminho da pasta de saída processada de uma safra.

    Parameters
    ----------
    safra : str
        Nome da safra. Exemplo: "2024_25".

    Returns
    -------
    Path
        Caminho da pasta da safra dentro de dados/processado.
    """

    return CAMINHO_DADOS_PROCESSADOS / safra


def listar_caminhos_principais() -> dict:
    """
    Retorna um dicionário com os principais caminhos do projeto.

    Essa função é útil para testes iniciais e validação do ambiente.

    Returns
    -------
    dict
        Dicionário com nomes e caminhos principais.
    """

    return {
        "raiz_projeto": CAMINHO_RAIZ_PROJETO,
        "dados": CAMINHO_DADOS,
        "dados_brutos": CAMINHO_DADOS_BRUTOS,
        "dados_processados": CAMINHO_DADOS_PROCESSADOS,
        "dados_analytics": CAMINHO_DADOS_ANALYTICS,
        "dados_dashboard": CAMINHO_DADOS_DASHBOARD,
        "logs": CAMINHO_LOGS,
        "fazenda": CAMINHO_FAZENDA,
        "satelite": CAMINHO_SATELITE,
        "shapefile_fazenda": CAMINHO_SHAPEFILE_FAZENDA,
    }