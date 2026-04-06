from pathlib import Path
import tempfile
import unittest

from qfic_backtest.config import load_scenario


class ConfigTests(unittest.TestCase):
    def test_loads_defaults_for_comparisons(self) -> None:
        config = load_scenario(Path("examples/01_basic_dual_benchmark.json"))
        normalized = config.normalized_dict()

        self.assertEqual(normalized["investment"]["years"], 2)
        self.assertEqual(normalized["assumptions"]["inflation_rate"], 0.02)
        self.assertEqual([item["ticker"] for item in normalized["comparisons"]], ["TQQQ", "SPY"])

    def test_rejects_invalid_weights(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            invalid_path = Path(temp_dir) / "invalid.json"
            invalid_path.write_text(
                """
                {
                  "scenario": {"name": "bad"},
                  "investment": {"start_date": "2020-01-31", "years": 1, "contribution_amount": 1000},
                  "strategy": {
                    "type": "fixed_allocation",
                    "assets": [{"ticker": "TQQQ", "weight": 0.7}]
                  },
                  "data_source": {"provider": "csv", "path": "missing.csv"}
                }
                """,
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "sum to 1.0"):
                load_scenario(invalid_path)


if __name__ == "__main__":
    unittest.main()
