import sys
import pandas as pd
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import PROCESSED_DIR

def normalize_sql_code(s: pd.Series) -> pd.Series:
    return (
        s.astype(str)
        .str.strip()
        .str.replace(r"[.\-\s]", "", regex=True)
        .str.replace("nan", "", regex=False)
    )

def merge_itbi_iptu(
    itbi: pd.DataFrame,
    iptu: pd.DataFrame,
) -> pd.DataFrame:
    print("🔗 Cruzando ITBI × IPTU via código SQL...")

    itbi = itbi.copy()
    iptu = iptu.copy()

    if "sql_code" in itbi.columns:
        itbi["sql_key"] = normalize_sql_code(itbi["sql_code"])
    else:
        raise KeyError("Coluna 'sql_code' não encontrada no ITBI")

    if "sq_sql" in iptu.columns:
        iptu["sql_key"] = normalize_sql_code(iptu["sq_sql"])
    else:
        raise KeyError("Coluna 'sq_sql' não encontrada no IPTU")

    itbi = itbi[itbi["sql_key"] != ""].copy()
    iptu = iptu[iptu["sql_key"] != ""].copy()

    iptu_cols_wanted = [
        "sql_key",
        "ds_uso_imovel",
        "cd_padrao_constr",
        "ano_construcao",
        "qt_pavimentos",
        "vl_venal_terr",
        "vl_venal_constr",
        "fr_ideal",
        "nm_bairro",
    ]
    iptu_cols_available = [c for c in iptu_cols_wanted if c in iptu.columns]
    iptu_subset = iptu[iptu_cols_available].copy()

    iptu_subset = iptu_subset.drop_duplicates(subset="sql_key", keep="last")
    print(f"  ITBI: {len(itbi):,} transações")
    print(f"  IPTU: {len(iptu_subset):,} imóveis únicos")

    merged = itbi.merge(iptu_subset, on="sql_key", how="left", suffixes=("", "_iptu"))

    if "nm_bairro" in merged.columns and "bairro" in merged.columns:
        mask_no_bairro = merged["bairro"].fillna("") == ""
        merged.loc[mask_no_bairro, "bairro"] = merged.loc[mask_no_bairro, "nm_bairro"]
        merged = merged.drop(columns=["nm_bairro"], errors="ignore")

    if "ano_construcao" in merged.columns and "ano_transacao" in merged.columns:
        merged["idade_imovel"] = merged["ano_transacao"] - merged["ano_construcao"]
        merged.loc[merged["idade_imovel"] < 0, "idade_imovel"] = np.nan

    total = len(merged)
    matched = merged["ds_uso_imovel"].notna().sum() if "ds_uso_imovel" in merged.columns else 0
    match_rate = (matched / total * 100) if total > 0 else 0

    print(f"\n  📊 Taxa de match ITBI→IPTU: {match_rate:.1f}%")
    print(f"  Resultado: {len(merged):,} registros enriquecidos\n")

    return merged

def save_enriched(df: pd.DataFrame) -> Path:
    output_path = PROCESSED_DIR / "transacoes_enriquecidas.parquet"
    df.to_parquet(output_path, index=False)
    print(f"  💾 Salvo em: {output_path}")
    return output_path

if __name__ == "__main__":
    itbi_path = PROCESSED_DIR / "transacoes_limpa.parquet"
    iptu_path = PROCESSED_DIR / "imoveis_cadastro.parquet"

    if itbi_path.exists() and iptu_path.exists():
        itbi = pd.read_parquet(itbi_path)
        iptu = pd.read_parquet(iptu_path)
        merged = merge_itbi_iptu(itbi, iptu)
        save_enriched(merged)
    else:
        print(
            "❌ Arquivos processados não encontrados.\n"
            "   Execute primeiro:\n"
            "   python -m src.processing.clean_itbi\n"
            "   python -m src.processing.clean_iptu"
        )
