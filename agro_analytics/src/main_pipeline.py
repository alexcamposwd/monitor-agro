"""
main_pipeline.py

Orquestrador inicial do Produto 2: Agro Analytics.
"""

from agro_analytics.src.leitura import (
    carregar_dados_entrada,
    exibir_resumo_entrada,
)

from agro_analytics.src.validacao import validar_dados_entrada
from agro_analytics.src.series_temporais import executar_series_temporais
from agro_analytics.src.estatisticas import executar_estatisticas
from agro_analytics.src.indicadores import executar_indicadores
from agro_analytics.src.anomalias import executar_anomalias
from agro_analytics.src.classificacao import executar_classificacao
from agro_analytics.src.exportacao import executar_exportacao

from agro_analytics.src.rastreabilidade import (
    registrar_inicio_pipeline,
    registrar_fim_pipeline,
    registrar_erro_pipeline,
)


def executar_pipeline() -> dict:
    """
    Executa o pipeline inicial do Agro Analytics.
    """

    print("\n=== INICIANDO AGRO ANALYTICS ===\n")

    registrar_inicio_pipeline()

    dados = carregar_dados_entrada()

    exibir_resumo_entrada(dados)

    dados_validos = validar_dados_entrada(dados)

    if not dados_validos:
        mensagem = "Pipeline interrompido por inconsistência nos dados."
        registrar_erro_pipeline(mensagem)
        print(f"\n[ERRO] {mensagem}")
        return dados

    dados = executar_series_temporais(dados)
    dados = executar_estatisticas(dados)
    dados = executar_indicadores(dados)
    dados = executar_anomalias(dados)
    dados = executar_classificacao(dados)
    dados = executar_exportacao(dados)

    registrar_fim_pipeline()

    print("\n=== AGRO ANALYTICS FINALIZADO COM SUCESSO ===\n")

    return dados


if __name__ == "__main__":
    executar_pipeline()