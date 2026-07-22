"""
main_pipeline.py

Orquestrador principal do Produto 1:
GeoData Pipeline.
"""

from geodata_pipeline.src.inventario import executar_inventario
from geodata_pipeline.src.validacao import executar_validacao
from geodata_pipeline.src.qualidade_imagem import executar_qualidade
from geodata_pipeline.src.processamento import executar_processamento
from geodata_pipeline.src.mascara_nuvem import mascarar_imagem
from geodata_pipeline.src.ndvi import calcular_ndvi, estatisticas_ndvi
from geodata_pipeline.src.indices import calcular_savi
from geodata_pipeline.src.exportacao import exportar_lote
from geodata_pipeline.src.rastreabilidade import registrar_evento


# ============================================================
# PIPELINE PRINCIPAL
# ============================================================

def executar_pipeline():
    print("\n=== INICIANDO GEO DATA PIPELINE ===\n")

    # 1. Inventário
    df_inventario = executar_inventario()

    # 2. Validação
    df_validacao = executar_validacao(df_inventario)

    # 3. Qualidade
    df_qualidade = executar_qualidade(df_inventario)

    # ========================================================
    # ✔ CORREÇÃO PRINCIPAL DO PIPELINE
    # JOIN entre inventário + qualidade
    # ========================================================

    # mantém inventário original (com caminhos)
    df_base = df_inventario.copy()

    # pega apenas IDs aprovados
    ids_aprovados = df_qualidade[
        df_qualidade["imagem_aprovada"] == True
    ][["id_imagem"]]

    # filtra inventário original (mantém caminhos intactos)
    df_validas = df_base.merge(ids_aprovados, on="id_imagem", how="inner")

    print(f"\nImagens aprovadas: {len(df_validas)}\n")

    resultados_finais = []

    # 4. Processamento
    imagens_processadas = executar_processamento(df_validas)

    for item in imagens_processadas:

        # 5. Máscara
        mascarado = mascarar_imagem(
            item["b04"],
            item["b08"],
            item["scl"]
        )

        # 6. NDVI
        ndvi = calcular_ndvi(
            mascarado["b04"],
            mascarado["b08"]
        )

        # 7. SAVI
        savi = calcular_savi(
            mascarado["b04"],
            mascarado["b08"]
        )

        # 8. Estatísticas
        stats = estatisticas_ndvi(ndvi)

        # 9. Rastreamento
        registrar_evento(
            id_imagem=item["id_imagem"],
            safra=item["safra"],
            etapa="NDVI",
            status="OK",
            detalhe="NDVI e SAVI calculados"
        )

        resultados_finais.append({
            "id_imagem": item["id_imagem"],
            "safra": item["safra"],
            "data": item["data"],
            "ndvi": ndvi,
            "savi": savi,
            "estatisticas": stats,
            "meta": item["meta"]
        })

    # 10. Exportação
    exportar_lote(resultados_finais)

    print("\n=== PIPELINE FINALIZADO COM SUCESSO ===\n")

    return resultados_finais


# ============================================================
# EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    executar_pipeline()