import sys
import pandas as pd
from pathlib import Path
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import RAW_ITBI_DIR, ITBI_YEARS, URLS

def load_itbi_year(year: int) -> pd.DataFrame:
    filepath = RAW_ITBI_DIR / f"ITBI_{year}.xlsx"

    if not filepath.exists():
        raise FileNotFoundError(
            f"Arquivo {filepath} não encontrado.\n"
            f"Baixe manualmente de: {URLS['itbi']}\n"
            f"Salve como: {filepath}"
        )

    all_months = []
    xls = pd.ExcelFile(filepath)

    for sheet_name in tqdm(xls.sheet_names, desc=f"  ITBI {year}"):
        try:
            df = pd.read_excel(xls, sheet_name=sheet_name)
            if df.empty:
                continue
            df["mes_referencia_pagto"] = sheet_name.strip()
            df["ano_referencia_pagto"] = year
            all_months.append(df)
        except Exception as e:
            print(f"    ⚠ Erro na aba '{sheet_name}': {e}")

    if not all_months:
        raise ValueError(f"Nenhum dado encontrado no arquivo ITBI_{year}.xlsx")

    return pd.concat(all_months, ignore_index=True)

def load_all_itbi(years: list[int] = None) -> pd.DataFrame:
    if years is None:
        years = ITBI_YEARS

    print(f"📥 Carregando ITBI para os anos: {years}")

    frames = []
    for year in years:
        try:
            df = load_itbi_year(year)
            frames.append(df)
            print(f"  ✓ {year}: {len(df):,} transações")
        except FileNotFoundError as e:
            print(f"  ✗ {year}: arquivo não encontrado")
        except Exception as e:
            print(f"  ✗ {year}: {e}")

    if not frames:
        raise RuntimeError(
            f"Nenhum arquivo ITBI encontrado em {RAW_ITBI_DIR}/\n"
            f"Baixe os arquivos de: {URLS['itbi']}"
        )

    combined = pd.concat(frames, ignore_index=True)
    print(f"\n  📊 Total: {len(combined):,} transações de {len(frames)} ano(s)\n")
    return combined

def list_available_files() -> list[int]:
    available = []
    for f in RAW_ITBI_DIR.glob("ITBI_*.xlsx"):
        try:
            year = int(f.stem.split("_")[1])
            available.append(year)
        except (ValueError, IndexError):
            pass
    return sorted(available)

if __name__ == "__main__":
    available = list_available_files()
    if available:
        print(f"Arquivos ITBI disponíveis: {available}")
        df = load_all_itbi(available)
        print(df.head())
        print(f"\nColunas: {list(df.columns)}")
    else:
        print(
            f"❌ Nenhum arquivo ITBI encontrado em {RAW_ITBI_DIR}/\n"
            f"   Baixe de: {URLS['itbi']}\n"
            f"   Salve como: ITBI_2019.xlsx, ITBI_2020.xlsx, etc."
        )
