import sys
import pandas as pd
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import PROCESSED_DIR, OUTPUT_DIR

MESES_NOME = {
    1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
    5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
    9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro",
}

def analyze_seasonality(df: pd.DataFrame) -> pd.DataFrame:
    print("📅 Analisando sazonalidade do mercado...")

    required = ["mes_transacao", "preco_m2"]
    for col in required:
        if col not in df.columns:
            raise KeyError(f"Coluna '{col}' não encontrada")

    df = df.dropna(subset=required).copy()

    if "ano_transacao" in df.columns:
        media_anual = df.groupby("ano_transacao")["preco_m2"].transform("mean")
        df["indice_preco_individual"] = df["preco_m2"] / media_anual
    else:
        media_global = df["preco_m2"].mean()
        df["indice_preco_individual"] = df["preco_m2"] / media_global

    sazonal = (
        df.groupby("mes_transacao")
        .agg(
            preco_m2_mediano=("preco_m2", "median"),
            preco_m2_medio=("preco_m2", "mean"),
            indice_preco=("indice_preco_individual", "mean"),
            volume_transacoes=("preco_m2", "count"),
            valor_medio_transacao=("valor_transacao", "mean")
            if "valor_transacao" in df.columns else ("preco_m2", "mean"),
        )
        .reset_index()
    )

    vol_medio = sazonal["volume_transacoes"].mean()
    sazonal["indice_volume"] = (sazonal["volume_transacoes"] / vol_medio).round(3)
    sazonal["indice_preco"] = sazonal["indice_preco"].round(3)

    sazonal["recomendacao"] = np.where(
        (sazonal["indice_preco"] > 1.02) & (sazonal["indice_volume"] > 1.0),
        "VENDER (preço e demanda altos)",
        np.where(
            sazonal["indice_preco"] < 0.98,
            "COMPRAR (preços mais baixos)",
            "NEUTRO"
        )
    )

    sazonal["nome_mes"] = sazonal["mes_transacao"].map(MESES_NOME)

    for col in ["preco_m2_mediano", "preco_m2_medio", "valor_medio_transacao"]:
        if col in sazonal.columns:
            sazonal[col] = sazonal[col].round(2)

    print(f"\n  📊 Sazonalidade do Mercado:")
    print(f"  {'Mês':<12} {'Índ.Preço':>10} {'Índ.Volume':>10} {'Recomendação'}")
    print(f"  {'─'*60}")
    for _, row in sazonal.iterrows():
        emoji = "🟢" if "COMPRAR" in row["recomendacao"] else (
            "🔴" if "VENDER" in row["recomendacao"] else "⚪"
        )
        print(
            f"  {row['nome_mes']:<12} {row['indice_preco']:>10.3f} "
            f"{row['indice_volume']:>10.3f} {emoji} {row['recomendacao']}"
        )

    return sazonal

def best_months_by_region(df: pd.DataFrame, top_n: int = 3) -> pd.DataFrame:
    print(f"\n📍 Melhores meses para venda por bairro (top {top_n})...")

    required = ["mes_transacao", "preco_m2", "bairro"]
    df = df.dropna(subset=required).copy()

    monthly = (
        df.groupby(["bairro", "mes_transacao"])
        .agg(
            preco_m2_mediano=("preco_m2", "median"),
            n=("preco_m2", "count"),
        )
        .reset_index()
    )

    bairros_validos = monthly.groupby("bairro")["n"].sum()
    bairros_validos = bairros_validos[bairros_validos >= 50].index
    monthly = monthly[monthly["bairro"].isin(bairros_validos)]

    monthly["rank_mes"] = monthly.groupby("bairro")["preco_m2_mediano"].rank(
        ascending=False, method="min"
    )

    best = (
        monthly[monthly["rank_mes"] <= top_n]
        .sort_values(["bairro", "rank_mes"])
        .copy()
    )

    best["nome_mes"] = best["mes_transacao"].map(MESES_NOME)
    best["preco_m2_mediano"] = best["preco_m2_mediano"].round(2)

    print(f"  ✓ {best['bairro'].nunique()} bairros analisados")

    return best

def save_seasonality(sazonal: pd.DataFrame, by_region: pd.DataFrame = None) -> Path:
    output_path = OUTPUT_DIR / "sazonalidade_mercado.csv"
    sazonal.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"\n  💾 Sazonalidade: {output_path}")

    if by_region is not None:
        region_path = OUTPUT_DIR / "sazonalidade_por_bairro.csv"
        by_region.to_csv(region_path, index=False, encoding="utf-8-sig")
        print(f"  💾 Por bairro: {region_path}")

    return output_path

if __name__ == "__main__":
    scored_path = PROCESSED_DIR / "scores_oportunidade.parquet"
    enriched_path = PROCESSED_DIR / "transacoes_enriquecidas.parquet"

    path = scored_path if scored_path.exists() else enriched_path

    if path.exists():
        df = pd.read_parquet(path)
        sazonal = analyze_seasonality(df)
        by_region = best_months_by_region(df)
        save_seasonality(sazonal, by_region)
    else:
        print("❌ Dados processados não encontrados. Execute as etapas anteriores.")
