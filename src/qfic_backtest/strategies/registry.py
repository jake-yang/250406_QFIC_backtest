from __future__ import annotations

from dataclasses import dataclass

from qfic_backtest.config.models import ComparisonPreset


@dataclass(frozen=True, slots=True)
class StrategyDefinition:
    id: str
    label: str
    description: str
    required_parameters: tuple[str, ...]
    builder: str


strategy_registry: dict[str, StrategyDefinition] = {
    "fixed_allocation": StrategyDefinition(
        id="fixed_allocation",
        label="Fixed Allocation",
        description="Long-only ETF portfolio with contribution-only rebalancing.",
        required_parameters=("assets",),
        builder="build_fixed_allocation",
    ),
    "benchmark_tqqq": StrategyDefinition(
        id="benchmark_tqqq",
        label="TQQQ Monthly Benchmark",
        description="Monthly level investment into TQQQ for the same investment horizon.",
        required_parameters=(),
        builder="build_benchmark",
    ),
    "benchmark_sp500": StrategyDefinition(
        id="benchmark_sp500",
        label="S&P500 Monthly Benchmark",
        description="Monthly level investment into an S&P500 proxy for the same investment horizon.",
        required_parameters=(),
        builder="build_benchmark",
    ),
}


def get_default_comparison_presets(main_amount: float) -> list[ComparisonPreset]:
    return [
        ComparisonPreset(
            id="tqqq_benchmark",
            label="TQQQ Monthly Level Investment",
            description="Default benchmark: invest the same monthly amount into TQQQ.",
            ticker="TQQQ",
            monthly_contribution=main_amount,
        ),
        ComparisonPreset(
            id="sp500_benchmark",
            label="S&P500 Monthly Level Investment",
            description="Default benchmark: invest the same monthly amount into SPY as S&P500 proxy.",
            ticker="SPY",
            monthly_contribution=main_amount,
        ),
    ]
