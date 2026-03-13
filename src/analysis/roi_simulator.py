import sys
import pandas as pd
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import OUTPUT_DIR, TAXA_OPORTUNIDADE_ANUAL, CUSTOS_TRANSACAO_PCT

CUSTOS_REFORMA = {
    "pintura_interna": {
        "descricao": "Pintura interna completa",
        "custo_m2": 45,
        "custo_fixo": None,
        "impacto_valorizacao": 0.03,
        "prazo_dias": 7,
        "categoria": "Estética",
    },
    "pintura_fachada": {
        "descricao": "Pintura de fachada (casa)",
        "custo_m2": 65,
        "custo_fixo": None,
        "impacto_valorizacao": 0.05,
        "prazo_dias": 15,
        "categoria": "Estética",
    },
    "piso_novo": {
        "descricao": "Troca de piso (porcelanato)",
        "custo_m2": 180,
        "custo_fixo": None,
        "impacto_valorizacao": 0.06,
        "prazo_dias": 20,
        "categoria": "Acabamento",
    },
    "cozinha_completa": {
        "descricao": "Reforma completa de cozinha",
        "custo_m2": None,
        "custo_fixo": 25_000,
        "impacto_valorizacao": 0.08,
        "prazo_dias": 45,
        "categoria": "Cômodo",
    },
    "banheiro_completo": {
        "descricao": "Reforma completa de banheiro",
        "custo_m2": None,
        "custo_fixo": 18_000,
        "impacto_valorizacao": 0.06,
        "prazo_dias": 30,
        "categoria": "Cômodo",
    },
    "eletrica_hidraulica": {
        "descricao": "Reforma elétrica e hidráulica",
        "custo_m2": 120,
        "custo_fixo": None,
        "impacto_valorizacao": 0.04,
        "prazo_dias": 30,
        "categoria": "Infraestrutura",
    },
    "telhado": {
        "descricao": "Reforma do telhado",
        "custo_m2": 90,
        "custo_fixo": None,
        "impacto_valorizacao": 0.04,
        "prazo_dias": 20,
        "categoria": "Infraestrutura",
    },
    "reforma_geral": {
        "descricao": "Reforma geral (tudo incluso)",
        "custo_m2": 1_800,
        "custo_fixo": None,
        "impacto_valorizacao": 0.25,
        "prazo_dias": 120,
        "categoria": "Completa",
    },
}

def simulate_roi(
    valor_compra: float,
    area_m2: float,
    preco_m2_bairro: float,
    reformas: list[str],
    meses_para_venda: int = 12,
    taxa_oportunidade_anual: float = None,
    custos_transacao_pct: float = None,
) -> dict:
    if taxa_oportunidade_anual is None:
        taxa_oportunidade_anual = TAXA_OPORTUNIDADE_ANUAL
    if custos_transacao_pct is None:
        custos_transacao_pct = CUSTOS_TRANSACAO_PCT

    custo_reforma = 0
    prazo_total = 0
    valorizacao_total = 0
    detalhes_reforma = []

    for reforma_key in reformas:
        if reforma_key not in CUSTOS_REFORMA:
            print(f"  ⚠ Reforma '{reforma_key}' não reconhecida. Opções: {list(CUSTOS_REFORMA.keys())}")
            continue

        ref = CUSTOS_REFORMA[reforma_key]

        if ref["custo_m2"] is not None:
            custo = ref["custo_m2"] * area_m2
        elif ref["custo_fixo"] is not None:
            custo = ref["custo_fixo"]
        else:
            continue

        custo_reforma += custo
        prazo_total += ref["prazo_dias"]
        valorizacao_total += ref["impacto_valorizacao"]

        detalhes_reforma.append({
            "reforma": ref["descricao"],
            "categoria": ref["categoria"],
            "custo": round(custo, 2),
            "valorizacao_esperada_pct": ref["impacto_valorizacao"] * 100,
            "prazo_dias": ref["prazo_dias"],
        })

    valor_pos_reforma = valor_compra * (1 + valorizacao_total)

    teto_bairro = preco_m2_bairro * area_m2 * 1.15
    valor_venda_estimado = min(valor_pos_reforma, teto_bairro)
    foi_limitado = valor_pos_reforma > teto_bairro

    custo_compra = valor_compra * (custos_transacao_pct / 2)
    custo_venda = valor_venda_estimado * (custos_transacao_pct / 2)
    custos_transacao_total = custo_compra + custo_venda
    investimento_total = valor_compra + custo_reforma + custos_transacao_total

    lucro_bruto = valor_venda_estimado - investimento_total
    roi_pct = (lucro_bruto / investimento_total) * 100

    rendimento_cdi = investimento_total * (
        (1 + taxa_oportunidade_anual) ** (meses_para_venda / 12) - 1
    )
    lucro_vs_cdi = lucro_bruto - rendimento_cdi

    resultado = {
        "investimento": {
            "valor_compra": round(valor_compra, 2),
            "custo_reforma": round(custo_reforma, 2),
            "custos_transacao": round(custos_transacao_total, 2),
            "investimento_total": round(investimento_total, 2),
        },
        "retorno": {
            "valor_venda_estimado": round(valor_venda_estimado, 2),
            "lucro_bruto": round(lucro_bruto, 2),
            "roi_percentual": round(roi_pct, 1),
            "roi_mensal": round(roi_pct / max(meses_para_venda, 1), 2),
            "limitado_pelo_teto": foi_limitado,
        },
        "comparativo": {
            "rendimento_cdi_periodo": round(rendimento_cdi, 2),
            "lucro_acima_cdi": round(lucro_vs_cdi, 2),
            "vale_a_pena": lucro_vs_cdi > 0,
        },
        "prazo": {
            "prazo_reforma_dias": prazo_total,
            "meses_para_venda": meses_para_venda,
        },
        "detalhes_reforma": detalhes_reforma,
    }

    return resultado

def generate_roi_table(df: pd.DataFrame, reformas: list[str] = None) -> pd.DataFrame:
    if reformas is None:
        reformas = list(CUSTOS_REFORMA.keys())

    rows = []
    for key in reformas:
        ref = CUSTOS_REFORMA[key]
        rows.append({
            "reforma_key": key,
            "reforma_descricao": ref["descricao"],
            "categoria": ref["categoria"],
            "custo_m2": ref["custo_m2"],
            "custo_fixo": ref["custo_fixo"],
            "valorizacao_pct": ref["impacto_valorizacao"] * 100,
            "prazo_dias": ref["prazo_dias"],
        })

    return pd.DataFrame(rows)

def save_roi_table() -> Path:
    table = generate_roi_table(pd.DataFrame())
    output_path = OUTPUT_DIR / "simulacao_roi_reforma.csv"
    table.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"  💾 Tabela ROI: {output_path}")
    return output_path

if __name__ == "__main__":
    print("🔧 Simulação de ROI — Exemplo\n")

    resultado = simulate_roi(
        valor_compra=400_000,
        area_m2=65,
        preco_m2_bairro=8_500,
        reformas=["pintura_interna", "piso_novo", "banheiro_completo"],
        meses_para_venda=12,
    )

    inv = resultado["investimento"]
    ret = resultado["retorno"]
    comp = resultado["comparativo"]

    print(f"  💰 Investimento:")
    print(f"     Compra:        R$ {inv['valor_compra']:>12,.2f}")
    print(f"     Reforma:       R$ {inv['custo_reforma']:>12,.2f}")
    print(f"     Transação:     R$ {inv['custos_transacao']:>12,.2f}")
    print(f"     TOTAL:         R$ {inv['investimento_total']:>12,.2f}")

    print(f"\n  📈 Retorno:")
    print(f"     Venda estimada: R$ {ret['valor_venda_estimado']:>12,.2f}")
    print(f"     Lucro bruto:    R$ {ret['lucro_bruto']:>12,.2f}")
    print(f"     ROI:            {ret['roi_percentual']:>10.1f}%")
    print(f"     ROI mensal:     {ret['roi_mensal']:>10.2f}%")

    print(f"\n  📊 vs CDI:")
    print(f"     CDI no período: R$ {comp['rendimento_cdi_periodo']:>12,.2f}")
    print(f"     Lucro vs CDI:   R$ {comp['lucro_acima_cdi']:>12,.2f}")
    print(f"     Vale a pena?    {'✅ SIM' if comp['vale_a_pena'] else '❌ NÃO'}")

    print(f"\n  🔨 Reformas:")
    for r in resultado["detalhes_reforma"]:
        print(f"     {r['reforma']}: R$ {r['custo']:,.2f} (+{r['valorizacao_esperada_pct']:.0f}%)")

    save_roi_table()
