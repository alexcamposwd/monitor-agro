"""
utilitarios.py

Funções auxiliares reutilizáveis do Produto 1: GeoData Pipeline.

Este módulo contém funções genéricas para:
- criação de diretórios;
- validação de arquivos e pastas;
- listagem de arquivos;
- manipulação simples de datas;
- exibição de mensagens padronizadas.

Regra do projeto:
- Não utilizar POO;
- Não utilizar classes;
- Apenas funções simples, reutilizáveis e bem documentadas.
"""

from pathlib import Path
from datetime import datetime
from typing import Iterable, List, Optional


# ============================================================
# FUNÇÕES DE DIRETÓRIOS
# ============================================================

def criar_diretorio(caminho: Path) -> None:
    """
    Cria um diretório caso ele ainda não exista.

    Parameters
    ----------
    caminho : Path
        Caminho do diretório que será criado.
    """

    caminho.mkdir(parents=True, exist_ok=True)


def criar_diretorios(caminhos: Iterable[Path]) -> None:
    """
    Cria vários diretórios.

    Parameters
    ----------
    caminhos : Iterable[Path]
        Lista ou conjunto de caminhos a serem criados.
    """

    for caminho in caminhos:
        criar_diretorio(caminho)


def diretorio_existe(caminho: Path) -> bool:
    """
    Verifica se um diretório existe.

    Parameters
    ----------
    caminho : Path
        Caminho do diretório.

    Returns
    -------
    bool
        True se o diretório existir, False caso contrário.
    """

    return caminho.exists() and caminho.is_dir()


def arquivo_existe(caminho: Path) -> bool:
    """
    Verifica se um arquivo existe.

    Parameters
    ----------
    caminho : Path
        Caminho do arquivo.

    Returns
    -------
    bool
        True se o arquivo existir, False caso contrário.
    """

    return caminho.exists() and caminho.is_file()


# ============================================================
# FUNÇÕES DE LISTAGEM
# ============================================================

def listar_arquivos_por_extensao(
    caminho_pasta: Path,
    extensoes: List[str],
    recursivo: bool = False
) -> List[Path]:
    """
    Lista arquivos por extensão dentro de uma pasta.

    Parameters
    ----------
    caminho_pasta : Path
        Pasta onde os arquivos serão procurados.

    extensoes : list[str]
        Lista de extensões. Exemplo: [".tif", ".tiff"].

    recursivo : bool
        Se True, busca também nas subpastas.

    Returns
    -------
    list[Path]
        Lista de arquivos encontrados.
    """

    if not diretorio_existe(caminho_pasta):
        return []

    extensoes_normalizadas = [
        extensao.lower() for extensao in extensoes
    ]

    padrao_busca = "**/*" if recursivo else "*"

    arquivos_encontrados = []

    for arquivo in caminho_pasta.glob(padrao_busca):
        if arquivo.is_file() and arquivo.suffix.lower() in extensoes_normalizadas:
            arquivos_encontrados.append(arquivo)

    return sorted(arquivos_encontrados)


def listar_subdiretorios(caminho_pasta: Path) -> List[Path]:
    """
    Lista os subdiretórios existentes dentro de uma pasta.

    Parameters
    ----------
    caminho_pasta : Path
        Pasta principal.

    Returns
    -------
    list[Path]
        Lista de subdiretórios encontrados.
    """

    if not diretorio_existe(caminho_pasta):
        return []

    subdiretorios = [
        item for item in caminho_pasta.iterdir()
        if item.is_dir()
    ]

    return sorted(subdiretorios)


# ============================================================
# FUNÇÕES DE DATAS
# ============================================================

def obter_data_hora_atual() -> str:
    """
    Retorna a data e hora atual no formato texto.

    Returns
    -------
    str
        Data e hora no formato YYYY-MM-DD HH:MM:SS.
    """

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def extrair_data_do_nome_arquivo(nome_arquivo: str) -> Optional[str]:
    """
    Extrai a data inicial do nome de um arquivo Sentinel-2.

    Exemplo de nome:
    2024-10-02-00_00_2024-10-02-23_59_Sentinel-2_L2A_B04_(Raw).tiff

    Resultado:
    2024-10-02

    Parameters
    ----------
    nome_arquivo : str
        Nome do arquivo Sentinel-2.

    Returns
    -------
    str | None
        Data no formato YYYY-MM-DD ou None se não encontrar.
    """

    partes = nome_arquivo.split("-")

    if len(partes) < 3:
        return None

    ano = partes[0]
    mes = partes[1]
    dia = partes[2]

    data_texto = f"{ano}-{mes}-{dia}"

    try:
        datetime.strptime(data_texto, "%Y-%m-%d")
        return data_texto
    except ValueError:
        return None


def converter_texto_para_data(data_texto: str) -> Optional[datetime]:
    """
    Converte texto de data para objeto datetime.

    Parameters
    ----------
    data_texto : str
        Data em formato YYYY-MM-DD.

    Returns
    -------
    datetime | None
        Objeto datetime ou None se houver erro.
    """

    try:
        return datetime.strptime(data_texto, "%Y-%m-%d")
    except ValueError:
        return None


# ============================================================
# FUNÇÕES DE TEXTO
# ============================================================

def normalizar_texto(texto: str) -> str:
    """
    Normaliza texto para facilitar comparações.

    Parameters
    ----------
    texto : str
        Texto original.

    Returns
    -------
    str
        Texto em minúsculas e sem espaços extras.
    """

    return texto.strip().lower()


def contem_texto(nome_arquivo: str, texto_procurado: str) -> bool:
    """
    Verifica se um texto existe dentro do nome do arquivo.

    A comparação ignora maiúsculas e minúsculas.

    Parameters
    ----------
    nome_arquivo : str
        Nome do arquivo.

    texto_procurado : str
        Texto a procurar.

    Returns
    -------
    bool
        True se encontrar, False caso contrário.
    """

    return normalizar_texto(texto_procurado) in normalizar_texto(nome_arquivo)


# ============================================================
# FUNÇÕES DE MENSAGENS
# ============================================================

def imprimir_cabecalho(titulo: str) -> None:
    """
    Imprime um cabeçalho simples no terminal.

    Parameters
    ----------
    titulo : str
        Título a ser exibido.
    """

    linha = "=" * 70
    print("\n" + linha)
    print(titulo)
    print(linha)


def imprimir_sucesso(mensagem: str) -> None:
    """
    Imprime uma mensagem de sucesso.

    Parameters
    ----------
    mensagem : str
        Mensagem a ser exibida.
    """

    print(f"[OK] {mensagem}")


def imprimir_aviso(mensagem: str) -> None:
    """
    Imprime uma mensagem de aviso.

    Parameters
    ----------
    mensagem : str
        Mensagem a ser exibida.
    """

    print(f"[AVISO] {mensagem}")


def imprimir_erro(mensagem: str) -> None:
    """
    Imprime uma mensagem de erro.

    Parameters
    ----------
    mensagem : str
        Mensagem a ser exibida.
    """

    print(f"[ERRO] {mensagem}")


# ============================================================
# FUNÇÕES DE VALIDAÇÃO SIMPLES
# ============================================================

def validar_caminhos_obrigatorios(caminhos: Iterable[Path]) -> bool:
    """
    Valida se todos os caminhos obrigatórios existem.

    Parameters
    ----------
    caminhos : Iterable[Path]
        Lista de caminhos obrigatórios.

    Returns
    -------
    bool
        True se todos existirem, False caso contrário.
    """

    todos_existem = True

    for caminho in caminhos:
        if not caminho.exists():
            imprimir_erro(f"Caminho não encontrado: {caminho}")
            todos_existem = False
        else:
            imprimir_sucesso(f"Caminho encontrado: {caminho}")

    return todos_existem