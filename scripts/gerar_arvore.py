"""
===============================================================================
GERAR ÁRVORE DE PASTAS DO PROJETO
===============================================================================

Descrição
---------
Gera um arquivo de texto contendo toda a estrutura de pastas e arquivos
do projeto, ignorando diretórios definidos na lista EXCLUIR_PASTAS.

Autor: Alex Campos
Projeto: monitor_agro
===============================================================================
"""

from pathlib import Path

# =============================================================================
# CONFIGURAÇÕES
# =============================================================================

# Pasta raiz do projeto (onde este script está localizado)
PASTA_RAIZ = Path(__file__).resolve().parent.parent

# Arquivo de saída
ARQUIVO_SAIDA = PASTA_RAIZ / "arvore_projeto.txt"

# Pastas que serão ignoradas
EXCLUIR_PASTAS = {
    ".venv",
    "__pycache__",
    ".git",
    ".idea",
    ".vscode"
}


# =============================================================================
# FUNÇÕES
# =============================================================================

def listar_pasta(pasta: Path, arquivo, prefixo=""):
    """
    Percorre recursivamente as pastas e grava a estrutura em árvore.
    """

    itens = sorted(
        [
            item
            for item in pasta.iterdir()
            if item.name not in EXCLUIR_PASTAS
        ],
        key=lambda x: (x.is_file(), x.name.lower())
    )

    total = len(itens)

    for indice, item in enumerate(itens):

        ultimo = indice == total - 1

        conector = "└── " if ultimo else "├── "

        arquivo.write(prefixo + conector + item.name + "\n")

        if item.is_dir():

            novo_prefixo = prefixo + ("    " if ultimo else "│   ")

            listar_pasta(item, arquivo, novo_prefixo)


# =============================================================================
# FUNÇÃO PRINCIPAL
# =============================================================================

def main():

    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as arquivo:

        arquivo.write(PASTA_RAIZ.name + "\n")

        listar_pasta(PASTA_RAIZ, arquivo)

    print("=" * 60)
    print("Árvore do projeto gerada com sucesso!")
    print(f"Arquivo: {ARQUIVO_SAIDA}")
    print("=" * 60)


# =============================================================================
# EXECUÇÃO
# =============================================================================

if __name__ == "__main__":
    main()