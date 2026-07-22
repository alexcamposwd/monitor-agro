# Especificação Técnica — Agro Dashboard

## Projeto

Monitor Agro

## Produto

Agro Dashboard

## Versão

1.0

## Status

Planejamento oficial

---

# 1. Objetivo

O Agro Dashboard é o terceiro produto do projeto Monitor Agro.

Sua função é apresentar, de forma visual e interativa, os resultados gerados pelo Agro Analytics.

Este produto não realiza processamento de imagens, não calcula índices espectrais e não executa análises estatísticas pesadas.

Ele apenas consome os datasets analíticos já produzidos.

---

# 2. Entrada de dados

O dashboard consumirá exclusivamente arquivos da pasta:

```text
dados/analytics/
```

Arquivos esperados:

```text
analise_temporal.csv
comparacao_safras.csv
indicadores_agricolas.csv
resumo_fazenda.csv
dataset_dashboard.csv
rastreabilidade_analytics.csv
```

---

# 3. Saída de dados

O dashboard poderá gerar arquivos auxiliares em:

```text
dados/dashboard/
```

Exemplos:

```text
relatorios_exportados/
prints/
snapshots/
```

---

# 4. Responsabilidades

O Agro Dashboard deverá:

* exibir KPIs principais;
* permitir comparação entre safras;
* mostrar evolução temporal do NDVI;
* apresentar indicadores agrícolas;
* listar anomalias;
* permitir filtros por safra e período;
* permitir exportação de tabelas.

---

# 5. Não faz

O Agro Dashboard não deverá:

* ler imagens Sentinel-2;
* acessar `dados/bruto/`;
* acessar `dados/processado/`;
* calcular NDVI;
* calcular SAVI;
* aplicar máscara;
* fazer processamento geoespacial;
* gerar análises do zero.

---

# 6. Estrutura proposta

```text
agro_dashboard/
├── main.py
│
├── src/
│   ├── __init__.py
│   ├── configuracoes.py
│   ├── leitura.py
│   ├── filtros.py
│   ├── indicadores.py
│   ├── graficos.py
│   ├── tabelas.py
│   ├── layout.py
│   └── main_dashboard.py
│
├── testes/
│   ├── __init__.py
│   └── teste_dashboard.py
│
├── README.md
├── VERSION.md
├── CHANGELOG.md
└── RELATORIO_TECNICO.md
```

---

# 7. Páginas previstas

## Página 1 — Visão Geral

Objetivo:

Mostrar o resumo geral da fazenda.

Componentes:

* total de safras analisadas;
* melhor safra;
* pior safra;
* NDVI médio geral;
* tabela resumo.

---

## Página 2 — Comparação entre Safras

Objetivo:

Comparar o desempenho das safras.

Componentes:

* gráfico de barras de NDVI médio por safra;
* tabela comparativa;
* classificação da safra;
* amplitude NDVI.

---

## Página 3 — Série Temporal

Objetivo:

Mostrar a evolução temporal dos índices.

Componentes:

* gráfico de linha por data;
* filtro por safra;
* tabela temporal;
* observações por período.

---

## Página 4 — Indicadores Agrícolas

Objetivo:

Apresentar indicadores gerados pelo Produto 2.

Componentes:

* pico de NDVI;
* data do pico;
* menor NDVI;
* amplitude;
* classificação de vigor.

---

## Página 5 — Anomalias

Objetivo:

Exibir eventos temporais relevantes.

Componentes:

* quedas bruscas;
* saltos bruscos;
* tabela filtrável;
* quantidade de anomalias por safra.

---

## Página 6 — Exportação

Objetivo:

Permitir baixar os datasets analíticos.

Componentes:

* download de CSV;
* exportação das tabelas;
* acesso aos arquivos usados pelo dashboard.

---

# 8. Tecnologias

* Python
* Streamlit
* Pandas
* Plotly

---

# 9. Princípios de desenvolvimento

O produto seguirá os mesmos princípios do projeto Monitor Agro:

* programação estruturada;
* sem POO;
* sem classes;
* código simples;
* funções pequenas;
* módulos independentes;
* fácil manutenção;
* foco em portfólio.

---

# 10. Fluxo do dashboard

```text
Leitura dos CSVs
        ↓
Validação simples
        ↓
Filtros
        ↓
KPIs
        ↓
Gráficos
        ↓
Tabelas
        ↓
Exportação
```

---

# 11. Perguntas que o dashboard deve responder

* Qual foi a melhor safra?
* Qual foi a pior safra?
* Qual safra teve maior NDVI médio?
* Em que data ocorreu o pico de vegetação?
* Qual safra apresentou maior amplitude?
* Houve quedas bruscas de vigor?
* Como o NDVI evoluiu ao longo do tempo?
* Quantas imagens foram usadas por safra?

---

# 12. Critério de conclusão da v1.0

A versão 1.0 do Agro Dashboard será considerada concluída quando:

* carregar todos os datasets de `dados/analytics/`;
* exibir KPIs gerais;
* exibir comparação entre safras;
* exibir série temporal;
* exibir indicadores agrícolas;
* exibir anomalias;
* permitir download dos dados;
* executar via Streamlit sem erros.

---

# 13. Relação com os produtos anteriores

```text
GeoData Pipeline
        ↓
dados/processado/
        ↓
Agro Analytics
        ↓
dados/analytics/
        ↓
Agro Dashboard
```

O Agro Dashboard consome apenas os arquivos produzidos pelo Agro Analytics.
