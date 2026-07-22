# 🌎 GeoData Pipeline

> **Produto 1 do projeto Monitor Agro**

Pipeline de Engenharia de Dados Geoespaciais para preparação de imagens Sentinel-2 destinadas à análise temporal da vegetação em propriedades agrícolas.

---

# Objetivo

O **GeoData Pipeline** é responsável por transformar imagens brutas do satélite Sentinel-2 em dados geoespaciais confiáveis e padronizados, prontos para consumo pelas próximas etapas do projeto.

Este produto **não realiza análises agronômicas**.

Sua responsabilidade é exclusivamente preparar os dados.

---

# O projeto Monitor Agro

O projeto completo será dividido em três produtos independentes.

```text
Monitor Agro
│
├── Produto 1
│   GeoData Pipeline
│
├── Produto 2
│   Agro Analytics
│
└── Produto 3
    Agro Dashboard
```

### Produto 1 — GeoData Pipeline

Responsável por:

* inventário das imagens;
* validação;
* processamento geoespacial;
* remoção de pixels inválidos;
* geração de índices espectrais;
* exportação dos resultados.

---

### Produto 2 — Agro Analytics

Consumirá os dados produzidos pelo Produto 1.

Será responsável por:

* análises temporais;
* comparação entre safras;
* indicadores agrícolas;
* geração de conhecimento.

---

### Produto 3 — Agro Dashboard

Consumirá os resultados do Produto 2.

Será responsável por:

* dashboards;
* gráficos;
* mapas;
* indicadores;
* consultas.

---

# Objetivo do Produto 1

Preparar imagens Sentinel-2 L2A para análises agrícolas futuras.

Entradas:

* imagens Sentinel-2;
* shapefile da fazenda.

Saídas:

* imagens tratadas;
* índices espectrais;
* arquivos CSV;
* GeoTIFF;
* logs.

---

# Fluxo do Pipeline

```text
Inicialização
        │
        ▼
Inventário
        │
        ▼
Validação
        │
        ▼
Qualidade
        │
        ▼
Processamento Espacial
        │
        ▼
Máscara
        │
        ▼
Índices Espectrais
        │
        ▼
Exportação
        │
        ▼
Rastreabilidade
```

---

# Estrutura do Projeto

```text
geodata_pipeline/

├── dados/
│
├── src/
│   ├── configuracoes.py
│   ├── utilitarios.py
│   ├── inicializacao.py
│   ├── inventario.py
│   ├── validacao.py
│   ├── qualidade_imagem.py
│   ├── processamento.py
│   ├── mascara_nuvem.py
│   ├── indices.py
│   ├── ndvi.py
│   ├── exportacao.py
│   ├── rastreabilidade.py
│   └── main_pipeline.py
│
├── testes/
│
├── main.py
│
├── README.md
│
├── CHANGELOG.md
│
└── VERSION.md
```

---

# Dados de Entrada

O pipeline trabalha com imagens Sentinel-2 L2A.

Arquivos utilizados inicialmente:

* Banda B04 (Red)
* Banda B08 (Near Infrared)
* Scene Classification Layer (SCL)
* Shapefile da fazenda

Safras:

* 2020_21
* 2021_22
* 2022_23
* 2023_24
* 2024_25
* 2025_26

---

# Inventário

O inventário identifica automaticamente todas as aquisições Sentinel-2.

São gerados:

* inventário completo;
* relatório por safra;
* quantidade de arquivos;
* quantidade de datas;
* quantidade de imagens completas.

---

# Validação

Cada aquisição é validada antes do processamento.

São verificados:

* existência dos arquivos;
* presença das bandas;
* consistência dos dados.

---

# Qualidade

O pipeline realiza uma avaliação simples da qualidade das imagens.

Nesta versão são avaliados:

* disponibilidade das bandas;
* disponibilidade do SCL;
* aprovação para processamento.

---

# Processamento Espacial

O processamento realiza:

* leitura dos rasters;
* reprojeção quando necessária;
* recorte utilizando o shapefile da fazenda;
* preparação dos arrays.

---

# Máscara

Nesta versão é aplicada uma máscara para remover pixels inválidos.

Quando o SCL oficial não está disponível, utiliza-se um mecanismo alternativo baseado nas bandas espectrais para preservar apenas pixels válidos.

---

# Índices Espectrais

Implementados:

* NDVI
* SAVI

Arquitetura preparada para expansão futura:

* EVI
* NDWI
* GNDVI
* NDRE

---

# Exportação

Resultados gerados:

## Inventário

```text
inventario_sentinel.csv
```

## Relatório

```text
relatorio_conferencia_safras.csv
```

## Índices

GeoTIFF

CSV

---

# Rastreabilidade

O pipeline registra eventos importantes do processamento.

Exemplos:

* início;
* processamento;
* exportação;
* erros.

---

# Testes

Teste principal:

```bash
python -m geodata_pipeline.testes.teste_produto_1
```

O teste executa:

* inicialização;
* inventário;
* validação;
* processamento;
* NDVI;
* SAVI;
* estatísticas.

---

# Como executar

Na raiz do projeto:

```bash
python -m geodata_pipeline.main
```

---

# Bibliotecas

* Python 3
* NumPy
* Pandas
* Rasterio
* GeoPandas
* Matplotlib

---

# Arquitetura

O projeto foi desenvolvido seguindo os princípios:

* programação estruturada;
* sem Programação Orientada a Objetos;
* funções pequenas;
* módulos independentes;
* baixo acoplamento;
* alta legibilidade;
* código didático.

---

# Limitações da versão 1.0

Atualmente o conjunto de dados utiliza um Scene Classification Map que aparenta estar em formato visualizado/normalizado.

Quando o SCL não apresenta as classes oficiais do Sentinel-2, o pipeline utiliza uma estratégia alternativa baseada nas bandas espectrais para identificar pixels válidos.

Essa limitação será eliminada em versões futuras utilizando o SCL Raw oficial.

---

# Roadmap

## Versão 1.1

* melhoria da máscara de nuvens;
* validações adicionais;
* otimização do processamento.

## Produto 2

Agro Analytics

* análise temporal;
* comparação entre safras;
* estatísticas agrícolas;
* geração de indicadores.

## Produto 3

Agro Dashboard

* dashboards;
* mapas;
* gráficos;
* consultas;
* indicadores.

---

# Objetivo Acadêmico e Profissional

Este projeto está sendo desenvolvido como portfólio técnico para demonstrar competências em:

* Ciência de Dados;
* Sensoriamento Remoto;
* Geoprocessamento;
* Engenharia de Dados;
* Processamento Digital de Imagens;
* Python;
* Agricultura de Precisão;
* Organização de Projetos;
* Boas Práticas de Desenvolvimento.

O foco é demonstrar uma arquitetura simples, organizada, reproduzível e de fácil manutenção, adequada ao contexto de um projeto de portfólio voltado para oportunidades em Ciência de Dados aplicada ao Agronegócio.
