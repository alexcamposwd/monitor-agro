"""
inicializacao.py

Responsável por preparar a estrutura básica do GeoData Pipeline.

Este arquivo:
- cria diretórios de saída;
- verifica se os caminhos principais existem;
- valida se o shapefile da fazenda está disponível.

Projeto simples:
- sem POO;
- sem classes;
- apenas funções diretas.
"""

from geodata_pipeline.src.configuracoes import (
    CAMINHO_DADOS_PROCESSADOS,
    CAMINHO_DADOS_ANALYTICS,
    CAMINHO_DADOS_DASHBOARD,
    CAMINHO_LOGS,
    CAMINHO_FAZENDA,
    CAMINHO_SATELITE,
    CAMINHO_SHAPEFILE_FAZENDA,
    SAFRAS,
    obter_caminho_safra_processada,
)

from geodata_pipeline.src.utilitarios import (
    criar_diretorio,
    diretorio_existe,
    arquivo_existe,
    imprimir_sucesso,
    imprimir_aviso,
    imprimir_erro,
)


def criar_diretorios_base() -> None:
    """
    Cria os diretórios principais usados pelo projeto.
    """

    diretorios = [
        CAMINHO_DADOS_PROCESSADOS,
        CAMINHO_DADOS_ANALYTICS,
        CAMINHO_DADOS_DASHBOARD,
        CAMINHO_LOGS,
    ]

    for diretorio in diretorios:
        criar_diretorio(diretorio)

    for safra in SAFRAS:
        criar_diretorio(obter_caminho_safra_processada(safra))

    imprimir_sucesso("Diretórios base criados/verificados.")


def verificar_entradas_principais() -> bool:
    """
    Verifica se as entradas principais do projeto existem.

    Returns
    -------
    bool
        True se as entradas principais existirem.
        False se algo importante estiver faltando.
    """

    tudo_ok = True

    if not diretorio_existe(CAMINHO_FAZENDA):
        imprimir_erro(f"Pasta da fazenda não encontrada: {CAMINHO_FAZENDA}")
        tudo_ok = False

    if not diretorio_existe(CAMINHO_SATELITE):
        imprimir_erro(f"Pasta de satélite não encontrada: {CAMINHO_SATELITE}")
        tudo_ok = False

    if not arquivo_existe(CAMINHO_SHAPEFILE_FAZENDA):
        imprimir_erro(f"Shapefile da fazenda não encontrado: {CAMINHO_SHAPEFILE_FAZENDA}")
        tudo_ok = False
    else:
        imprimir_sucesso("Shapefile da fazenda encontrado.")

    for safra in SAFRAS:
        caminho_safra = CAMINHO_SATELITE / safra

        if not diretorio_existe(caminho_safra):
            imprimir_aviso(f"Pasta da safra não encontrada: {caminho_safra}")
        else:
            imprimir_sucesso(f"Pasta da safra encontrada: {safra}")

    return tudo_ok


def inicializar_projeto() -> bool:
    """
    Executa a inicialização básica do GeoData Pipeline.

    Returns
    -------
    bool
        True se a inicialização foi concluída com sucesso.
        False se houver erro crítico.
    """

    print("\nIniciando GeoData Pipeline...\n")

    criar_diretorios_base()

    entradas_ok = verificar_entradas_principais()

    if entradas_ok:
        imprimir_sucesso("Inicialização concluída com sucesso.")
    else:
        imprimir_aviso("Inicialização concluída com avisos ou erros.")

    return entradas_ok