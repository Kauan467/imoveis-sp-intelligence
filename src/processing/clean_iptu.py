import sys
import pandas as pd
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import PROCESSED_DIR

IPTU_COLUMN_MAP = {
    "numero do contribuinte": "sq_sql",
    "numero_do_contribuinte": "sq_sql",
    "nome de logradouro do imovel": "nm_logrado",
    "nome_de_logradouro_do_imovel": "nm_logrado",
    "numero do imovel": "nr_imovel",
    "numero_do_imovel": "nr_imovel",
    "bairro do imovel": "nm_bairro",
    "bairro_do_imovel": "nm_bairro",
    "cep do imovel": "cep",
    "cep_do_imovel": "cep",
    "tipo de uso do imovel": "ds_uso_imovel",
    "tipo_de_uso_do_imovel": "ds_uso_imovel",
    "tipo de padrao da construcao": "cd_padrao_constr",
    "tipo_de_padrao_da_construcao": "cd_padrao_constr",
    "area do terreno": "ar_terreno",
    "area_do_terreno": "ar_terreno",
    "area construida": "ar_construida",
    "area_construida": "ar_construida",
    "area ocupada": "ar_ocupada",
    "area_ocupada": "ar_ocupada",
    "valor do m2 do terreno": "vl_venal_terr",
    "valor_do_m2_do_terreno": "vl_venal_terr",
    "valor do m2 de construcao": "vl_venal_constr",
    "valor_do_m2_de_construcao": "vl_venal_constr",
    "ano da construcao corrigido": "ano_construcao",
    "ano_da_construcao_corrigido": "ano_construcao",
    "quantidade de pavimentos": "qt_pavimentos",
    "quantidade_de_pavimentos": "qt_pavimentos",
    "fracao ideal": "fr_ideal",
    "fracao_ideal": "fr_ideal",
    "testada para calculo": "ts_testada",
    "testada_para_calculo": "ts_testada",
    "fator de obsolescencia": "fator_obsolescencia",
    "fator_de_obsolescencia": "fator_obsolescencia",
    "tipo de terreno": "tipo_terreno",
    "tipo_de_terreno": "tipo_terreno",
    "ano do exercicio": "ano_exercicio",
    "ano_do_exercicio": "ano_exercicio",
    "numero do condominio": "nr_condominio",
    "numero_do_condominio": "nr_condominio",
}

def clean_iptu(df: pd.DataFrame) -> pd.DataFrame:
    print("🧹 Limpando dados do IPTU...")
    original_count = len(df)

    df.columns = df.columns.str.strip().str.lower()

    new_names = {}
    for col in df.columns:
        col_clean = col.strip().lower()
        if col_clean in IPTU_COLUMN_MAP:
            new_names[col] = IPTU_COLUMN_MAP[col_clean]

    if new_names:
        df = df.rename(columns=new_names)
        print(f"  Colunas mapeadas: {len(new_names)} de {len(df.columns)}")
    else:
        print(f"  ⚠ Nenhuma coluna mapeada! Colunas disponíveis: {list(df.columns)}")

    print(f"  Colunas após mapeamento: {list(df.columns)}")

    numeric_cols = ["ar_terreno", "ar_construida", "ar_ocupada",
                    "vl_venal_terr", "vl_venal_constr",
                    "fr_ideal", "ts_testada", "fator_obsolescencia"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(",", ".").str.strip(),
                errors="coerce"
            )

    if "ano_construcao" in df.columns:
        df["ano_construcao"] = pd.to_numeric(df["ano_construcao"], errors="coerce")
        df.loc[
            (df["ano_construcao"] < 1800) | (df["ano_construcao"] > 2025),
            "ano_construcao"
        ] = np.nan

    if "qt_pavimentos" in df.columns:
        df["qt_pavimentos"] = pd.to_numeric(df["qt_pavimentos"], errors="coerce")

    for col in ["nm_bairro", "nm_logrado", "ds_uso_imovel"]:
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str).str.strip().str.upper()

    if "cd_padrao_constr" in df.columns:
        df["cd_padrao_constr"] = df["cd_padrao_constr"].fillna("").astype(str).str.strip().str.upper()

    if "sq_sql" in df.columns:
        df["sq_sql"] = df["sq_sql"].astype(str).str.strip()
        df = df[df["sq_sql"].notna() & (df["sq_sql"] != "") & (df["sq_sql"] != "nan")].copy()

    print(f"  ✅ {original_count:,} → {len(df):,} imóveis após limpeza")
    return df

def save_clean_iptu(df: pd.DataFrame) -> Path:
    output_path = PROCESSED_DIR / "imoveis_cadastro.parquet"
    df.to_parquet(output_path, index=False)
    print(f"  💾 Salvo em: {output_path}")
    return output_path

if __name__ == "__main__":
    from src.ingestion.download_iptu import load_iptu

    iptu = load_iptu()
    iptu_clean = clean_iptu(iptu)
    save_clean_iptu(iptu_clean)
