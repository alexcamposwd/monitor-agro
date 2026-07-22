"""
main.py

Ponto de entrada do Produto 1: GeoData Pipeline.

Executa o pipeline principal do GeoData Pipeline.
"""

from geodata_pipeline.src.main_pipeline import executar_pipeline


def main() -> None:
    """
    Executa o Produto 1.
    """

    executar_pipeline()


if __name__ == "__main__":
    main()