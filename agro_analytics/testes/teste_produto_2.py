"""
teste_produto_2.py

Teste de integração do Produto 2: Agro Analytics.

Valida:
- leitura dos dados do Produto 1;
- validação dos dados de entrada;
- organização temporal;
- estatísticas;
- indicadores;
- anomalias;
- classificação;
- exportação dos datasets analíticos.

Regras:
- sem POO;
- sem classes;
- apenas funções simples.
"""

from agro_analytics.src.leitura import carregar_dados_entrada
from agro_analytics.src.validacao import validar_dados_entrada
from agro_analytics.src.series_temporais import executar_series_temporais
from agro_analytics.src.estatisticas import executar_estatisticas
from agro_analytics.src.indicadores import executar_indicadores
from agro_analytics.src.anomalias import executar_anomalias
from agro_analytics.src.classificacao import executar_classificacao
from agro_analytics.src.exportacao import executar_exportacao


def executar_teste_produto_2() -> None:
    """
    Executa o teste de integração do Produto 2.
    """

    print("\n==============================")
    print(" TESTE PRODUTO 2 - ANALYTICS ")
    print("==============================\n")

    dados = carregar_dados_entrada()

    assert "inventario" in dados, "Inventário não carregado"
    assert "relatorio_safras" in dados, "Relatório de safras não carregado"
    assert "estatisticas_indices" in dados, "Estatísticas dos índices não carregadas"

    assert not dados["inventario"].empty, "Inventário vazio"
    assert not dados["relatorio_safras"].empty, "Relatório de safras vazio"

    dados_validos = validar_dados_entrada(dados)
    assert dados_validos, "Dados de entrada inválidos"

    dados = executar_series_temporais(dados)
    assert "serie_temporal" in dados, "Série temporal não criada"
    assert not dados["serie_temporal"].empty, "Série temporal vazia"

    dados = executar_estatisticas(dados)
    assert "estatisticas_por_safra" in dados, "Estatísticas por safra não criadas"

    dados = executar_indicadores(dados)
    assert "indicadores_agricolas" in dados, "Indicadores agrícolas não criados"

    dados = executar_anomalias(dados)
    assert "anomalias" in dados, "Anomalias não processadas"

    dados = executar_classificacao(dados)
    assert "classificacao_safras" in dados, "Classificação de safras não criada"

    dados = executar_exportacao(dados)
    assert "dataset_dashboard" in dados, "Dataset do dashboard não criado"
    assert "resumo_fazenda" in dados, "Resumo da fazenda não criado"

    print("\n==============================")
    print(" TESTE PRODUTO 2 CONCLUÍDO ")
    print("==============================\n")

    print("Resumo do teste:")
    print(f"Linhas inventário: {len(dados['inventario'])}")
    print(f"Linhas série temporal: {len(dados['serie_temporal'])}")
    print(f"Linhas indicadores: {len(dados['indicadores_agricolas'])}")
    print(f"Linhas classificação: {len(dados['classificacao_safras'])}")


if __name__ == "__main__":
    executar_teste_produto_2()