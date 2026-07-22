"""
gerar_gif_ndvi.py

Ponto de entrada para geração do GIF temporal do NDVI.

Execução:

python -m geodata_pipeline.gerar_gif_ndvi
"""

from geodata_pipeline.src.gif_ndvi import (
    gerar_gif_ndvi_safras,
)


def main() -> None:
    """
    Gera o GIF com a evolução mensal de todas as safras.
    """

    gerar_gif_ndvi_safras()


if __name__ == "__main__":
    main()