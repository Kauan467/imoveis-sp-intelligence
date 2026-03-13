
CREATE OR REPLACE VIEW vw_top_oportunidades AS
SELECT
    sql_code,
    endereco,
    bairro,
    uso_imovel,
    valor_transacao,
    preco_m2,
    area_construida_m2,
    pct_abaixo_mediana,
    score_oportunidade,
    classificacao,
    data_transacao,
    idade_imovel,
    padrao_construtivo
FROM transacoes
WHERE
    score_oportunidade >= 70
    AND data_transacao >= CURRENT_DATE - INTERVAL '6 months'
ORDER BY score_oportunidade DESC;

CREATE OR REPLACE VIEW vw_panorama_bairro AS
SELECT
    bairro,
    COUNT(*) AS total_transacoes,
    ROUND(AVG(preco_m2)::NUMERIC, 2) AS preco_m2_medio,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY preco_m2) AS preco_m2_mediano,
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY preco_m2) AS preco_m2_p25,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY preco_m2) AS preco_m2_p75,
    ROUND(AVG(valor_transacao)::NUMERIC, 2) AS ticket_medio,
    ROUND(MIN(valor_transacao)::NUMERIC, 2) AS ticket_minimo,
    ROUND(MAX(valor_transacao)::NUMERIC, 2) AS ticket_maximo,
    ROUND(AVG(score_oportunidade)::NUMERIC, 1) AS score_medio,
    COUNT(*) FILTER (WHERE classificacao IN ('Boa Oportunidade', 'Excelente'))
        AS qtd_boas_oportunidades,
    ROUND(
        COUNT(*) FILTER (WHERE classificacao IN ('Boa Oportunidade', 'Excelente'))::NUMERIC
        / NULLIF(COUNT(*), 0) * 100, 1
    ) AS pct_boas_oportunidades
FROM transacoes
WHERE
    data_transacao >= CURRENT_DATE - INTERVAL '12 months'
    AND preco_m2 IS NOT NULL
GROUP BY bairro
HAVING COUNT(*) >= 10
ORDER BY pct_boas_oportunidades DESC;

CREATE OR REPLACE VIEW vw_evolucao_mensal AS
SELECT
    ano_transacao,
    mes_transacao,
    TO_CHAR(data_transacao, 'YYYY-MM') AS periodo,
    COUNT(*) AS volume,
    ROUND(AVG(preco_m2)::NUMERIC, 2) AS preco_m2_medio,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY preco_m2) AS preco_m2_mediano,
    ROUND(AVG(valor_transacao)::NUMERIC, 2) AS ticket_medio,
    ROUND(SUM(valor_transacao)::NUMERIC, 2) AS vgv_total
FROM transacoes
WHERE preco_m2 IS NOT NULL
GROUP BY ano_transacao, mes_transacao, TO_CHAR(data_transacao, 'YYYY-MM')
ORDER BY periodo;

CREATE OR REPLACE VIEW vw_preco_tipo_padrao AS
SELECT
    uso_imovel,
    padrao_construtivo,
    bairro,
    COUNT(*) AS n,
    ROUND(AVG(preco_m2)::NUMERIC, 2) AS preco_m2_medio,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY preco_m2) AS preco_m2_mediano,
    ROUND(MIN(preco_m2)::NUMERIC, 2) AS preco_m2_min,
    ROUND(MAX(preco_m2)::NUMERIC, 2) AS preco_m2_max
FROM transacoes
WHERE preco_m2 IS NOT NULL
GROUP BY uso_imovel, padrao_construtivo, bairro
HAVING COUNT(*) >= 5;

CREATE OR REPLACE VIEW vw_maiores_descontos AS
SELECT
    sql_code,
    endereco,
    bairro,
    uso_imovel,
    valor_transacao,
    preco_m2,
    preco_m2_mediana_bairro,
    pct_abaixo_mediana,
    score_oportunidade,
    classificacao,
    data_transacao,
    area_construida_m2
FROM transacoes
WHERE
    pct_abaixo_mediana > 15
    AND data_transacao >= CURRENT_DATE - INTERVAL '12 months'
ORDER BY pct_abaixo_mediana DESC
LIMIT 100;
