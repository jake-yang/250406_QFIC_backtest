from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PerformanceMetrics:
    ending_value: float
    total_contributions: float
    annualized_return: float
    max_drawdown: float


def calculate_max_drawdown(values: list[float]) -> float:
    if not values:
        return 0.0
    peak = values[0]
    max_drawdown = 0.0
    for value in values:
        peak = max(peak, value)
        if peak == 0:
            continue
        drawdown = (value - peak) / peak
        max_drawdown = min(max_drawdown, drawdown)
    return abs(max_drawdown)


def calculate_annualized_return(
    ending_value: float, total_contributions: float, years: int
) -> float:
    if total_contributions <= 0 or years <= 0:
        return 0.0
    ratio = ending_value / total_contributions
    if ratio <= 0:
        return -1.0
    return ratio ** (1 / years) - 1
