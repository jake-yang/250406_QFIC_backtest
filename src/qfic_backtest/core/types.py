from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from qfic_backtest.core.metrics import PerformanceMetrics


@dataclass(frozen=True, slots=True)
class PortfolioPoint:
    date: date
    value: float
    contributions: float


@dataclass(frozen=True, slots=True)
class SimulationResult:
    id: str
    label: str
    ticker_weights: dict[str, float]
    history: list[PortfolioPoint]
    metrics: PerformanceMetrics


@dataclass(frozen=True, slots=True)
class ScenarioResult:
    config_summary: dict
    target: SimulationResult
    comparisons: list[SimulationResult]
