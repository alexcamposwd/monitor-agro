# 🌱 Monitor Agro

## Plataforma de Monitoramento Agrícola utilizando Ciência de Dados, Sensoriamento Remoto e Inteligência Artificial

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Sentinel-2](https://img.shields.io/badge/Satellite-Sentinel--2-green)
![QGIS](https://img.shields.io/badge/GIS-QGIS-orange)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)
![Status](https://img.shields.io/badge/Status-v1.0.0-success)

---

# 📌 Sobre o Projeto

O **Monitor Agro** é uma plataforma de Ciência de Dados aplicada ao Agronegócio desenvolvida para transformar imagens de satélite Sentinel-2 em informações analíticas para acompanhamento temporal da vegetação agrícola.

O projeto integra:

- Engenharia de Dados Geoespaciais;
- Processamento de imagens orbitais;
- Sensoriamento Remoto;
- Índices espectrais de vegetação;
- Análise temporal de safras;
- Estatística aplicada;
- Visualização interativa de dados.

O objetivo principal é demonstrar como dados espaciais podem ser transformados em indicadores úteis para apoiar decisões agrícolas.

---

# 🎯 Objetivo

Construir uma solução completa capaz de:

- coletar e organizar imagens Sentinel-2;
- preparar dados geoespaciais;
- calcular índices de vegetação;
- analisar evolução temporal da cobertura vegetal;
- comparar diferentes safras;
- identificar padrões e anomalias;
- disponibilizar informações através de um dashboard interativo.

---

# 🚜 Contexto Agrícola

O acompanhamento da vegetação por imagens de satélite permite analisar:

- desenvolvimento das culturas;
- evolução do vigor vegetativo;
- comportamento entre safras;
- períodos de crescimento;
- variações temporais;
- possíveis eventos anormais.

O projeto utiliza principalmente o índice:

## NDVI — Normalized Difference Vegetation Index

O NDVI é calculado utilizando:

\[
NDVI = \frac{NIR - RED}{NIR + RED}
\]

Onde:

- **NIR** → Banda infravermelho próximo (B08 Sentinel-2)
- **RED** → Banda vermelho (B04 Sentinel-2)

Valores próximos de:

| NDVI | Interpretação |
|---|---|
| < 0 | Água, sombra ou solo exposto |
| 0 - 0.3 | Baixa vegetação |
| 0.3 - 0.6 | Vegetação intermediária |
| > 0.6 | Alta atividade vegetativa |

---

# 🏗️ Arquitetura Geral

O Monitor Agro foi desenvolvido em três produtos independentes e integrados.

             Sentinel-2
                 |
                 |
                 v
    +-------------------------+
    | Produto 1               |
    | GeoData Pipeline        |
    |                         |
    | Engenharia Geoespacial |
    +-------------------------+
                 |
                 |
                 v
    +-------------------------+
    | Produto 2               |
    | Agro Analytics          |
    |                         |
    | Estatística e Indicadores|
    +-------------------------+
                 |
                 |
                 v
    +-------------------------+
    | Produto 3               |
    | Agro Dashboard          |
    |                         |
    | Visualização Streamlit |
    +-------------------------+

---

# 📦 Produtos Desenvolvidos

# Produto 1 — GeoData Pipeline

## Engenharia de Dados Geoespaciais

Responsável por transformar imagens brutas Sentinel-2 em dados organizados e preparados para análise.

## Principais funcionalidades

### Inventário automático

Organização das imagens:
- safra;
- data de aquisição;
- bandas disponíveis;
- arquivos associados.

### Processamento Sentinel-2

Entrada:
B04 - Red
B08 - NIR
SCL - Scene Classification Layer

Processos:
- leitura dos rasters;
- validação estrutural;
- recorte pela área agrícola;
- padronização espacial;
- geração dos índices.

### Cálculo NDVI

Geração dos mapas:

dados/processado/
├── 2020_21
│ └── ndvi
│
├── 2021_22
│ └── ndvi
│
├── ...

### Auditoria de qualidade

O pipeline realiza auditoria dos arquivos disponíveis.

Avaliações:
- existência dos arquivos;
- consistência estrutural;
- formato do SCL;
- disponibilidade de avaliação atmosférica.

Observação:

Os arquivos SCL disponíveis na versão atual foram identificados como não compatíveis com classes categóricas oficiais do Sentinel-2.

Portanto:

Validade estrutural:
OK

Qualidade atmosférica:
Não avaliada

Essa limitação é registrada explicitamente no sistema.

# Produto 2 — Agro Analytics

## Análise Temporal das Safras

Responsável por transformar mapas NDVI em indicadores agrícolas.

## Funcionalidades

### Série temporal NDVI

Análise:
- evolução mensal;
- comportamento por safra;
- tendências vegetativas.

### Estatísticas agrícolas

São calculados:
- NDVI médio;
- NDVI mínimo;
- NDVI máximo;
- desvio padrão;
- quantidade de observações;
- quantidade de pixels válidos.

### Indicadores de safra

Exemplos:
- pico de NDVI;
- data do pico;
- menor NDVI;
- amplitude vegetativa;
- classificação de vigor.

### Detecção de anomalias

Identificação de:
- saltos bruscos;
- quedas bruscas;
- alterações fora do padrão temporal.

# Produto 3 — Agro Dashboard

## Plataforma Visual Interativa

Dashboard desenvolvido utilizando:
- Streamlit;
- Plotly;
- Python.

# Funcionalidades do Dashboard

## Página Inicial

Apresenta:
- visão geral da fazenda;
- quantidade de imagens processadas;
- safras analisadas;
- indicadores principais;
- evolução temporal.

## Indicadores

Apresenta:
- comparação entre safras;
- NDVI médio;
- desempenho vegetativo;
- gráficos interativos.

## Mapas NDVI

Permite:
- selecionar safra;
- selecionar data;
- visualizar mapa NDVI correspondente.

## Séries Temporais

Apresenta:
- evolução do NDVI;
- comportamento por safra;
- análise histórica.

## Qualidade das Imagens

Apresenta:
- auditoria das imagens;
- validade estrutural;
- disponibilidade da avaliação atmosférica;
- limitações conhecidas.

# 🎞️ Animação Temporal NDVI

O projeto possui uma animação temporal mostrando:
- desenvolvimento da vegetação;
- evolução mensal;
- sequência completa das safras.

Características:
- uma imagem representativa por mês;
- todas as safras em sequência;
- reprodução contínua;
- identificação da safra e período.

# 📊 Dados Analisados

## Safras

O projeto contempla:
2020_21
2021_22
2022_23
2023_24
2024_25
2025_26

## Imagens processadas

Total:
132 aquisições Sentinel-2

Distribuição:
| Safra | Imagens |
|---|---:|
|2020_21|23|
|2021_22|24|
|2022_23|21|
|2023_24|37|
|2024_25|14|
|2025_26|13|

# 🛠️ Tecnologias Utilizadas

## Linguagem

- Python 3

## Ciência de Dados

- Pandas
- NumPy
- Scikit-learn (estrutura preparada para evolução)

## Geoprocessamento

- Rasterio
- GeoPandas
- Shapely
- QGIS

## Sensoriamento Remoto

- Sentinel-2
- Índices espectrais
- NDVI

## Visualização

- Streamlit
- Plotly
- Matplotlib

# 📁 Estrutura do Projeto

monitor_agro/
│
├── geodata_pipeline/
│ ├── src/
│ ├── testes/
│ └── main.py
│
├── agro_analytics/
│ ├── src/
│ ├── testes/
│ └── main.py
│
├── agro_dashboard/
│ ├── pages/
│ ├── src/
│ └── main.py
│
├── dados/
│ ├── bruto/
│ ├── processado/
│ ├── analytics/
│ └── dashboard/
│
├── docs/
│
├── requirements.txt
│
└── README.md

# ▶️ Como Executar

## 1. Criar ambiente virtual

```bash
python -m venv .venv

Ativar:

Windows:
.venv\Scripts\activate

2. Instalar dependências
pip install -r requirements.txt

Executar GeoData Pipeline
python -m geodata_pipeline.main

Executar Agro Analytics
python -m agro_analytics.main

Executar Dashboard
python -m streamlit cache clear
python -m streamlit run agro_dashboard/main.py

# 🚧 Limitações Conhecidas
Avaliação atmosférica Sentinel-2

A versão atual depende dos arquivos SCL disponíveis.

Durante auditoria foi identificado:

132 imagens auditadas

SCL oficial avaliável:
0

Qualidade atmosférica:
Não avaliada

O pipeline mantém essa informação explícita para evitar conclusões incorretas.

# 👨‍💻 Autor
Alex Campos

Cientista de Dados | Analista de Dados | Desenvolvedor

Especialização prática em:

Ciência de Dados aplicada ao Agronegócio;
Sensoriamento Remoto;
Agricultura Digital;
Geoprocessamento;
Inteligência Artificial.


#📌 Status do Projeto
Monitor Agro v1.0.0

Status:
✅ Estável

Produtos:
✅ GeoData Pipeline
✅ Agro Analytics
✅ Agro Dashboard

## 🌱 Transformando dados espaciais em inteligência para o campo.

