"""
gerar_animacao_ndvi.py

Ponto de entrada para geração de GIF temporal NDVI.

Produto 1 - GeoData Pipeline.

Uso:

python -m geodata_pipeline.gerar_animacao_ndvi \
    --safra 2024_25


Exemplo PowerShell:

python -m geodata_pipeline.gerar_animacao_ndvi --safra 2024_25


Responsabilidade:

- receber parâmetros;
- validar entrada;
- chamar o módulo de animação;
- apresentar resultado.


Não realiza:

- cálculo NDVI;
- processamento raster;
- análise agrícola.

"""


import argparse
import sys
import imageio.v2 as imageio


from geodata_pipeline.src.animacao_ndvi import (
    gerar_gif_ndvi,
)



# =====================================================
# ARGUMENTOS
# =====================================================

def criar_parser() -> argparse.ArgumentParser:
    """
    Cria argumentos da linha de comando.
    """

    parser = argparse.ArgumentParser(
        description=(
            "Gera animação temporal dos mapas NDVI "
            "de uma safra."
        )
    )


    parser.add_argument(
        "--safra",
        required=True,
        type=str,
        help=(
            "Safra desejada. "
            "Exemplo: 2024_25"
        )
    )


    parser.add_argument(
        "--duracao",
        required=False,
        type=float,
        default=1.0,
        help=(
            "Tempo de exibição de cada frame "
            "em segundos. "
            "Padrão: 1.0"
        )
    )


    return parser



# =====================================================
# VALIDAÇÃO
# =====================================================

def validar_argumentos(
    argumentos
):
    """
    Valida parâmetros recebidos.
    """

    if not argumentos.safra:

        raise ValueError(
            "A safra não pode ser vazia."
        )


    if argumentos.duracao <= 0:

        raise ValueError(
            "A duração do frame deve ser maior que zero."
        )



# =====================================================
# EXECUÇÃO
# =====================================================

def main():
    """
    Executa geração do GIF NDVI.
    """


    parser = criar_parser()


    argumentos = parser.parse_args()



    try:

        validar_argumentos(
            argumentos
        )


        print(
            "\n================================="
        )

        print(
            " GERADOR DE ANIMAÇÃO NDVI "
        )

        print(
            "=================================\n"
        )


        print(
            f"Safra: {argumentos.safra}"
        )


        print(
            f"Duração frame: "
            f"{argumentos.duracao}s"
        )


        caminho_gif = gerar_gif_ndvi(
            safra=argumentos.safra,
            duracao_frame=argumentos.duracao,
        )


        print(
            "\n================================="
        )

        print(
            " ANIMAÇÃO NDVI FINALIZADA "
        )

        print(
            "=================================\n"
        )


        print(
            "Arquivo gerado:"
        )

        print(
            caminho_gif
        )


    except (
        ValueError,
        FileNotFoundError,
    ) as erro:


        print(
            "\n[ERRO]"
        )


        print(
            erro
        )


        sys.exit(1)



    except KeyboardInterrupt:


        print(
            "\nProcesso cancelado pelo usuário."
        )


        sys.exit(130)



    except Exception as erro:


        print(
            "\n[ERRO INESPERADO]"
        )


        print(
            erro
        )


        raise



if __name__ == "__main__":

    main()