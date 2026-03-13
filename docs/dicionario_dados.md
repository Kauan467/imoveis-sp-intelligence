# Dicionário de Dados

## Tabela: transacoes (principal)

| Campo | Tipo | Origem | Descrição |
|-------|------|--------|-----------|
| sql_code | VARCHAR(20) | ITBI/IPTU | Setor-Quadra-Lote — identificador único do imóvel em SP |
| endereco | TEXT | ITBI | Endereço completo do imóvel |
| bairro | VARCHAR(100) | ITBI/IPTU | Bairro ou distrito |
| tipo_imovel | VARCHAR(50) | ITBI | Residencial, Comercial, Terreno, etc. |
| valor_transacao | NUMERIC | ITBI | Preço declarado na escritura (R$) |
| valor_venal_ref | NUMERIC | ITBI | Valor venal de referência da prefeitura (R$) |
| area_terreno_m2 | NUMERIC | ITBI/IPTU | Metragem do terreno |
| area_construida_m2 | NUMERIC | ITBI/IPTU | Metragem construída |
| preco_m2 | NUMERIC | Calculado | valor_transacao / area_construida_m2 |
| data_transacao | DATE | ITBI | Data da escritura |
| ano_transacao | INTEGER | Calculado | Extraído da data |
| mes_transacao | INTEGER | Calculado | Extraído da data |
| uso_imovel | VARCHAR(100) | IPTU | Descrição do uso (Res. Horizontal, Vertical, etc.) |
| padrao_construtivo | VARCHAR(10) | IPTU | L=Luxo, S=Superior, M=Médio, P=Popular, MI=Mínimo |
| ano_construcao | INTEGER | IPTU | Ano em que o imóvel foi construído |
| idade_imovel | INTEGER | Calculado | ano_transacao - ano_construcao |
| pct_abaixo_mediana | NUMERIC | Calculado | % abaixo da mediana do bairro (positivo = mais barato) |
| score_desconto | NUMERIC(5,1) | Calculado | Componente: desconto vs bairro (0-100) |
| score_liquidez | NUMERIC(5,1) | Calculado | Componente: volume do bairro (0-100) |
| score_valorizacao | NUMERIC(5,1) | Calculado | Componente: variação YoY (0-100) |
| score_qualidade | NUMERIC(5,1) | Calculado | Componente: padrão + idade (0-100) |
| score_oportunidade | NUMERIC(5,1) | Calculado | Score final ponderado (0-100) |
| classificacao | VARCHAR(30) | Calculado | Evitar / Abaixo da Média / Neutro / Boa Oportunidade / Excelente |

## Tabela: sazonalidade

| Campo | Tipo | Descrição |
|-------|------|-----------|
| mes | INTEGER | Mês (1-12) |
| nome_mes | VARCHAR | Nome do mês em português |
| indice_preco | NUMERIC | Preço do mês / média anual (>1 = acima da média) |
| indice_volume | NUMERIC | Volume do mês / volume médio (>1 = acima da média) |
| recomendacao | VARCHAR | COMPRAR / VENDER / NEUTRO |

## Pesos do Score de Oportunidade

| Componente | Peso | O que mede |
|------------|------|------------|
| Desconto | 40% | Quão abaixo da mediana do bairro está o preço |
| Liquidez | 20% | Volume de transações no bairro (facilidade de revenda) |
| Valorização | 20% | Tendência de crescimento do preço/m² no bairro |
| Qualidade | 20% | Padrão construtivo e idade do imóvel |
