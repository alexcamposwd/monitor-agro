"""
auditar_scl.py

Ponto de entrada para auditoria dos arquivos SCL.

Execução:

python -m geodata_pipeline.auditar_scl
"""

from geodata_pipeline.src.auditoria_scl import (
    executar_auditoria_scl,
)


def main() -> None:
    """
    Executa a auditoria dos arquivos SCL.
    """

    executar_auditoria_scl()


if __name__ == "__main__":
    main()