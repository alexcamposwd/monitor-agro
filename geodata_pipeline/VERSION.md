# GeoData Pipeline — Versão 1.0

## Status

Versão consolidada do Produto 1 do projeto `monitor_agro`.

Esta versão representa o fechamento inicial do pipeline de engenharia de dados geoespaciais.

---

## Objetivo

O GeoData Pipeline é responsável por preparar imagens Sentinel-2 para uso nas próximas etapas do projeto.

Ele realiza:

- inventário das imagens;
- validação dos arquivos;
- avaliação de qualidade;
- recorte pela área da fazenda;
- aplicação de máscara;
- cálculo de NDVI;
- cálculo de SAVI;
- exportação dos resultados;
- geração de relatórios de conferência.

---

## Entradas

- Imagens Sentinel-2 L2A;
- Bandas B04;
- Bandas B08;
- Scene Classification Map;
- Shapefile da fazenda.

---

## Saídas

- Inventário das imagens;
- Relatório de conferência por safra;
- NDVI processado;
- SAVI processado;
- Estatísticas básicas;
- Arquivos organizados por safra;
- Arquivos de rastreabilidade.

---

## Safras consideradas

- 2020_21
- 2021_22
- 2022_23
- 2023_24
- 2024_25
- 2025_26

---

## Módulos consolidados

- configuracoes.py
- utilitarios.py
- inicializacao.py
- inventario.py
- validacao.py
- qualidade_imagem.py
- processamento.py
- mascara_nuvem.py
- indices.py
- ndvi.py
- exportacao.py
- rastreabilidade.py
- main_pipeline.py
- main.py

---

## Testes realizados

O Produto 1 foi testado com imagens reais Sentinel-2.

Teste principal:

```bash
python -m geodata_pipeline.testes.teste_produto_1