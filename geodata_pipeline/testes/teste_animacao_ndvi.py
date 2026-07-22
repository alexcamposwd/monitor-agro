"""
teste_animacao_ndvi.py

Teste de integração da animação temporal NDVI.

Valida o produto:

dados/processado/<safra>/animacao/

evolucao_ndvi_<safra>.gif


Execução:

python -m geodata_pipeline.testes.teste_animacao_ndvi

"""


from pathlib import Path

import imageio.v2 as imageio


from geodata_pipeline.src.animacao_ndvi import (
    listar_ndvi_safra,
    obter_pasta_animacao,
    gerar_gif_ndvi,
)



# =====================================================
# CONFIGURAÇÃO DO TESTE
# =====================================================

SAFRA_TESTE = "2024_25"



# =====================================================
# VALIDAÇÕES
# =====================================================


def validar_lista_ndvi():

    """
    Valida existência dos mapas NDVI.
    """

    arquivos = listar_ndvi_safra(
        SAFRA_TESTE
    )


    assert arquivos, (
        "Nenhum mapa NDVI encontrado."
    )


    print(
        f"[OK] Mapas NDVI encontrados: "
        f"{len(arquivos)}"
    )


    return arquivos



def validar_pasta_saida():

    """
    Valida pasta de animação.
    """

    pasta = obter_pasta_animacao(
        SAFRA_TESTE
    )


    assert pasta.exists(), (
        "Pasta de animação não criada."
    )


    print(
        f"[OK] Pasta animação: {pasta}"
    )



def validar_gif(
    caminho_gif: Path
):

    """
    Valida arquivo GIF.
    """


    assert caminho_gif.exists(), (
        "GIF não encontrado."
    )


    assert caminho_gif.is_file(), (
        "GIF não é arquivo."
    )


    tamanho = caminho_gif.stat().st_size


    assert tamanho > 0, (
        "GIF vazio."
    )


    print(
        f"[OK] GIF criado: {caminho_gif}"
    )


    print(
        f"[OK] Tamanho: {tamanho/1024:.2f} KB"
    )



def validar_frames_gif(
    caminho_gif: Path
):

    """
    Verifica quantidade de frames.
    """


    gif = imageio.mimread(
        caminho_gif
    )


    quantidade = len(
        gif
    )


    assert quantidade > 0, (
        "GIF sem frames."
    )


    print(
        f"[OK] Frames encontrados: {quantidade}"
    )


# =====================================================
# TESTE PRINCIPAL
# =====================================================


def executar_teste():

    print(
        "\n================================="
    )

    print(
        " TESTE ANIMAÇÃO NDVI "
    )

    print(
        "=================================\n"
    )


    validar_lista_ndvi()


    validar_pasta_saida()



    caminho_gif = gerar_gif_ndvi(
        safra=SAFRA_TESTE,
        duracao_frame=1.0,
    )


    validar_gif(
        caminho_gif
    )


    validar_frames_gif(
        caminho_gif
    )



    print(
        "\n================================="
    )

    print(
        " TESTE ANIMAÇÃO CONCLUÍDO "
    )

    print(
        "=================================\n"
    )



if __name__ == "__main__":

    executar_teste()