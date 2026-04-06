from __future__ import annotations

import argparse

from qfic_backtest.config import load_scenario
from qfic_backtest.core import run_scenario
from qfic_backtest.reporting import render_cli_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a QFIC backtest scenario from JSON.")
    parser.add_argument("config", help="Path to a scenario JSON file")
    args = parser.parse_args()

    config = load_scenario(args.config)
    result = run_scenario(config)
    print(render_cli_report(result))


if __name__ == "__main__":
    main()
