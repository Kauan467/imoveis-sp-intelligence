# Fontes de Dados

## 1. ITBI — Transações Imobiliárias
- **Órgão:** Secretaria Municipal da Fazenda de São Paulo
- **URL:** https://prefeitura.sp.gov.br/web/fazenda/w/acesso_a_informacao/31501
- **Formato:** Excel (.xlsx), um arquivo por ano
- **Cobertura:** 2019 até o ano corrente (atualização mensal)
- **Cada linha:** Uma Declaração de Transação Imobiliária (DTI) paga
- **Como baixar:** Acessar o link, baixar os .xlsx, salvar em `data/raw/itbi/`

## 2. IPTU — Cadastro Imobiliário Fiscal
- **Órgão:** GeoSampa / Prefeitura de SP
- **URL:** https://geosampa.prefeitura.sp.gov.br → Download de Arquivos → Cadastro → IPTU
- **Formato:** CSV (~120 MB por ano, ~3M registros)
- **Cobertura:** Desde 1998 (recomendado usar o mais recente)
- **Como baixar:** Acessar GeoSampa, menu lateral → Download → Cadastro → IPTU

## 3. GeoSampa — Dados Geoespaciais
- **URL:** https://geosampa.prefeitura.sp.gov.br
- **Formato:** Shapefile (.shp), KMZ, DXF
- **Camadas úteis:** Distritos, Zoneamento, Estações de Metrô/Trem
- **Como baixar:** Menu lateral → Download de Arquivos → escolher tema

## 4. IBGE — Dados Socioeconômicos
- **URL:** https://www.ibge.gov.br/estatisticas/sociais/populacao.html
- **Dados úteis:** Renda domiciliar, população por distrito, Censo
- **Como baixar:** SIDRA ou download direto

## 5. Índices de Referência (complementares)
- **FIPEZAP:** https://fipezap.zapimoveis.com.br — Índice de preços de venda e aluguel
- **INCC/FGV:** Índice Nacional de Custo da Construção — para estimar custos de reforma
- **Selic/CDI:** Banco Central — para calcular custo de oportunidade
