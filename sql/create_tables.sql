
CREATE TABLE IF NOT EXISTS transacoes (
    id                  SERIAL PRIMARY KEY,
    sql_code            VARCHAR(20) NOT NULL,
    endereco            TEXT,
    bairro              VARCHAR(100),
    distrito            VARCHAR(100),
    tipo_imovel         VARCHAR(50),
    natureza_transacao  VARCHAR(100),

    valor_transacao     NUMERIC(15,2) NOT NULL,
    valor_venal_ref     NUMERIC(15,2),
    area_terreno_m2     NUMERIC(10,2),
    area_construida_m2  NUMERIC(10,2),
    preco_m2            NUMERIC(10,2),

    data_transacao      DATE,
    ano_transacao       INTEGER,
    mes_transacao       INTEGER,
    trimestre           INTEGER,

    uso_imovel          VARCHAR(100),
    padrao_construtivo  VARCHAR(10),
    ano_construcao      INTEGER,
    idade_imovel        INTEGER,
    pavimentos          INTEGER,
    fracao_ideal        NUMERIC(10,6),

    preco_m2_mediana_bairro NUMERIC(10,2),
    volume_bairro           INTEGER,
    pct_abaixo_mediana      NUMERIC(6,2),

    score_desconto      NUMERIC(5,1),
    score_liquidez      NUMERIC(5,1),
    score_valorizacao   NUMERIC(5,1),
    score_qualidade     NUMERIC(5,1),
    score_oportunidade  NUMERIC(5,1),
    classificacao       VARCHAR(30),

    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_transacoes_bairro     ON transacoes(bairro);
CREATE INDEX IF NOT EXISTS idx_transacoes_data       ON transacoes(data_transacao);
CREATE INDEX IF NOT EXISTS idx_transacoes_score      ON transacoes(score_oportunidade DESC);
CREATE INDEX IF NOT EXISTS idx_transacoes_sql        ON transacoes(sql_code);
CREATE INDEX IF NOT EXISTS idx_transacoes_tipo       ON transacoes(tipo_imovel);
CREATE INDEX IF NOT EXISTS idx_transacoes_preco      ON transacoes(preco_m2);
CREATE INDEX IF NOT EXISTS idx_transacoes_ano_mes    ON transacoes(ano_transacao, mes_transacao);
CREATE INDEX IF NOT EXISTS idx_transacoes_classif    ON transacoes(classificacao);

CREATE TABLE IF NOT EXISTS sazonalidade (
    id                  SERIAL PRIMARY KEY,
    mes                 INTEGER NOT NULL UNIQUE,
    nome_mes            VARCHAR(20),
    indice_preco        NUMERIC(5,3),
    indice_volume       NUMERIC(5,3),
    volume_transacoes   INTEGER,
    preco_m2_mediano    NUMERIC(10,2),
    preco_m2_medio      NUMERIC(10,2),
    recomendacao        VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS reformas_referencia (
    id                      SERIAL PRIMARY KEY,
    reforma_key             VARCHAR(50) NOT NULL UNIQUE,
    reforma_descricao       VARCHAR(100),
    categoria               VARCHAR(50),
    custo_m2                NUMERIC(10,2),
    custo_fixo              NUMERIC(12,2),
    valorizacao_pct         NUMERIC(5,2),
    prazo_dias              INTEGER
);
