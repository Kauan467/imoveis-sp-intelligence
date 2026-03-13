# 🏠 Inteligência Imobiliária SP

Sistema de análise do mercado imobiliário de São Paulo utilizando dados públicos oficiais da Prefeitura.

Analisa **448 mil transações reais** (ITBI 2022-2024) cruzadas com o cadastro de **3 milhões de imóveis** (IPTU) para identificar oportunidades de compra, sazonalidade de preços e potencial de valorização por reforma.

![Dashboard - Visão Geral](screenshots/01_visao_geral.png)

---

## 📊 O que o sistema revela

- **R$ 2,39 trilhões** movimentados em 3 anos no mercado imobiliário de SP
- **21.751 oportunidades** de compra identificadas (imóveis vendidos abaixo da mediana do bairro)
- **12% de variação sazonal** — comprar em janeiro custa menos que em abril
- **ROI de 200%+** em reformas estéticas simples (pintura de fachada)

## 🖥️ Dashboard (Power BI)

5 páginas interativas com tema visual customizado (Warm Earth):

| Página | Pergunta que responde |
|--------|----------------------|
| Visão Geral | O mercado está crescendo ou caindo? |
| Oportunidades | Onde estão os imóveis abaixo do preço? |
| Sazonalidade | Qual o melhor mês para comprar? |
| Bairros | Qual bairro tem melhor custo-benefício? |
| Simulador de Reforma | Qual reforma dá mais retorno? |

<details>
<summary>📸 Screenshots de todas as páginas</summary>

### Visão Geral
![Visão Geral](screenshots/01_visao_geral.png)

### Oportunidades de Compra
![Oportunidades](screenshots/02_oportunidades.png)

### Sazonalidade
![Sazonalidade](screenshots/03_sazonalidade.png)

### Análise por Bairro
![Bairros](screenshots/04_bairros.png)

### Simulador de Reforma
![Simulador](screenshots/05_simulador_reforma.png)

</details>

---

## 🏗️ Arquitetura

```
Fontes Públicas          Pipeline Python         PostgreSQL            Power BI
┌──────────┐            ┌──────────────┐        ┌──────────┐        ┌──────────┐
│ ITBI     │───────────▶│ Download     │        │ Tabelas  │        │ 5 Páginas│
│ (448K)   │            │ Limpeza      │───────▶│ Views    │───────▶│ Filtros  │
│ IPTU     │───────────▶│ Cruzamento   │        │ Scores   │        │ KPIs     │
│ (3M+)    │            │ Enriquecim.  │        │          │        │          │
└──────────┘            └──────────────┘        └──────────┘        └──────────┘
```

## 🛠️ Stack

- **Python 3.10+** — Pipeline ETL (pandas, requests, openpyxl)
- **PostgreSQL** — Armazenamento e lógica de negócio (views, scores, rankings)
- **Power BI Desktop** — Dashboard interativo com DAX e formatação condicional
- **SQL** — Views analíticas para oportunidades, sazonalidade e comparativo de bairros

## 📁 Estrutura do Projeto

```
imoveis-sp-intelligence/
├── src/
│   ├── ingestion/            # Download das fontes públicas
│   │   ├── download_itbi.py
│   │   ├── download_iptu.py
│   │   └── download_geosampa.py
│   ├── processing/           # Limpeza e cruzamento
│   │   ├── clean_itbi.py     # Mapeamento de colunas ITBI (varia por ano)
│   │   ├── clean_iptu.py     # Limpeza do cadastro IPTU
│   │   ├── merge_datasets.py
│   │   └── enrich_data.py
│   ├── analysis/             # Modelos de análise
│   │   ├── opportunity_score.py
│   │   ├── seasonality.py
│   │   └── roi_simulator.py
│   ├── database/
│   │   └── load_data.py
│   └── utils/
│       └── constants.py
├── sql/
│   ├── create_tables.sql     # Schema do banco
│   ├── create_views.sql      # Views analíticas (score, sazonalidade, bairros)
│   └── sample_queries.sql
├── docs/
│   ├── fontes_dados.md
│   ├── dicionario_dados.md
│   └── arquitetura.md
├── powerbi/
│   └── medidas_dax.md        # Medidas DAX documentadas
├── notebooks/
│   └── 01_exploracao_itbi.ipynb
├── screenshots/
├── tests/
│   └── test_cleaning.py
├── data/                     # ⚠️ NÃO versionado (dados públicos, baixe manualmente)
├── main.py                   # Pipeline principal
├── config.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## 🚀 Como Executar

### Pré-requisitos

- Python 3.10+
- PostgreSQL instalado e rodando
- Power BI Desktop ([download](https://www.microsoft.com/pt-br/download/details.aspx?id=58494))

### 1. Clone o repositório

```bash
git clone https://github.com/SEU_USUARIO/imoveis-sp-intelligence.git
cd imoveis-sp-intelligence
```

### 2. Instale as dependências

```bash
pip install -r requirements.txt
```

### 3. Configure o ambiente

```bash
cp .env.example .env
# Edite .env com suas credenciais do PostgreSQL
```

### 4. Baixe os dados

Os dados são públicos e gratuitos:

- **ITBI**: [Prefeitura de SP — Transações Imobiliárias](https://prefeitura.sp.gov.br/web/fazenda/w/acesso_a_informacao/31501) → arquivos Excel 2022, 2023, 2024
- **IPTU**: [Prefeitura de SP — Cadastro IPTU](https://prefeitura.sp.gov.br) → arquivo CSV do ano vigente

Coloque os arquivos em `data/raw/itbi/` e `data/raw/iptu/`.

### 5. Execute o pipeline

```bash
python main.py
```

### 6. Crie as views

```bash
psql -U postgres -d imobiliario -f sql/create_views.sql
```

### 7. Conecte o Power BI

Obter Dados → PostgreSQL → `localhost` / `imobiliario` → Importe tabelas e views

## 📊 Fontes de Dados

| Fonte | Registros | Período | Descrição |
|-------|-----------|---------|-----------|
| ITBI | ~448.000 | 2022-2024 | Transações reais com imposto pago |
| IPTU | ~3.000.000 | 2024 | Cadastro completo de imóveis |
| GeoSampa | Shapes | Atual | Limites geográficos |
| IBGE | Setores | 2022 | Dados demográficos |

## 🧠 Score de Oportunidade

Compara cada transação com a mediana de preço/m² do bairro:

- **Score ≥ 80**: Excelente oportunidade
- **Score 70-79**: Boa oportunidade
- **Score < 70**: Neutro

> ⚠️ Score alto ≠ bom negócio garantido. Pode indicar venda judicial ou problemas no imóvel.

## 🧹 Sobre a Limpeza de Dados

O campo `bairro` nos dados do ITBI contém muita sujeira — nomes de condomínio, complementos de endereço, códigos internos. O pipeline limpa automaticamente, mas em produção é necessário manter uma whitelist de bairros reais de SP.

A parte mais difícil deste projeto não foi a visualização. Foi convencer os dados a ficarem limpos.

## 📄 Licença

Projeto educacional e analítico. Dados públicos disponibilizados pela Prefeitura de São Paulo.

## 🤝 Contribuições

Issues e PRs são bem-vindos. Ideias para evolução:

- [ ] Dados de outras cidades (via Lei de Acesso à Informação)
- [ ] Modelo preditivo de valorização
- [ ] API REST para consulta
- [ ] Integração com mapas GeoSampa
- [ ] Automação da coleta
