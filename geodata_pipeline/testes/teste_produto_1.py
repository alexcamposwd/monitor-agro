"""
teste_produto_1.py

Teste de integração do Produto 1: GeoData Pipeline.

Valida:
- inicialização
- inventário
- validação
- qualidade
- processamento espacial
- máscara SCL
- NDVI
- SAVI
- estatísticas
"""

from geodata_pipeline.src.inicializacao import inicializar_projeto
from geodata_pipeline.src.inventario import executar_inventario
from geodata_pipeline.src.validacao import executar_validacao
from geodata_pipeline.src.qualidade_imagem import executar_qualidade
from geodata_pipeline.src.processamento import executar_processamento
from geodata_pipeline.src.mascara_nuvem import mascarar_imagem, listar_classes_scl
from geodata_pipeline.src.indices import calcular_ndvi, calcular_savi
from geodata_pipeline.src.ndvi import estatisticas_ndvi


def executar_teste_produto_1() -> None:
    """
    Executa teste de integração simples do Produto 1.
    """

    print("\n==============================")
    print(" TESTE PRODUTO 1 - PIPELINE ")
    print("==============================\n")

    assert inicializar_projeto(), "Erro na inicialização do projeto"

    df_inventario = executar_inventario()
    assert not df_inventario.empty, "Inventário vazio"

    df_validacao = executar_validacao(df_inventario)
    assert not df_validacao.empty, "Validação vazia"

    df_qualidade = executar_qualidade(df_inventario)
    assert not df_qualidade.empty, "Qualidade vazia"

    ids_aprovados = df_qualidade[
        df_qualidade["imagem_aprovada"] == True
    ][["id_imagem"]]

    df_validas = df_inventario.merge(
        ids_aprovados,
        on="id_imagem",
        how="inner"
    )

    assert len(df_validas) > 0, "Nenhuma imagem aprovada"

    print(f"\nImagens válidas: {len(df_validas)}\n")

    imagens_processadas = executar_processamento(df_validas)
    assert len(imagens_processadas) > 0, "Erro no processamento"

    imagem_valida_encontrada = False
    stats_validas = None
    imagem_usada = None

    for exemplo in imagens_processadas:
        mascarado = mascarar_imagem(
            exemplo["b04"],
            exemplo["b08"],
            exemplo["scl"]
        )

        ndvi = calcular_ndvi(
            mascarado["b04"],
            mascarado["b08"]
        )

        savi = calcular_savi(
            mascarado["b04"],
            mascarado["b08"]
        )

        stats = estatisticas_ndvi(ndvi)

        if stats["pixels_validos"] > 0:
            imagem_valida_encontrada = True
            stats_validas = stats
            imagem_usada = exemplo
            break

        print(f"[AVISO] Sem pixels válidos: {exemplo['id_imagem']}")
        print(f"Classes SCL: {listar_classes_scl(exemplo['scl'])}")

    assert imagem_valida_encontrada, "Nenhuma imagem possui pixels válidos para NDVI"

    assert -1 <= stats_validas["min"] <= 1, "NDVI mínimo fora do intervalo"
    assert -1 <= stats_validas["max"] <= 1, "NDVI máximo fora do intervalo"
    assert savi is not None, "Erro no cálculo do SAVI"

    print("\n==============================")
    print(" TESTE CONCLUÍDO COM SUCESSO ")
    print("==============================\n")

    print("Imagem usada no teste:")
    print(f"ID: {imagem_usada['id_imagem']}")
    print(f"Safra: {imagem_usada['safra']}")
    print(f"Data: {imagem_usada['data']}")

    print("\nResumo NDVI:")
    print(f"Min NDVI: {stats_validas['min']}")
    print(f"Max NDVI: {stats_validas['max']}")
    print(f"Média NDVI: {stats_validas['media']}")
    print(f"Pixels válidos: {stats_validas['pixels_validos']}")


if __name__ == "__main__":
    executar_teste_produto_1()