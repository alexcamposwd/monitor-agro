# Relatório Técnico — GeoData Pipeline

**Projeto:** Monitor Agro

**Produto:** GeoData Pipeline

**Versão:** 1.0

**Status:** Consolidado

---

# 1. Objetivo

O GeoData Pipeline é o primeiro produto do projeto **Monitor Agro**.

Sua responsabilidade é transformar imagens Sentinel-2 brutas em dados geoespaciais padronizados, confiáveis e organizados para consumo pelas aplicações seguintes.

O produto não realiza análises agronômicas, previsões ou dashboards.

Seu foco é exclusivamente a preparação dos dados.

---

# 2. Escopo

Entradas:

* Imagens Sentinel-2 L2A
* Banda B04
* Banda B08
* Scene Classification Layer (SCL)
* Shapefile da fazenda

Saídas:

* Inventário das imagens
* Relatórios de conferência
* Índices espectrais
* Estatísticas básicas
* Arquivos GeoTIFF
* Arquivos CSV
* Logs de rastreabilidade

---

# 3. Arquitetura

O produto foi desenvolvido utilizando programação estruturada.

Não foram utilizadas classes nem Programação Orientada a Objetos.

Cada módulo possui responsabilidade única.

A arquitetura busca baixo acoplamento e alta legibilidade.

---

# 4. Pipeline

Fluxo de processamento:

```text
Inicialização
        │
Inventário
        │
Validação
        │
Qualidade
        │
Processamento Espacial
        │
Máscara
        │
Índices Espectrais
        │
Exportação
        │
Rastreabilidade
```

---

# 5. Módulos implementados

* configuracoes.py
* utilitarios.py
* inicializacao.py
* inventario.py
* validacao.py
* qualidade_imagem.py
* processamento.py
* mascara_nuvem.py
* indices.py
* ndvi.py
* exportacao.py
* rastreabilidade.py
* main_pipeline.py
* main.py

---

# 6. Inventário

O inventário foi projetado para trabalhar com dois níveis de informação.

## Arquivos

Cada banda Sentinel-2 é considerada um arquivo individual.

Exemplos:

* B01
* B02
* B03
* B04
* B08
* B11
* B12
* SCL

## Aquisições

Uma aquisição representa uma única data de imageamento.

Uma aquisição é considerada completa quando possui:

* Banda B04
* Banda B08
* SCL

Essa separação evita confusão entre quantidade de arquivos raster e quantidade de imagens efetivamente processáveis.

---

# 7. Processamento Espacial

O processamento realiza:

* leitura dos rasters;
* recorte utilizando o shapefile da fazenda;
* reprojeção quando necessária;
* preparação dos arrays para processamento.

---

# 8. Índices implementados

Atualmente o pipeline calcula:

* NDVI
* SAVI

A arquitetura foi preparada para inclusão futura de novos índices espectrais.

---

# 9. Testes realizados

Foram realizados testes utilizando imagens reais das seis safras previstas.

Os testes validaram:

* inicialização do projeto;
* inventário;
* validação;
* qualidade;
* processamento espacial;
* aplicação da máscara;
* cálculo do NDVI;
* cálculo do SAVI;
* geração de estatísticas.

---

# 10. Resultados obtidos

O pipeline executou com sucesso utilizando imagens Sentinel-2 reais.

Foram obtidos:

* inventário consistente;
* processamento espacial funcional;
* geração de índices espectrais;
* estatísticas válidas de NDVI;
* organização dos resultados por safra.

---

# 11. Limitações conhecidas

Durante a validação foi identificado que o arquivo Scene Classification utilizado apresenta características compatíveis com uma versão visualizada/normalizada.

Por esse motivo, foi implementado um mecanismo alternativo para identificação de pixels válidos baseado nas bandas espectrais quando o SCL não apresenta as classes oficiais.

Essa limitação será eliminada em versões futuras mediante utilização do SCL Raw oficial.

---

# 12. Decisões de engenharia

Durante o desenvolvimento foram adotadas as seguintes decisões:

* programação estruturada;
* módulos pequenos;
* funções com responsabilidade única;
* baixo acoplamento;
* nomenclatura padronizada;
* código simples e didático;
* separação entre processamento e análise.

---

# 13. Produtos do projeto

O Monitor Agro está organizado em três produtos independentes.

## Produto 1

GeoData Pipeline

Responsável pela preparação dos dados geoespaciais.

## Produto 2

Agro Analytics

Responsável pela análise temporal, geração de indicadores e produção de conhecimento a partir dos dados processados.

## Produto 3

Agro Dashboard

Responsável pela apresentação dos resultados por meio de dashboards, mapas, gráficos e consultas.

---

# 14. Próximas evoluções

### Produto 1

* utilização do SCL Raw oficial;
* melhoria da máscara de nuvens;
* ampliação dos testes automatizados;
* otimização do processamento.

### Produto 2

* análises temporais;
* comparação entre safras;
* estatísticas agrícolas;
* indicadores de vigor vegetativo;
* geração de conjuntos de dados analíticos.

### Produto 3

* dashboards interativos;
* mapas temáticos;
* séries temporais;
* consultas orientadas a indicadores.

---

# 15. Conclusão

A versão 1.0 do GeoData Pipeline atende ao objetivo proposto de preparar imagens Sentinel-2 para análises agrícolas posteriores.

O produto encontra-se consolidado como primeira etapa do projeto Monitor Agro e fornece uma base consistente para o desenvolvimento do Produto 2 — Agro Analytics.
