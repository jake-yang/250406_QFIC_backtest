from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

from qfic_backtest.config.models import (
    AssetWeight,
    AssumptionsSection,
    ComparisonPreset,
    DataSourceSection,
    InvestmentSection,
    OutputSection,
    ScenarioConfig,
    ScenarioSection,
    StrategySection,
)
from qfic_backtest.strategies.registry import get_default_comparison_presets


def _parse_date(value: str) -> date:
    return date.fromisoformat(value)


def load_scenario(path: str | Path) -> ScenarioConfig:
    scenario_path = Path(path)
    raw = json.loads(scenario_path.read_text(encoding="utf-8"))

    scenario = ScenarioSection(name=raw["scenario"]["name"])

    investment = InvestmentSection(
        start_date=_parse_date(raw["investment"]["start_date"]),
        years=int(raw["investment"]["years"]),
        contribution_amount=float(raw["investment"]["contribution_amount"]),
        contribution_frequency=raw["investment"].get("contribution_frequency", "monthly"),
        rebalance_mode=raw["investment"].get("rebalance_mode", "contribution_only"),
    )

    strategy_assets = [
        AssetWeight(ticker=item["ticker"], weight=float(item["weight"]))
        for item in raw["strategy"]["assets"]
    ]
    strategy = StrategySection(
        id=raw["strategy"].get("id", "user_strategy"),
        label=raw["strategy"].get("label", "User Strategy"),
        description=raw["strategy"].get(
            "description", "User-defined fixed allocation strategy."
        ),
        type=raw["strategy"].get("type", "fixed_allocation"),
        assets=strategy_assets,
        builder=raw["strategy"].get("builder", "fixed_allocation"),
    )

    assumptions_raw = raw.get("assumptions", {})
    assumptions = AssumptionsSection(
        inflation_rate=float(assumptions_raw.get("inflation_rate", 0.0)),
        currency=assumptions_raw.get("currency", "USD"),
    )

    output_raw = raw.get("output", {})
    output = OutputSection(display_currency=output_raw.get("display_currency", "USD"))

    data_raw = raw.get("data_source", {})
    data_source = DataSourceSection(
        provider=data_raw.get("provider", "csv"),
        path=_resolve_data_path(scenario_path, data_raw.get("path", "")),
        price_column=data_raw.get("price_column", "close"),
        notes=data_raw.get("notes", ""),
    )

    comparisons = _load_comparisons(raw.get("comparisons"), investment.contribution_amount)

    config = ScenarioConfig(
        scenario=scenario,
        investment=investment,
        strategy=strategy,
        comparisons=comparisons,
        assumptions=assumptions,
        output=output,
        data_source=data_source,
    )
    config.validate()
    return config


def _resolve_data_path(scenario_path: Path, path_value: str) -> str:
    if not path_value:
        return ""
    path = Path(path_value)
    if path.is_absolute():
        return str(path)
    return str((scenario_path.parent / path).resolve())


def _load_comparisons(raw: list[dict[str, Any]] | None, main_amount: float) -> list[ComparisonPreset]:
    if not raw:
        return get_default_comparison_presets(main_amount)

    comparisons: list[ComparisonPreset] = []
    for item in raw:
        amount = (
            main_amount if item.get("use_main_contribution", True) else float(item["monthly_contribution"])
        )
        comparisons.append(
            ComparisonPreset(
                id=item["id"],
                label=item["label"],
                description=item.get("description", ""),
                ticker=item["ticker"],
                monthly_contribution=amount,
                enabled=bool(item.get("enabled", True)),
                builder=item.get("builder", "benchmark_preset"),
            )
        )
    return comparisons
