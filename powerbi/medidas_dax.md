# Medidas DAX para o Power BI

## Como conectar os dados

### Opção A: Importar CSVs (mais simples)
1. Abrir Power BI Desktop
2. "Obter Dados" → "Texto/CSV"
3. Importar os arquivos de `data/outputs/`:
   - `dashboard_oportunidades.csv`
   - `sazonalidade_mercado.csv`
   - `sazonalidade_por_bairro.csv`
   - `simulacao_roi_reforma.csv`

### Opção B: Conectar ao PostgreSQL (mais robusto)
1. "Obter Dados" → "Banco de Dados PostgreSQL"
2. Servidor: localhost, Banco: imobiliario
3. Selecionar as views: vw_top_oportunidades, vw_panorama_bairro, etc.

---

## Medidas DAX

```dax
// KPI: Preço/m² Mediano
Preco_m2_Mediano =
MEDIAN(transacoes[preco_m2])

// KPI: Score Médio de Oportunidade
Score_Medio =
AVERAGE(transacoes[score_oportunidade])

// KPI: Total de Boas Oportunidades
Total_Oportunidades =
CALCULATE(
    COUNTROWS(transacoes),
    transacoes[score_oportunidade] >= 70
)

// KPI: Volume de Transações
Volume_Transacoes =
COUNTROWS(transacoes)

// KPI: Ticket Médio
Ticket_Medio =
AVERAGE(transacoes[valor_transacao])

// Variação Year-over-Year do Preço/m²
Variacao_YoY =
VAR PrecoAtual = [Preco_m2_Mediano]
VAR PrecoAnterior =
    CALCULATE(
        [Preco_m2_Mediano],
        SAMEPERIODLASTYEAR(calendario[Data])
    )
RETURN
    DIVIDE(PrecoAtual - PrecoAnterior, PrecoAnterior, 0)

// Desconto Médio vs Mediana do Bairro
Desconto_Medio =
AVERAGE(transacoes[pct_abaixo_mediana])

// ROI Estimado (para simulador com slicers)
ROI_Reforma =
VAR ValorCompra = SELECTEDVALUE(simulador[valor_compra])
VAR CustoReforma = SELECTEDVALUE(simulador[custo_reforma])
VAR ValorizacaoPct = SELECTEDVALUE(simulador[valorizacao_pct]) / 100
VAR ValorVenda = ValorCompra * (1 + ValorizacaoPct)
VAR LucroBruto = ValorVenda - ValorCompra - CustoReforma
RETURN
    DIVIDE(LucroBruto, ValorCompra + CustoReforma, 0)

// Formatação condicional do Score
Cor_Score =
SWITCH(
    TRUE(),
    [Score_Medio] >= 85, "#27AE60",
    [Score_Medio] >= 70, "#2ECC71",
    [Score_Medio] >= 50, "#F39C12",
    [Score_Medio] >= 30, "#E67E22",
    "#E74C3C"
)
```

---

## Páginas Sugeridas

### Página 1: Visão Geral do Mercado
- Cards: Volume, Preço/m² mediano, Ticket médio, Variação YoY
- Gráfico de linhas: Evolução mensal do preço/m²
- Mapa: Distribuição geográfica das transações

### Página 2: Oportunidades de Compra
- Tabela ranqueada por Score (com barras condicionais)
- Filtros: Bairro, Tipo de imóvel, Faixa de preço, Score mínimo
- Cards: Total de oportunidades, Desconto médio

### Página 3: Sazonalidade
- Gráfico de barras: Índice de preço e volume por mês
- Cards: Melhor mês para comprar, Melhor mês para vender
- Tabela: Recomendações por mês

### Página 4: Análise por Bairro
- Slicer de bairro
- Cards: Preço/m², Volume, Score médio, % oportunidades
- Gráfico: Histórico de preço/m² do bairro selecionado

### Página 5: Simulador de Reforma
- Slicers: Tipo de reforma, Valor de compra, Área
- Cards: Custo da reforma, Valor estimado de venda, ROI, Comparativo CDI
- Tabela: Detalhamento por tipo de reforma
