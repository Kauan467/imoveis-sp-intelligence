import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import RAW_GEOSAMPA_DIR

try:
    import geopandas as gpd
    HAS_GEOPANDAS = True
except ImportError:
    HAS_GEOPANDAS = False

def load_shapefile(name: str) -> "gpd.GeoDataFrame":
    if not HAS_GEOPANDAS:
        raise ImportError("geopandas é necessário: pip install geopandas")

    filepath = RAW_GEOSAMPA_DIR / f"{name}.shp"

    if not filepath.exists():
        shps = list(RAW_GEOSAMPA_DIR.glob("*.shp"))
        if shps:
            print(f"  Shapefiles disponíveis: {[s.stem for s in shps]}")
        raise FileNotFoundError(
            f"Arquivo {filepath} não encontrado.\n"
            f"Baixe do GeoSampa e salve em: {RAW_GEOSAMPA_DIR}/"
        )

    gdf = gpd.read_file(filepath)
    print(f"  ✓ {name}: {len(gdf):,} geometrias carregadas")
    return gdf

def load_distritos() -> "gpd.GeoDataFrame":
    return load_shapefile("distritos")

def load_zoneamento() -> "gpd.GeoDataFrame":
    return load_shapefile("zoneamento")

if __name__ == "__main__":
    shps = list(RAW_GEOSAMPA_DIR.glob("*.shp"))
    if shps:
        print(f"Shapefiles disponíveis: {[s.stem for s in shps]}")
        for shp in shps:
            gdf = load_shapefile(shp.stem)
            print(f"  Colunas: {list(gdf.columns)}")
    else:
        print(
            f"❌ Nenhum shapefile encontrado em {RAW_GEOSAMPA_DIR}/\n"
            f"   Baixe do GeoSampa: https://geosampa.prefeitura.sp.gov.br\n"
            f"   → Download de Arquivos → Limites Administrativos → Distritos"
        )
