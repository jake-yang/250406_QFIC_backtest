from pathlib import Path
import tempfile
import unittest

from qfic_backtest.config import load_scenario
from qfic_backtest.core import run_scenario
from qfic_backtest.core.metrics import calculate_max_drawdown
from qfic_backtest.core.schedule import generate_monthly_schedule


class EngineTests(unittest.TestCase):
    def test_schedule_generates_expected_month_count(self) -> None:
        config = load_scenario(Path("examples/01_basic_dual_benchmark.json"))
        schedule = generate_monthly_schedule(
            start_date=config.investment.start_date,
            years=config.investment.years,
            amount=config.investment.contribution_amount,
        )

        self.assertEqual(len(schedule), 24)

    def test_tqqq_target_matches_default_tqqq_benchmark(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "scenario.json"
            config_path.write_text(
                """
                {
                  "scenario": {"name": "TQQQ identity"},
                  "investment": {
                    "start_date": "2020-01-31",
                    "years": 2,
                    "contribution_amount": 1000,
                    "contribution_frequency": "monthly",
                    "rebalance_mode": "contribution_only"
                  },
                  "strategy": {
                    "id": "tqqq_100",
                    "label": "TQQQ 100%",
                    "type": "fixed_allocation",
                    "assets": [{"ticker": "TQQQ", "weight": 1.0}]
                  },
                  "data_source": {
                    "provider": "csv",
                    "path": "/Users/jake/Pycharm/260406_QFIC_backtest/tests/fixtures/prices/sample_prices.csv"
                  }
                }
                """,
                encoding="utf-8",
            )
            config = load_scenario(config_path)
            result = run_scenario(config)
            benchmark = next(item for item in result.comparisons if item.id == "tqqq_benchmark")

            self.assertEqual(result.target.metrics.ending_value, benchmark.metrics.ending_value)
            self.assertEqual(result.target.metrics.max_drawdown, benchmark.metrics.max_drawdown)

    def test_spy_target_matches_default_sp500_benchmark(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "scenario.json"
            config_path.write_text(
                """
                {
                  "scenario": {"name": "SPY identity"},
                  "investment": {
                    "start_date": "2020-01-31",
                    "years": 2,
                    "contribution_amount": 1000,
                    "contribution_frequency": "monthly",
                    "rebalance_mode": "contribution_only"
                  },
                  "strategy": {
                    "id": "spy_100",
                    "label": "SPY 100%",
                    "type": "fixed_allocation",
                    "assets": [{"ticker": "SPY", "weight": 1.0}]
                  },
                  "data_source": {
                    "provider": "csv",
                    "path": "/Users/jake/Pycharm/260406_QFIC_backtest/tests/fixtures/prices/sample_prices.csv"
                  }
                }
                """,
                encoding="utf-8",
            )
            config = load_scenario(config_path)
            result = run_scenario(config)
            benchmark = next(item for item in result.comparisons if item.id == "sp500_benchmark")

            self.assertEqual(result.target.metrics.ending_value, benchmark.metrics.ending_value)
            self.assertEqual(result.target.metrics.max_drawdown, benchmark.metrics.max_drawdown)

    def test_metric_calculation_on_fixture_series(self) -> None:
        values = [100.0, 110.0, 90.0, 130.0]
        self.assertEqual(calculate_max_drawdown(values), 0.18181818181818182)

    def test_example_runs_end_to_end(self) -> None:
        config = load_scenario(Path("examples/01_basic_dual_benchmark.json"))
        result = run_scenario(config)

        self.assertEqual(result.config_summary["investment"]["rebalance_mode"], "contribution_only")
        self.assertEqual(result.target.metrics.total_contributions, 24000.0)
        self.assertEqual(len(result.comparisons), 2)


if __name__ == "__main__":
    unittest.main()
