import sys
import pandas as pd
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import PROCESSED_DIR

def add_bairro_stats(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if "preco_m2" not in df.columns or "bairro" not in df.columns:
        print("  ⚠ Colunas preco_m2 ou bairro não encontradas. Pulando stats de bairro.")
        return df

    stats = (
        df.groupby("bairro")["preco_m2"]
        .agg(
            preco_m2_mediana_bairro="median",
            preco_m2_media_bairro="mean",
            preco_m2_std_bairro="std",
            preco_m2_p25_bairro=lambda x: x.quantile(0.25),
            preco_m2_p75_bairro=lambda x: x.quantile(0.75),
        )
        .reset_index()
    )

    volume = df.groupby("bairro").size().reset_index(name="volume_bairro")
    stats = stats.merge(volume, on="bairro")

    df = df.merge(stats, on="bairro", how="left")

    mask = df["preco_m2_std_bairro"] > 0
    df.loc[mask, "zscore_preco_bairro"] = (
        (df.loc[mask, "preco_m2"] - df.loc[mask, "preco_m2_media_bairro"])
        / df.loc[mask, "preco_m2_std_bairro"]
    )

    mask_med = df["preco_m2_mediana_bairro"] > 0
    df.loc[mask_med, "pct_abaixo_mediana"] = (
        (df.loc[mask_med, "preco_m2_mediana_bairro"] - df.loc[mask_med, "preco_m2"])
        / df.loc[mask_med, "preco_m2_mediana_bairro"]
        * 100
    ).round(2)

    print(f"  ✓ Estatísticas de bairro adicionadas ({stats['bairro'].nunique()} bairros)")
    return df

def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if "data_transacao" in df.columns:
        df["data_transacao"] = pd.to_datetime(df["data_transacao"], errors="coerce")
        df["ano_mes"] = df["data_transacao"].dt.to_period("M").astype(str)
        df["semestre"] = np.where(df["data_transacao"].dt.month <= 6, 1, 2)

    return df

def enrich_all(df: pd.DataFrame) -> pd.DataFrame:
    print("✨ Enriquecendo dados...")
    df = add_bairro_stats(df)
    df = add_time_features(df)
    print(f"  ✅ {len(df):,} registros enriquecidos\n")
    return df
