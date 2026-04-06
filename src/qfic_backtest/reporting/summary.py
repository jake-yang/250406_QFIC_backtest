from __future__ import annotations

import json

from qfic_backtest.config.models import ScenarioConfig
from qfic_backtest.core.types import ScenarioResult, SimulationResult


def build_config_summary(config: ScenarioConfig) -> dict:
    return {
        "scenario": {
            "name": config.scenario.name,
        },
        "investment": {
            "start_date": config.investment.start_date.isoformat(),
            "years": config.investment.years,
            "contribution_amount": config.investment.contribution_amount,
            "contribution_frequency": config.investment.contribution_frequency,
            "rebalance_mode": config.investment.rebalance_mode,
        },
        "strategy": {
            "id": config.strategy.id,
            "label": config.strategy.label,
            "type": config.strategy.type,
            "assets": [
                {"ticker": asset.ticker, "weight": asset.weight} for asset in config.strategy.assets
            ],
        },
        "comparisons": [
            {
                "id": comparison.id,
                "label": comparison.label,
                "ticker": comparison.ticker,
                "monthly_contribution": comparison.monthly_contribution,
                "enabled": comparison.enabled,
            }
            for comparison in config.comparisons
        ],
        "assumptions": {
            "inflation_rate": config.assumptions.inflation_rate,
            "currency": config.assumptions.currency,
        },
        "output": {
            "display_currency": config.output.display_currency,
        },
        "data_source": {
            "provider": config.data_source.provider,
            "path": config.data_source.path,
            "notes": config.data_source.notes,
        },
    }


def build_comparison_rows(result: ScenarioResult) -> list[dict]:
    rows = [_row_for_simulation("Target", result.target, baseline=None)]
    for comparison in result.comparisons:
        rows.append(_row_for_simulation("Comparison", comparison, baseline=result.target))
    return rows


def _row_for_simulation(kind: str, simulation: SimulationResult, baseline: SimulationResult | None) -> dict:
    excess = None
    if baseline is not None:
        excess = baseline.metrics.ending_value - simulation.metrics.ending_value
    return {
        "kind": kind,
        "label": simulation.label,
        "ending_value": round(simulation.metrics.ending_value, 2),
        "total_contributions": round(simulation.metrics.total_contributions, 2),
        "annualized_return": round(simulation.metrics.annualized_return, 6),
        "max_drawdown": round(simulation.metrics.max_drawdown, 6),
        "target_minus_this": None if excess is None else round(excess, 2),
    }


def render_cli_report(result: ScenarioResult) -> str:
    lines = [
        "=== Configuration Summary ===",
        json.dumps(result.config_summary, indent=2),
        "",
        "=== Performance Summary ===",
        _format_simulation(result.target),
    ]
    for comparison in result.comparisons:
        lines.append(_format_simulation(comparison))
        lines.append(
            f"  Excess ending value vs target: "
            f"{round(result.target.metrics.ending_value - comparison.metrics.ending_value, 2)}"
        )
    return "\n".join(lines)


def _format_simulation(simulation: SimulationResult) -> str:
    return (
        f"{simulation.label}\n"
        f"  Ending value: {round(simulation.metrics.ending_value, 2)}\n"
        f"  Total contributions: {round(simulation.metrics.total_contributions, 2)}\n"
        f"  Annualized return: {round(simulation.metrics.annualized_return, 6)}\n"
        f"  Max drawdown: {round(simulation.metrics.max_drawdown, 6)}"
    )
