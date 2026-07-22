"""
gerar_qualidade.py

Ponto de entrada para geração do dataset consolidado
de qualidade das imagens.

Execução:

python -m geodata_pipeline.gerar_qualidade
"""

from geodata_pipeline.src.qualidade_dataset import (
    gerar_dataset_qualidade,
)


def main() -> None:
    """
    Gera o arquivo qualidade_imagens.csv.
    """

    gerar_dataset_qualidade()


if __name__ == "__main__":
    main()