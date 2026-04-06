from pathlib import Path
import unittest

from qfic_backtest.config import load_scenario
from qfic_backtest.core import run_scenario
from qfic_backtest.reporting import render_cli_report


class ReportingTests(unittest.TestCase):
    def test_cli_report_shows_config_before_performance(self) -> None:
        config = load_scenario(Path("examples/01_basic_dual_benchmark.json"))
        result = run_scenario(config)
        report = render_cli_report(result)

        self.assertLess(report.index("=== Configuration Summary ==="), report.index("=== Performance Summary ==="))
        self.assertIn('"inflation_rate": 0.02', report)


if __name__ == "__main__":
    unittest.main()
