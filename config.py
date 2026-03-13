import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

RAW_DIR = DATA_DIR / "raw"
RAW_ITBI_DIR = RAW_DIR / "itbi"
RAW_IPTU_DIR = RAW_DIR / "iptu"
RAW_GEOSAMPA_DIR = RAW_DIR / "geosampa"
RAW_IBGE_DIR = RAW_DIR / "ibge"

PROCESSED_DIR = DATA_DIR / "processed"
OUTPUT_DIR = DATA_DIR / "outputs"

for d in [RAW_ITBI_DIR, RAW_IPTU_DIR, RAW_GEOSAMPA_DIR, RAW_IBGE_DIR, PROCESSED_DIR, OUTPUT_DIR]:
    d.mkdir(parents=True, exist_ok=True)

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "imobiliario")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

ITBI_YEARS = [int(y) for y in os.getenv("ITBI_YEARS", "2022,2023,2024").split(",")]
IPTU_YEAR = int(os.getenv("IPTU_YEAR", "2024"))

MIN_VALOR_TRANSACAO = 10_000
MAX_VALOR_TRANSACAO = 50_000_000
MIN_AREA_M2 = 10
MIN_PRECO_M2 = 500
MAX_PRECO_M2 = 80_000

SCORE_PESOS = {
    "desconto": float(os.getenv("SCORE_PESO_DESCONTO", "0.40")),
    "liquidez": float(os.getenv("SCORE_PESO_LIQUIDEZ", "0.20")),
    "valorizacao": float(os.getenv("SCORE_PESO_VALORIZACAO", "0.20")),
    "qualidade": float(os.getenv("SCORE_PESO_QUALIDADE", "0.20")),
}

SCORE_BINS = [0, 30, 50, 70, 85, 100]
SCORE_LABELS = ["Evitar", "Abaixo da Média", "Neutro", "Boa Oportunidade", "Excelente"]

PADRAO_CONSTRUTIVO_MAP = {
    "L": 100,
    "S": 80,
    "M": 60,
    "P": 40,
    "MI": 20,
}

TAXA_OPORTUNIDADE_ANUAL = float(os.getenv("TAXA_OPORTUNIDADE_ANUAL", "0.12"))
CUSTOS_TRANSACAO_PCT = float(os.getenv("CUSTOS_TRANSACAO_PCT", "0.06"))

URLS = {
    "itbi": "https://prefeitura.sp.gov.br/web/fazenda/w/acesso_a_informacao/31501",
    "geosampa": "https://geosampa.prefeitura.sp.gov.br",
    "ibge": "https://www.ibge.gov.br/estatisticas/sociais/populacao.html",
    "fipezap": "https://fipezap.zapimoveis.com.br",
}
