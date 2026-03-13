import sys
import pandas as pd
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import (
    PROCESSED_DIR, OUTPUT_DIR,
    SCORE_PESOS, SCORE_BINS, SCORE_LABELS,
    PADRAO_CONSTRUTIVO_MAP,
)

def _score_desconto(df: pd.DataFrame) -> pd.Series:
    grupo = ["bairro"]
    if "tipo_imovel" in df.columns:
        grupo.append("tipo_imovel")

    mediana = df.groupby(grupo)["preco_m2"].transform("median")

    pct_abaixo = ((mediana - df["preco_m2"]) / mediana * 100).fillna(0)

    return pct_abaixo.clip(-50, 50).add(50)

def _score_liquidez(df: pd.DataFrame) -> pd.Series:
    volume = df.groupby("bairro")["sql_code"].transform("count")
    return volume.rank(pct=True).mul(100)

def _score_valorizacao(df: pd.DataFrame) -> pd.Series:
    if "ano_transacao" not in df.columns:
        return pd.Series(50, index=df.index)

    preco_anual = (
        df.groupby(["bairro", "ano_transacao"])["preco_m2"]
        .median()
        .reset_index()
        .sort_values(["bairro", "ano_transacao"])
    )

    preco_anual["variacao_yoy"] = (
        preco_anual.groupby("bairro")["preco_m2"].pct_change() * 100
    )

    ultima = (
        preco_anual.dropna(subset=["variacao_yoy"])
        .groupby("bairro")
        .last()[["variacao_yoy"]]
        .reset_index()
    )

    df_temp = df[["bairro"]].merge(ultima, on="bairro", how="left")

    score = df_temp["variacao_yoy"].fillna(0).clip(-20, 40).add(20).div(60).mul(100)
    score.index = df.index
    return score

def _score_qualidade(df: pd.DataFrame) -> pd.Series:
    if "cd_padrao_constr" in df.columns:
        score_padrao = df["cd_padrao_constr"].map(PADRAO_CONSTRUTIVO_MAP).fillna(50)
    else:
        score_padrao = pd.Series(50, index=df.index)

    if "idade_imovel" in df.columns:
        penalidade = np.where(
            df["idade_imovel"] > 50, -10,
            np.where(df["idade_imovel"] > 30, -5, 0)
        )
    else:
        penalidade = 0

    return (score_padrao + penalidade).clip(0, 100)

def calculate_opportunity_score(df: pd.DataFrame) -> pd.DataFrame:
    print("🎯 Calculando Score de Oportunidade...")

    df = df.copy()

    required = ["preco_m2", "bairro", "sql_code"]
    for col in required:
        if col not in df.columns:
            raise KeyError(f"Coluna obrigatória '{col}' não encontrada")

    mask_valid = df["preco_m2"].notna() & (df["bairro"] != "")
    print(f"  Registros válidos para scoring: {mask_valid.sum():,} de {len(df):,}")

    df.loc[mask_valid, "score_desconto"] = _score_desconto(df[mask_valid])
    df.loc[mask_valid, "score_liquidez"] = _score_liquidez(df[mask_valid])
    df.loc[mask_valid, "score_valorizacao"] = _score_valorizacao(df[mask_valid])
    df.loc[mask_valid, "score_qualidade"] = _score_qualidade(df[mask_valid])

    df.loc[mask_valid, "score_oportunidade"] = (
        df.loc[mask_valid, "score_desconto"] * SCORE_PESOS["desconto"] +
        df.loc[mask_valid, "score_liquidez"] * SCORE_PESOS["liquidez"] +
        df.loc[mask_valid, "score_valorizacao"] * SCORE_PESOS["valorizacao"] +
        df.loc[mask_valid, "score_qualidade"] * SCORE_PESOS["qualidade"]
    ).round(1)

    df["classificacao"] = pd.cut(
        df["score_oportunidade"],
        bins=SCORE_BINS,
        labels=SCORE_LABELS,
        include_lowest=True,
    )

    print(f"\n  📊 Distribuição de Oportunidades:")
    dist = df["classificacao"].value_counts().sort_index()
    for label, count in dist.items():
        pct = count / mask_valid.sum() * 100
        print(f"     {label}: {count:,} ({pct:.1f}%)")

    return df

def get_top_opportunities(df: pd.DataFrame, n: int = 50, min_score: float = 70) -> pd.DataFrame:
    cols = [
        "sql_code", "endereco", "bairro", "tipo_imovel",
        "valor_transacao", "preco_m2", "area_construida_m2",
        "pct_abaixo_mediana", "score_oportunidade", "classificacao",
        "data_transacao", "idade_imovel", "cd_padrao_constr",
    ]
    available = [c for c in cols if c in df.columns]

    top = (
        df[df["score_oportunidade"] >= min_score]
        [available]
        .sort_values("score_oportunidade", ascending=False)
        .head(n)
    )

    return top

def save_scores(df: pd.DataFrame) -> tuple[Path, Path]:
    full_path = PROCESSED_DIR / "scores_oportunidade.parquet"
    df.to_parquet(full_path, index=False)
    print(f"  💾 Scores completos: {full_path}")

    top = get_top_opportunities(df, n=500, min_score=60)
    output_path = OUTPUT_DIR / "dashboard_oportunidades.csv"
    top.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"  💾 Top oportunidades: {output_path}")

    return full_path, output_path

if __name__ == "__main__":
    enriched_path = PROCESSED_DIR / "transacoes_enriquecidas.parquet"

    if enriched_path.exists():
        df = pd.read_parquet(enriched_path)
        scored = calculate_opportunity_score(df)
        save_scores(scored)
    else:
        print(
            "❌ Arquivo enriquecido não encontrado.\n"
            "   Execute primeiro: python -m src.processing.merge_datasets"
        )
