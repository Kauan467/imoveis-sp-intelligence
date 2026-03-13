import sys
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import DATABASE_URL, PROCESSED_DIR, OUTPUT_DIR

try:
    from sqlalchemy import create_engine, text
    HAS_SQLALCHEMY = True
except ImportError:
    HAS_SQLALCHEMY = False

def get_engine():
    if not HAS_SQLALCHEMY:
        raise ImportError("sqlalchemy é necessário: pip install sqlalchemy psycopg2-binary")
    return create_engine(DATABASE_URL)

def load_transacoes(df: pd.DataFrame = None):
    engine = get_engine()

    if df is None:
        path = PROCESSED_DIR / "scores_oportunidade.parquet"
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {path}")
        df = pd.read_parquet(path)

    column_map = {
        "sql_code": "sql_code",
        "endereco": "endereco",
        "bairro": "bairro",
        "distrito": "distrito",
        "tipo_imovel": "tipo_imovel",
        "natureza_transacao": "natureza_transacao",
        "valor_transacao": "valor_transacao",
        "valor_venal_ref": "valor_venal_ref",
        "area_terreno_m2": "area_terreno_m2",
        "area_construida_m2": "area_construida_m2",
        "preco_m2": "preco_m2",
        "data_transacao": "data_transacao",
        "ano_transacao": "ano_transacao",
        "mes_transacao": "mes_transacao",
        "trimestre": "trimestre",
        "ds_uso_imovel": "uso_imovel",
        "cd_padrao_constr": "padrao_construtivo",
        "ano_construcao": "ano_construcao",
        "idade_imovel": "idade_imovel",
        "qt_pavimentos": "pavimentos",
        "fr_ideal": "fracao_ideal",
        "preco_m2_mediana_bairro": "preco_m2_mediana_bairro",
        "volume_bairro": "volume_bairro",
        "pct_abaixo_mediana": "pct_abaixo_mediana",
        "score_desconto": "score_desconto",
        "score_liquidez": "score_liquidez",
        "score_valorizacao": "score_valorizacao",
        "score_qualidade": "score_qualidade",
        "score_oportunidade": "score_oportunidade",
        "classificacao": "classificacao",
    }

    available = {k: v for k, v in column_map.items() if k in df.columns}
    df_db = df[list(available.keys())].rename(columns=available)

    if "classificacao" in df_db.columns:
        df_db["classificacao"] = df_db["classificacao"].astype(str)

    print(f"📤 Carregando {len(df_db):,} transações no banco...")

    df_db.to_sql(
        "transacoes",
        engine,
        if_exists="replace",
        index=False,
        chunksize=5000,
        method="multi",
    )

    print(f"  ✅ {len(df_db):,} registros inseridos na tabela 'transacoes'")

def load_sazonalidade():
    engine = get_engine()
    path = OUTPUT_DIR / "sazonalidade_mercado.csv"

    if not path.exists():
        print(f"  ⚠ {path} não encontrado. Pulando sazonalidade.")
        return

    df = pd.read_csv(path)
    df.to_sql("sazonalidade", engine, if_exists="replace", index=False)
    print(f"  ✅ {len(df)} meses inseridos na tabela 'sazonalidade'")

def load_reformas():
    engine = get_engine()
    path = OUTPUT_DIR / "simulacao_roi_reforma.csv"

    if not path.exists():
        print(f"  ⚠ {path} não encontrado. Pulando reformas.")
        return

    df = pd.read_csv(path)
    df.to_sql("reformas_referencia", engine, if_exists="replace", index=False)
    print(f"  ✅ {len(df)} reformas inseridas na tabela 'reformas_referencia'")

def run_sql_file(filepath: str):
    engine = get_engine()
    sql_path = Path(filepath)

    if not sql_path.exists():
        print(f"  ⚠ {sql_path} não encontrado.")
        return

    with open(sql_path) as f:
        sql = f.read()

    with engine.connect() as conn:
        for statement in sql.split(";"):
            statement = statement.strip()
            if statement:
                try:
                    conn.execute(text(statement))
                except Exception as e:
                    print(f"  ⚠ Erro no SQL: {e}")
        conn.commit()

    print(f"  ✅ Executado: {sql_path}")

def load_all():
    print("🗄️ Carregando dados no PostgreSQL...\n")

    load_transacoes()
    load_sazonalidade()
    load_reformas()

    sql_dir = Path(__file__).parent.parent.parent / "sql"
    views_path = sql_dir / "create_views.sql"
    if views_path.exists():
        run_sql_file(views_path)

    print("\n✅ Carga no banco concluída!")

if __name__ == "__main__":
    load_all()
