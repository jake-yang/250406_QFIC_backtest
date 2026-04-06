from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date
from typing import Any


VALID_FREQUENCIES = {"monthly"}
VALID_REBALANCE_MODES = {"contribution_only"}


@dataclass(slots=True)
class ScenarioSection:
    name: str


@dataclass(slots=True)
class InvestmentSection:
    start_date: date
    years: int
    contribution_amount: float
    contribution_frequency: str = "monthly"
    rebalance_mode: str = "contribution_only"

    def validate(self) -> None:
        if self.years <= 0:
            raise ValueError("investment.years must be greater than 0")
        if self.contribution_amount <= 0:
            raise ValueError("investment.contribution_amount must be greater than 0")
        if self.contribution_frequency not in VALID_FREQUENCIES:
            raise ValueError(
                f"investment.contribution_frequency must be one of {sorted(VALID_FREQUENCIES)}"
            )
        if self.rebalance_mode not in VALID_REBALANCE_MODES:
            raise ValueError(
                f"investment.rebalance_mode must be one of {sorted(VALID_REBALANCE_MODES)}"
            )


@dataclass(slots=True)
class AssetWeight:
    ticker: str
    weight: float


@dataclass(slots=True)
class StrategySection:
    id: str
    label: str
    description: str
    type: str
    assets: list[AssetWeight]
    builder: str = "fixed_allocation"

    def validate(self) -> None:
        if self.type != "fixed_allocation":
            raise ValueError("strategy.type must be 'fixed_allocation' in v1")
        if not self.assets:
            raise ValueError("strategy.assets must contain at least one asset")
        total_weight = sum(asset.weight for asset in self.assets)
        if round(total_weight, 8) != 1.0:
            raise ValueError("strategy asset weights must sum to 1.0")
        for asset in self.assets:
            if asset.weight <= 0:
                raise ValueError("strategy asset weights must be greater than 0")


@dataclass(slots=True)
class ComparisonPreset:
    id: str
    label: str
    description: str
    ticker: str
    monthly_contribution: float | None = None
    enabled: bool = True
    builder: str = "benchmark_preset"


@dataclass(slots=True)
class AssumptionsSection:
    inflation_rate: float = 0.0
    currency: str = "USD"


@dataclass(slots=True)
class OutputSection:
    display_currency: str = "USD"


@dataclass(slots=True)
class DataSourceSection:
    provider: str
    path: str
    price_column: str = "close"
    notes: str = ""


@dataclass(slots=True)
class ScenarioConfig:
    scenario: ScenarioSection
    investment: InvestmentSection
    strategy: StrategySection
    comparisons: list[ComparisonPreset] = field(default_factory=list)
    assumptions: AssumptionsSection = field(default_factory=AssumptionsSection)
    output: OutputSection = field(default_factory=OutputSection)
    data_source: DataSourceSection = field(default_factory=lambda: DataSourceSection(provider="csv", path=""))

    def validate(self) -> None:
        self.investment.validate()
        self.strategy.validate()

    def normalized_dict(self) -> dict[str, Any]:
        return _json_ready(asdict(self))


def _json_ready(value: Any) -> Any:
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, list):
        return [_json_ready(item) for item in value]
    if isinstance(value, dict):
        return {key: _json_ready(item) for key, item in value.items()}
    return value
