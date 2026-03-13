import sys
import pandas as pd
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import (
    PROCESSED_DIR,
    MIN_VALOR_TRANSACAO, MAX_VALOR_TRANSACAO,
    MIN_AREA_M2, MIN_PRECO_M2, MAX_PRECO_M2,
)

try:
    from unidecode import unidecode
except ImportError:
    def unidecode(s):
        return s

COLUMN_RENAME_MAP = {
    "n° do cadastro (sql)": "sql_code",
    "n°_do_cadastro_(sql)": "sql_code",
    "numero do contribuinte": "sql_code",
    "sql": "sql_code",

    "nome do logradouro": "endereco",
    "nome_do_logradouro": "endereco",
    "número": "numero_imovel",
    "numero": "numero_imovel",
    "complemento": "complemento",
    "bairro": "bairro",
    "referência": "referencia",
    "referencia": "referencia",
    "cep": "cep",

    "natureza de transação": "natureza_transacao",
    "natureza_de_transação": "natureza_transacao",
    "natureza de transacao": "natureza_transacao",
    "natureza_de_transacao": "natureza_transacao",

    "valor de transação (declarado pelo contribuinte)": "valor_transacao",
    "valor_de_transação_(declarado_pelo_contribuinte)": "valor_transacao",
    "valor de transacao (declarado pelo contribuinte)": "valor_transacao",
    "valor_de_transacao_(declarado_pelo_contribuinte)": "valor_transacao",
    "valor da transação": "valor_transacao",
    "valor da transacao": "valor_transacao",

    "data de transação": "data_transacao",
    "data_de_transação": "data_transacao",
    "data de transacao": "data_transacao",
    "data_de_transacao": "data_transacao",

    "valor venal de referência": "valor_venal_ref",
    "valor_venal_de_referência": "valor_venal_ref",
    "valor venal de referencia": "valor_venal_ref",
    "valor_venal_de_referencia": "valor_venal_ref",
    "valor venal de referência (proporcional)": "valor_venal_proporcional",
    "valor_venal_de_referência_(proporcional)": "valor_venal_proporcional",
    "base de cálculo adotada": "base_calculo",
    "base_de_cálculo_adotada": "base_calculo",
    "base de calculo adotada": "base_calculo",
    "base_de_calculo_adotada": "base_calculo",
    "proporção transmitida (%)": "proporcao_transmitida",
    "proporção_transmitida_(%)": "proporcao_transmitida",
    "proporcao transmitida (%)": "proporcao_transmitida",
    "proporcao_transmitida_(%)": "proporcao_transmitida",

    "tipo de financiamento": "tipo_financiamento",
    "tipo_de_financiamento": "tipo_financiamento",
    "valor financiado": "valor_financiado",
    "valor_financiado": "valor_financiado",

    "cartório de registro": "cartorio",
    "cartório_de_registro": "cartorio",
    "cartorio de registro": "cartorio",
    "cartorio_de_registro": "cartorio",
    "matrícula do imóvel": "matricula",
    "matrícula_do_imóvel": "matricula",
    "matricula do imovel": "matricula",
    "matricula_do_imovel": "matricula",
    "situação do sql": "situacao_sql",
    "situação_do_sql": "situacao_sql",
    "situacao do sql": "situacao_sql",
    "situacao_do_sql": "situacao_sql",

    "área do terreno (m2)": "area_terreno_m2",
    "área_do_terreno_(m2)": "area_terreno_m2",
    "area do terreno (m2)": "area_terreno_m2",
    "area_do_terreno_(m2)": "area_terreno_m2",
    "área do terreno": "area_terreno_m2",
    "area do terreno": "area_terreno_m2",
    "testada (m)": "testada",
    "testada_(m)": "testada",
    "fração ideal": "fracao_ideal",
    "fração_ideal": "fracao_ideal",
    "fracao ideal": "fracao_ideal",
    "fracao_ideal": "fracao_ideal",
    "área construída (m2)": "area_construida_m2",
    "área_construída_(m2)": "area_construida_m2",
    "area construida (m2)": "area_construida_m2",
    "area_construida_(m2)": "area_construida_m2",
    "área construída": "area_construida_m2",
    "area construida": "area_construida_m2",

    "uso (iptu)": "uso_iptu_cod",
    "uso_(iptu)": "uso_iptu_cod",
    "descrição do uso (iptu)": "uso_iptu_desc",
    "descrição_do_uso_(iptu)": "uso_iptu_desc",
    "descricao do uso (iptu)": "uso_iptu_desc",
    "descricao_do_uso_(iptu)": "uso_iptu_desc",
    "padrão (iptu)": "padrao_iptu",
    "padrão_(iptu)": "padrao_iptu",
    "padrao (iptu)": "padrao_iptu",
    "padrao_(iptu)": "padrao_iptu",
    "descrição do padrão (iptu)": "padrao_iptu_desc",
    "descrição_do_padrão_(iptu)": "padrao_iptu_desc",
    "descricao do padrao (iptu)": "padrao_iptu_desc",
    "descricao_do_padrao_(iptu)": "padrao_iptu_desc",
    "acc (iptu)": "acc_iptu",
    "acc_(iptu)": "acc_iptu",
}

DICTIONARY_COLUMNS = {
    "campo", "preenchimento na dti (delcaração de transações imobiliárias)",
    "preenchimento_na_dti_(delcaração_de_transações_imobiliárias)",
    "conceito", "tipo", "tamanho", "domínio (valores válidos)",
    "domínio_(valores_válidos)", "condições", "observações",
    "uso", "descrição", "padrão",
}

ESSENTIAL_COLUMNS = ["sql_code", "valor_transacao"]

def _normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df = df.loc[:, df.columns.notna()].copy()
    df.columns = [str(c).strip() for c in df.columns]

    unnamed = [c for c in df.columns if c.lower().startswith("unnamed")]
    if unnamed:
        df = df.drop(columns=unnamed)

    df.columns = df.columns.str.strip().str.lower()

    dict_cols = [c for c in df.columns if c in DICTIONARY_COLUMNS]
    if dict_cols:
        df = df.drop(columns=dict_cols)
        print(f"  Removidas {len(dict_cols)} colunas do dicionário de dados")

    suspect_cols = []
    for col in df.columns:
        col_clean = col.replace(".", "").replace(",", "").replace("-", "").replace("_", "").replace(" ", "")
        if col_clean.isdigit() and len(col_clean) > 3:
            suspect_cols.append(col)
        elif col.startswith("r_") and len(col) > 5:
            suspect_cols.append(col)
        elif "cartório" in col and "registro" not in col:
            suspect_cols.append(col)
    if suspect_cols:
        df = df.drop(columns=suspect_cols, errors="ignore")
        print(f"  Removidas {len(suspect_cols)} colunas suspeitas (dados como headers)")

    new_names = {}
    for col in df.columns:
        col_clean = col.strip().lower()
        if col_clean in COLUMN_RENAME_MAP:
            new_names[col] = COLUMN_RENAME_MAP[col_clean]
        else:
            try:
                col_ascii = unidecode(col_clean)
                if col_ascii in COLUMN_RENAME_MAP:
                    new_names[col] = COLUMN_RENAME_MAP[col_ascii]
            except Exception:
                pass

    if new_names:
        df = df.rename(columns=new_names)
        print(f"  Colunas mapeadas: {list(new_names.values())}")

    df.columns = (
        df.columns.str.strip().str.lower()
        .str.replace(" ", "_")
        .str.replace("/", "_")
    )

    df = df.loc[:, ~df.columns.duplicated()]

    return df

def _convert_monetary(series: pd.Series) -> pd.Series:
    return (
        series
        .astype(str)
        .str.replace("R$", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip()
        .pipe(pd.to_numeric, errors="coerce")
    )

def clean_itbi(df: pd.DataFrame) -> pd.DataFrame:
    print("🧹 Limpando dados do ITBI...")
    original_count = len(df)

    df = _normalize_column_names(df)
    print(f"  Colunas finais: {list(df.columns)}")

    df = df.dropna(how="all")

    missing = [c for c in ESSENTIAL_COLUMNS if c not in df.columns]
    if missing:
        print(f"\n  ❌ ERRO: Colunas essenciais não encontradas: {missing}")
        print(f"  Colunas disponíveis: {list(df.columns)}")
        print(f"\n  Verifique se o mapeamento está correto para o seu arquivo.")
        return df

    if "natureza_transacao" in df.columns:
        before = len(df)
        mask_cv = df["natureza_transacao"].astype(str).str.contains(
            "compra|venda", case=False, na=False
        )
        df = df[mask_cv].copy()
        print(f"  Filtro compra/venda: {before:,} → {len(df):,}")

    monetary_cols = ["valor_transacao", "valor_venal_ref", "valor_venal_proporcional",
                     "base_calculo", "valor_financiado"]
    area_cols = ["area_terreno_m2", "area_construida_m2", "testada", "fracao_ideal",
                 "proporcao_transmitida"]

    for col in monetary_cols + area_cols:
        if col in df.columns:
            df[col] = _convert_monetary(df[col])

    if "data_transacao" in df.columns:
        df["data_transacao"] = (
            df["data_transacao"]
            .astype(str)
            .str.replace("_", " ")
        )
        df["data_transacao"] = pd.to_datetime(df["data_transacao"], errors="coerce", dayfirst=False)
        df["ano_transacao"] = df["data_transacao"].dt.year
        df["mes_transacao"] = df["data_transacao"].dt.month
        df["trimestre"] = df["data_transacao"].dt.quarter
        df["dia_semana"] = df["data_transacao"].dt.dayofweek
        print(f"  Datas convertidas: {df['data_transacao'].notna().sum():,} registros")
    elif "ano_referencia_pagto" in df.columns:
        df["ano_transacao"] = pd.to_numeric(df["ano_referencia_pagto"], errors="coerce")
        print(f"  → Usando 'ano_referencia_pagto' como ano_transacao")

    before = len(df)
    df = df[df["valor_transacao"].notna() & (df["valor_transacao"] > 0)].copy()
    print(f"  Remoção valor inválido: {before:,} → {len(df):,}")

    before = len(df)
    df = df[
        (df["valor_transacao"] >= MIN_VALOR_TRANSACAO) &
        (df["valor_transacao"] <= MAX_VALOR_TRANSACAO)
    ].copy()
    print(f"  Filtro outliers valor: {before:,} → {len(df):,}")

    if "area_construida_m2" in df.columns:
        mask_area = df["area_construida_m2"] >= MIN_AREA_M2
        df.loc[mask_area, "preco_m2"] = (
            df.loc[mask_area, "valor_transacao"] /
            df.loc[mask_area, "area_construida_m2"]
        )
        df.loc[
            (df["preco_m2"] < MIN_PRECO_M2) | (df["preco_m2"] > MAX_PRECO_M2),
            "preco_m2"
        ] = np.nan
        valid = df["preco_m2"].notna().sum()
        print(f"  Preço/m² calculado para {valid:,} registros")

    text_cols = ["bairro", "endereco", "uso_iptu_desc", "padrao_iptu_desc", "situacao_sql"]
    for col in text_cols:
        if col in df.columns:
            df[col] = (
                df[col].fillna("").astype(str).str.strip().str.upper()
                .apply(lambda x: unidecode(x) if isinstance(x, str) else x)
            )

    if "padrao_iptu" in df.columns and "cd_padrao_constr" not in df.columns:
        df["cd_padrao_constr"] = df["padrao_iptu"].astype(str).str.strip().str.upper()

    if "uso_iptu_desc" in df.columns and "ds_uso_imovel" not in df.columns:
        df["ds_uso_imovel"] = df["uso_iptu_desc"]

    if "valor_venal_ref" in df.columns:
        mask_venal = df["valor_venal_ref"] > 0
        df.loc[mask_venal, "pct_desconto_venal"] = (
            (df.loc[mask_venal, "valor_venal_ref"] - df.loc[mask_venal, "valor_transacao"])
            / df.loc[mask_venal, "valor_venal_ref"]
            * 100
        ).round(2)

    if "sql_code" in df.columns:
        df["sql_code"] = df["sql_code"].astype(str).str.strip()

    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].astype(str)

    print(f"\n  ✅ Resultado final: {len(df):,} transações limpas")
    print(f"  Redução: {(1 - len(df)/max(original_count, 1))*100:.1f}%\n")

    return df

def save_clean_itbi(df: pd.DataFrame) -> Path:
    output_path = PROCESSED_DIR / "transacoes_limpa.parquet"
    df.to_parquet(output_path, index=False)
    print(f"  💾 Salvo em: {output_path}")
    return output_path

if __name__ == "__main__":
    from src.ingestion.download_itbi import load_all_itbi

    itbi = load_all_itbi()
    itbi_clean = clean_itbi(itbi)
    save_clean_itbi(itbi_clean)

    print("\nEstatísticas:")
    if "preco_m2" in itbi_clean.columns:
        print(itbi_clean["preco_m2"].describe())
    if "bairro" in itbi_clean.columns:
        print(f"\nTop 10 bairros por volume:")
        print(itbi_clean["bairro"].value_counts().head(10))
