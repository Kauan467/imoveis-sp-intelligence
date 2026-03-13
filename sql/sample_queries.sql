
SELECT
    bairro,
    endereco,
    tipo_imovel,
    valor_transacao,
    preco_m2,
    pct_abaixo_mediana,
    score_oportunidade,
    classificacao
FROM transacoes
WHERE
    classificacao IN ('Boa Oportunidade', 'Excelente')
    AND data_transacao >= CURRENT_DATE - INTERVAL '6 months'
ORDER BY score_oportunidade DESC
LIMIT 20;

SELECT
    bairro,
    COUNT(*) AS total,
    COUNT(*) FILTER (WHERE score_oportunidade >= 70) AS oportunidades,
    ROUND(AVG(preco_m2)::NUMERIC, 2) AS preco_m2_medio,
    ROUND(AVG(score_oportunidade)::NUMERIC, 1) AS score_medio
FROM transacoes
WHERE data_transacao >= CURRENT_DATE - INTERVAL '12 months'
GROUP BY bairro
HAVING COUNT(*) >= 20
ORDER BY oportunidades DESC
LIMIT 15;

SELECT
    ano_transacao,
    trimestre,
    ROUND(AVG(preco_m2)::NUMERIC, 2) AS preco_m2_medio,
    COUNT(*) AS volume
FROM transacoes
WHERE preco_m2 IS NOT NULL
GROUP BY ano_transacao, trimestre
ORDER BY ano_transacao, trimestre;

SELECT
    bairro,
    tipo_imovel,
    COUNT(*) AS n,
    ROUND(AVG(preco_m2)::NUMERIC, 2) AS preco_m2_medio,
    ROUND(AVG(valor_transacao)::NUMERIC, 2) AS ticket_medio
FROM transacoes
WHERE
    tipo_imovel IN ('RESIDENCIAL VERTICAL', 'RESIDENCIAL HORIZONTAL')
    AND preco_m2 IS NOT NULL
GROUP BY bairro, tipo_imovel
HAVING COUNT(*) >= 10
ORDER BY bairro, tipo_imovel;

SELECT
    bairro,
    endereco,
    valor_transacao,
    preco_m2,
    idade_imovel,
    padrao_construtivo,
    pct_abaixo_mediana,
    score_oportunidade
FROM transacoes
WHERE
    idade_imovel > 30
    AND pct_abaixo_mediana > 20
    AND padrao_construtivo IN ('P', 'MI')
    AND data_transacao >= CURRENT_DATE - INTERVAL '12 months'
ORDER BY pct_abaixo_mediana DESC
LIMIT 20;

SELECT
    nome_mes,
    indice_preco,
    indice_volume,
    recomendacao
FROM sazonalidade
ORDER BY mes;
