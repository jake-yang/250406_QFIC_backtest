from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from qfic_backtest.config import load_scenario
from qfic_backtest.core import run_scenario
from qfic_backtest.reporting import build_comparison_rows


def main() -> None:
    st.set_page_config(page_title="QFIC Backtest", layout="wide")
    st.title("QFIC Backtest Workbench")
    st.caption("Configuration-first ETF backtest app with extensible benchmark support.")

    default_path = str((Path(__file__).resolve().parents[3] / "examples" / "01_basic_dual_benchmark.json"))
    config_path = st.text_input("Scenario JSON path", value=default_path)

    if not config_path:
        st.info("Enter a scenario path to begin.")
        return

    config = load_scenario(config_path)
    st.subheader("Configuration Summary")
    st.json(config.normalized_dict(), expanded=True)

    if not st.button("Run Backtest", type="primary"):
        st.info("Review the configuration above, then run the backtest.")
        return

    result = run_scenario(config)
    rows = build_comparison_rows(result)

    st.subheader("Results")
    st.dataframe(rows, use_container_width=True)

    st.subheader("Portfolio Value Over Time")
    chart_data = {"date": [point.date.isoformat() for point in result.target.history], result.target.label: [point.value for point in result.target.history]}
    for comparison in result.comparisons:
        chart_data[comparison.label] = [point.value for point in comparison.history]
    st.line_chart(chart_data, x="date")

    st.subheader("Scenario Snapshot")
    st.code(json.dumps(result.config_summary, indent=2), language="json")


if __name__ == "__main__":
    main()
