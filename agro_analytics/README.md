# Agro Analytics

## Produto 2 do projeto Monitor Agro

O Agro Analytics é responsável por transformar os dados produzidos pelo GeoData Pipeline em informações analíticas para apoio à interpretação agrícola.

Este produto não realiza processamento de imagens Sentinel-2 nem gera dashboards. Sua função é consolidar dados, calcular indicadores e produzir datasets analíticos que serão consumidos pelo Agro Dashboard.

---

# Objetivos

* organizar séries temporais;
* consolidar estatísticas agrícolas;
* comparar safras;
* gerar indicadores;
* identificar anomalias;
* classificar safras;
* produzir datasets para visualização.

---

# Arquitetura

```text
GeoData Pipeline
        │
        ▼
Agro Analytics
        │
        ▼
Agro Dashboard
```

---

# Estrutura

```text
agro_analytics/

├── src/
├── testes/
├── main.py
├── README.md
├── VERSION.md
├── CHANGELOG.md
└── RELATORIO_TECNICO.md
```

---

# Pipeline

```text
Leitura
      │
Validação
      │
Séries Temporais
      │
Estatísticas
      │
Indicadores
      │
Anomalias
      │
Classificação
      │
Exportação
```

---

# Módulos

* configuracoes.py
* utilitarios.py
* leitura.py
* validacao.py
* series_temporais.py
* estatisticas.py
* indicadores.py
* anomalias.py
* classificacao.py
* exportacao.py
* rastreabilidade.py
* main_pipeline.py

---

# Dados de entrada

Recebidos exclusivamente do GeoData Pipeline.

* inventario_sentinel.csv
* relatorio_conferencia_safras.csv
* estatísticas dos índices espectrais

---

# Dados produzidos

* analise_temporal.csv
* comparacao_safras.csv
* indicadores_agricolas.csv
* resumo_fazenda.csv
* dataset_dashboard.csv

---

# Testes

O projeto possui teste de integração que valida todas as etapas do pipeline.

Execução:

```bash
python -m agro_analytics.testes.teste_produto_2
```

---

# Tecnologias

* Python 3
* Pandas
* NumPy

---

# Filosofia

* programação estruturada;
* sem Programação Orientada a Objetos;
* apenas funções;
* módulos independentes;
* código simples;
* foco em portfólio para Ciência de Dados aplicada ao Agronegócio.
