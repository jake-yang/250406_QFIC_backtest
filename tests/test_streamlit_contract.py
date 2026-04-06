from pathlib import Path
import unittest

from qfic_backtest.config import load_scenario


class StreamlitContractTests(unittest.TestCase):
    def test_streamlit_visible_summary_fields_are_present_in_normalized_config(self) -> None:
        config = load_scenario(Path("examples/01_basic_dual_benchmark.json"))
        normalized = config.normalized_dict()

        self.assertEqual(normalized["scenario"]["name"], "SOXL vs TQQQ and S&P500")
        self.assertEqual(normalized["investment"]["start_date"], "2020-01-31")
        self.assertEqual(normalized["investment"]["years"], 2)
        self.assertEqual(normalized["investment"]["contribution_frequency"], "monthly")
        self.assertEqual(normalized["investment"]["rebalance_mode"], "contribution_only")
        self.assertEqual(normalized["assumptions"]["inflation_rate"], 0.02)
        self.assertEqual(normalized["data_source"]["provider"], "csv")


if __name__ == "__main__":
    unittest.main()
