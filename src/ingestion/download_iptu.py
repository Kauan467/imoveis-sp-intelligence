import sys
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import RAW_IPTU_DIR, IPTU_YEAR, URLS

def load_iptu(year: int = None) -> pd.DataFrame:
    if year is None:
        year = IPTU_YEAR

    filepath = RAW_IPTU_DIR / f"IPTU_{year}.csv"

    if not filepath.exists():
        raise FileNotFoundError(
            f"Arquivo {filepath} não encontrado.\n"
            f"Baixe do GeoSampa: {URLS['geosampa']}\n"
            f"  → Download de Arquivos → Cadastro → IPTU\n"
            f"Salve como: {filepath}"
        )

    print(f"📥 Carregando IPTU {year}... (pode levar alguns minutos)")

    for encoding in ["latin-1", "utf-8", "cp1252"]:
        for sep in [";", ","]:
            try:
                df = pd.read_csv(
                    filepath,
                    sep=sep,
                    encoding=encoding,
                    low_memory=False,
                    on_bad_lines="skip",
                )
                if len(df.columns) > 3:
                    break
            except Exception:
                continue
        else:
            continue
        break
    else:
        raise RuntimeError(
            f"Não foi possível ler {filepath}. "
            "Verifique o formato do arquivo (encoding e separador)."
        )

    df.columns = df.columns.str.strip().str.lower()

    print(f"  ✓ {len(df):,} imóveis carregados ({len(df.columns)} colunas)")
    print(f"  Colunas disponíveis: {list(df.columns)}")

    return df

def load_iptu_light(year: int = None, sample_frac: float = 0.1) -> pd.DataFrame:
    df = load_iptu(year)
    sample = df.sample(frac=sample_frac, random_state=42)
    print(f"  🔬 Amostra: {len(sample):,} imóveis ({sample_frac:.0%})")
    return sample

if __name__ == "__main__":
    try:
        df = load_iptu()
        print(f"\nPrimeiras linhas:")
        print(df.head())
        print(f"\nTipos:")
        print(df.dtypes)
    except FileNotFoundError as e:
        print(f"❌ {e}")
