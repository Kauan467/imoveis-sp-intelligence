import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

class TestCleanITBI:

    def _make_sample_df(self):
        return pd.DataFrame({
            "SQL": ["001.001.0001-0", "002.002.0002-0", "003.003.0003-0"],
            "Valor da Transação": ["500.000,00", "300.000,00", "1.200.000,00"],
            "Valor Venal de Referência": ["600.000,00", "350.000,00", "1.000.000,00"],
            "Área Construída": ["80", "50", "120"],
            "Área do Terreno": ["100", "60", "200"],
            "Natureza da Transação": [
                "Compra e Venda", "Compra e Venda", "Permuta"
            ],
            "Data da Transação": ["2024-01-15", "2024-06-20", "2024-03-10"],
            "Bairro": ["MOEMA", "PINHEIROS", "TATUAPE"],
            "Tipo de Imóvel": ["RESIDENCIAL", "RESIDENCIAL", "COMERCIAL"],
        })

    def test_clean_removes_non_compra_venda(self):
        from src.processing.clean_itbi import clean_itbi

        df = self._make_sample_df()
        result = clean_itbi(df)

        assert len(result) == 2

    def test_clean_converts_monetary_values(self):
        from src.processing.clean_itbi import clean_itbi

        df = self._make_sample_df()
        result = clean_itbi(df)

        assert result["valor_transacao"].dtype in [np.float64, np.float32]
        assert result["valor_transacao"].iloc[0] == 500_000.0

    def test_clean_calculates_preco_m2(self):
        from src.processing.clean_itbi import clean_itbi

        df = self._make_sample_df()
        result = clean_itbi(df)

        expected = 500_000 / 80
        assert abs(result["preco_m2"].iloc[0] - expected) < 1

    def test_clean_removes_outlier_values(self):
        from src.processing.clean_itbi import clean_itbi

        df = self._make_sample_df()
        outlier = pd.DataFrame({
            "SQL": ["999.999.9999-0"],
            "Valor da Transação": ["100"],
            "Natureza da Transação": ["Compra e Venda"],
            "Data da Transação": ["2024-01-01"],
            "Bairro": ["MOEMA"],
        })
        df = pd.concat([df, outlier], ignore_index=True)
        result = clean_itbi(df)

        assert "999.999.9999-0" not in result["sql_code"].values

class TestROISimulator:

    def test_simulate_basic(self):
        from src.analysis.roi_simulator import simulate_roi

        result = simulate_roi(
            valor_compra=400_000,
            area_m2=60,
            preco_m2_bairro=8_000,
            reformas=["pintura_interna"],
            meses_para_venda=12,
        )

        assert "investimento" in result
        assert "retorno" in result
        assert "comparativo" in result
        assert result["investimento"]["valor_compra"] == 400_000

    def test_simulate_roi_positive(self):
        from src.analysis.roi_simulator import simulate_roi

        result = simulate_roi(
            valor_compra=200_000,
            area_m2=60,
            preco_m2_bairro=8_000,
            reformas=["pintura_interna", "piso_novo"],
            meses_para_venda=6,
        )

        assert result["retorno"]["roi_percentual"] > 0

    def test_simulate_empty_reformas(self):
        from src.analysis.roi_simulator import simulate_roi

        result = simulate_roi(
            valor_compra=400_000,
            area_m2=60,
            preco_m2_bairro=8_000,
            reformas=[],
        )

        assert result["investimento"]["custo_reforma"] == 0

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
