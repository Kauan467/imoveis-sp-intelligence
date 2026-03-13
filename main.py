import sys
import time
import argparse
from pathlib import Path

from config import PROCESSED_DIR, OUTPUT_DIR, ITBI_YEARS, IPTU_YEAR

def step_1_load():
    print("=" * 60)
    print("ETAPA 1: Carga dos dados brutos")
    print("=" * 60)

    from src.ingestion.download_itbi import load_all_itbi
    from src.ingestion.download_iptu import load_iptu

    itbi = load_all_itbi(ITBI_YEARS)
    iptu = load_iptu(IPTU_YEAR)

    return itbi, iptu

def step_2_clean(itbi, iptu):
    print("=" * 60)
    print("ETAPA 2: Limpeza e padronização")
    print("=" * 60)

    from src.processing.clean_itbi import clean_itbi, save_clean_itbi
    from src.processing.clean_iptu import clean_iptu, save_clean_iptu

    itbi_clean = clean_itbi(itbi)
    save_clean_itbi(itbi_clean)

    iptu_clean = clean_iptu(iptu)
    save_clean_iptu(iptu_clean)

    return itbi_clean, iptu_clean

def step_3_merge(itbi_clean, iptu_clean):
    print("=" * 60)
    print("ETAPA 3: Cruzamento ITBI × IPTU")
    print("=" * 60)

    from src.processing.merge_datasets import merge_itbi_iptu, save_enriched

    merged = merge_itbi_iptu(itbi_clean, iptu_clean)
    save_enriched(merged)

    return merged

def step_4_enrich(merged):
    print("=" * 60)
    print("ETAPA 4: Enriquecimento com estatísticas")
    print("=" * 60)

    from src.processing.enrich_data import enrich_all

    enriched = enrich_all(merged)

    path = PROCESSED_DIR / "transacoes_enriquecidas.parquet"
    enriched.to_parquet(path, index=False)
    print(f"  💾 Salvo em: {path}")

    return enriched

def step_5_score(enriched):
    print("=" * 60)
    print("ETAPA 5: Score de Oportunidade (O QUE COMPRAR?)")
    print("=" * 60)

    from src.analysis.opportunity_score import calculate_opportunity_score, save_scores

    scored = calculate_opportunity_score(enriched)
    save_scores(scored)

    return scored

def step_6_seasonality(scored):
    print("=" * 60)
    print("ETAPA 6: Sazonalidade (QUANDO VENDER?)")
    print("=" * 60)

    from src.analysis.seasonality import analyze_seasonality, best_months_by_region, save_seasonality

    sazonal = analyze_seasonality(scored)
    by_region = best_months_by_region(scored)
    save_seasonality(sazonal, by_region)

    return sazonal

def step_7_roi():
    print("=" * 60)
    print("ETAPA 7: Simulador de ROI (VALE A PENA REFORMAR?)")
    print("=" * 60)

    from src.analysis.roi_simulator import save_roi_table

    save_roi_table()

def step_8_database():
    print("=" * 60)
    print("ETAPA 8: Carga no PostgreSQL")
    print("=" * 60)

    from src.database.load_data import load_all

    load_all()

def load_from_parquet():
    import pandas as pd

    data = {}

    paths = {
        "itbi_clean": PROCESSED_DIR / "transacoes_limpa.parquet",
        "iptu_clean": PROCESSED_DIR / "imoveis_cadastro.parquet",
        "merged": PROCESSED_DIR / "transacoes_enriquecidas.parquet",
        "scored": PROCESSED_DIR / "scores_oportunidade.parquet",
    }

    for name, path in paths.items():
        if path.exists():
            data[name] = pd.read_parquet(path)
            print(f"  📂 Carregado do cache: {name} ({len(data[name]):,} registros)")

    return data

def main(with_db: bool = False, start_step: int = 1):
    start = time.time()

    print("\n🏠 Sistema de Inteligência Imobiliária — São Paulo")
    print("=" * 60)
    print(f"  Anos ITBI: {ITBI_YEARS}")
    print(f"  Ano IPTU: {IPTU_YEAR}")
    print(f"  Banco de dados: {'SIM' if with_db else 'NÃO'}")
    print(f"  Passo inicial: {start_step}")
    print("=" * 60 + "\n")

    cache = {}
    if start_step > 1:
        cache = load_from_parquet()

    try:
        if start_step <= 1:
            itbi, iptu = step_1_load()
        else:
            itbi = cache.get("itbi_clean")
            iptu = cache.get("iptu_clean")

        if start_step <= 2 and itbi is not None and iptu is not None:
            itbi_clean, iptu_clean = step_2_clean(itbi, iptu)
        else:
            itbi_clean = cache.get("itbi_clean")
            iptu_clean = cache.get("iptu_clean")

        if start_step <= 3 and itbi_clean is not None and iptu_clean is not None:
            merged = step_3_merge(itbi_clean, iptu_clean)
        else:
            merged = cache.get("merged")

        if start_step <= 4 and merged is not None:
            enriched = step_4_enrich(merged)
        else:
            enriched = cache.get("merged")

        if start_step <= 5 and enriched is not None:
            scored = step_5_score(enriched)
        else:
            scored = cache.get("scored")

        if start_step <= 6 and scored is not None:
            step_6_seasonality(scored)

        if start_step <= 7:
            step_7_roi()

        if with_db:
            step_8_database()

    except FileNotFoundError as e:
        print(f"\n❌ Erro: {e}")
        print("\n📋 Próximos passos:")
        print("   1. Baixe os dados do ITBI e IPTU (ver README.md)")
        print("   2. Coloque em data/raw/itbi/ e data/raw/iptu/")
        print("   3. Execute novamente: python main.py")
        sys.exit(1)

    elapsed = time.time() - start
    minutes = int(elapsed // 60)
    seconds = int(elapsed % 60)

    print(f"\n{'=' * 60}")
    print(f"✅ Pipeline concluído em {minutes}m {seconds}s")
    print(f"")
    print(f"📁 Outputs gerados em: {OUTPUT_DIR}/")
    for f in OUTPUT_DIR.glob("*.csv"):
        print(f"   → {f.name}")
    print(f"\n📊 Próximo passo: Abrir Power BI e conectar aos CSVs")
    if not with_db:
        print(f"   (ou rode 'python main.py --with-db' para carregar no PostgreSQL)")
    print("=" * 60)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Pipeline do Sistema de Inteligência Imobiliária"
    )
    parser.add_argument(
        "--with-db",
        action="store_true",
        help="Também carregar dados no PostgreSQL",
    )
    parser.add_argument(
        "--step",
        type=int,
        default=1,
        choices=range(1, 9),
        help="Etapa inicial (1-8). Etapas anteriores usam cache do disco.",
    )

    args = parser.parse_args()
    main(with_db=args.with_db, start_step=args.step)
