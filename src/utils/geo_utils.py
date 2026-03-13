import pandas as pd
from src.utils.constants import DISTRITO_PARA_ZONA

def add_zona(df: pd.DataFrame, col_distrito: str = "bairro") -> pd.DataFrame:
    df = df.copy()
    df["zona"] = df[col_distrito].map(DISTRITO_PARA_ZONA).fillna("Outros")
    return df

def filter_by_zona(df: pd.DataFrame, zona: str) -> pd.DataFrame:
    if "zona" not in df.columns:
        df = add_zona(df)
    return df[df["zona"] == zona].copy()
