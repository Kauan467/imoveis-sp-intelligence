# Arquitetura do Sistema

## Pipeline de Dados

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  FONTES DADOS   │     │    PYTHON       │     │    SAÍDAS       │
│                 │     │  (processamento) │     │                 │
│  ITBI (.xlsx)  ─┼────▶│  1. Ingestão    │     │  .parquet       │
│  IPTU (.csv)   ─┼────▶│  2. Limpeza     │────▶│  (intermediário)│
│  GeoSampa (.shp)┼────▶│  3. Merge       │     │                 │
│  IBGE (.csv)    │     │  4. Enrich      │     │  .csv           │
│                 │     │  5. Score       │────▶│  (Power BI)     │
└─────────────────┘     │  6. Sazonalidade│     │                 │
                        │  7. ROI         │     │  PostgreSQL     │
                        └────────┬────────┘     │  (opcional)     │
                                 │              └────────┬────────┘
                                 │                       │
                                 ▼                       ▼
                        ┌─────────────────┐     ┌─────────────────┐
                        │    ANÁLISES     │     │   POWER BI      │
                        │                 │     │                 │
                        │  Score 0-100    │     │  Dashboard      │
                        │  Sazonalidade   │     │  Mapa interativo│
                        │  ROI Simulador  │     │  Simulador ROI  │
                        └─────────────────┘     └─────────────────┘
```

## Decisões Técnicas

| Decisão | Justificativa |
|---------|---------------|
| Parquet para intermediários | Compressão eficiente, tipagem nativa, leitura rápida |
| CSV para Power BI | Compatibilidade universal, fácil importação |
| PostgreSQL opcional | Nem todo usuário tem banco instalado, CSVs funcionam |
| Score baseado em regras (não ML) | Interpretável, não precisa de dados de treino, fácil de ajustar |
| Python puro (sem Spark) | Volume de dados (~200K transações) cabe em memória |

## Chave de Integração

O **código SQL (Setor-Quadra-Lote)** é a chave universal que conecta:
- ITBI (transações) ↔ IPTU (cadastro) ↔ GeoSampa (mapas)

Formato: `XXX.XXX.XXXX-X` (setor.quadra.lote-dígito)
