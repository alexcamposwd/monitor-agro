# Changelog — GeoData Pipeline

## v1.0

### Adicionado

- Estrutura inicial do Produto 1.
- Configurações centrais do projeto.
- Inicialização do ambiente.
- Inventário automático das imagens Sentinel-2.
- Relatório de conferência por safra.
- Contagem de:
  - total de arquivos;
  - total de datas;
  - total de imagens completas.
- Validação dos arquivos raster.
- Avaliação simples de qualidade.
- Processamento espacial com recorte pelo shapefile da fazenda.
- Máscara de pixels válidos.
- Cálculo de NDVI.
- Cálculo de SAVI.
- Estatísticas básicas de NDVI.
- Exportação dos resultados.
- Rastreabilidade básica.
- Teste de integração do Produto 1.

### Corrigido

- Diferença entre quantidade de arquivos raster e quantidade de imagens processáveis.
- Perda de colunas entre inventário, qualidade e processamento.
- Erro de processamento causado por ausência de caminhos B04, B08 e SCL.
- Problema com SCL visualizado/normalizado sem classes oficiais.

### Observações

- O Produto 1 está funcional como pipeline inicial.
- A máscara de nuvem definitiva depende do uso do SCL Raw oficial.
- A versão atual está pronta para alimentar o Produto 2: Agro Analytics.