from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from qfic_backtest.core.metrics import PerformanceMetrics, calculate_annualized_return, calculate_max_drawdown
from qfic_backtest.core.schedule import ContributionEvent
from qfic_backtest.core.types import PortfolioPoint, SimulationResult


@dataclass(slots=True)
class PriceTable:
    rows: dict[date, dict[str, float]]

    def price_on(self, row_date: date, ticker: str) -> float:
        try:
            return self.rows[row_date][ticker]
        except KeyError as exc:
            raise ValueError(f"Missing price for {ticker} on {row_date.isoformat()}") from exc

    def ordered_dates(self) -> list[date]:
        return sorted(self.rows.keys())


def simulate_strategy(
    *,
    strategy_id: str,
    label: str,
    ticker_weights: dict[str, float],
    schedule: list[ContributionEvent],
    price_table: PriceTable,
    years: int,
) -> SimulationResult:
    holdings = {ticker: 0.0 for ticker in ticker_weights}
    history: list[PortfolioPoint] = []
    total_contributions = 0.0

    dates = price_table.ordered_dates()
    if len(dates) < len(schedule):
        raise ValueError("Not enough price rows to simulate all scheduled contributions")

    for event, row_date in zip(schedule, dates, strict=True):
        total_contributions += event.amount
        for ticker, weight in ticker_weights.items():
            price = price_table.price_on(row_date, ticker)
            shares = (event.amount * weight) / price
            holdings[ticker] += shares

        portfolio_value = sum(
            holdings[ticker] * price_table.price_on(row_date, ticker) for ticker in ticker_weights
        )
        history.append(
            PortfolioPoint(date=row_date, value=portfolio_value, contributions=total_contributions)
        )

    values = [point.value for point in history]
    metrics = PerformanceMetrics(
        ending_value=values[-1] if values else 0.0,
        total_contributions=total_contributions,
        annualized_return=calculate_annualized_return(
            ending_value=values[-1] if values else 0.0,
            total_contributions=total_contributions,
            years=years,
        ),
        max_drawdown=calculate_max_drawdown(values),
    )
    return SimulationResult(
        id=strategy_id,
        label=label,
        ticker_weights=ticker_weights,
        history=history,
        metrics=metrics,
    )
