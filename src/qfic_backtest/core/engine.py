from __future__ import annotations

from qfic_backtest.config.models import ScenarioConfig
from qfic_backtest.core.schedule import generate_monthly_schedule
from qfic_backtest.core.simulator import PriceTable, simulate_strategy
from qfic_backtest.core.types import ScenarioResult
from qfic_backtest.data.providers import load_price_table
from qfic_backtest.reporting.summary import build_config_summary


def run_scenario(config: ScenarioConfig) -> ScenarioResult:
    tickers = {asset.ticker for asset in config.strategy.assets}
    for comparison in config.comparisons:
        if comparison.enabled:
            tickers.add(comparison.ticker)

    price_table = PriceTable(
        rows=load_price_table(
            provider=config.data_source.provider,
            path=config.data_source.path,
            tickers=sorted(tickers),
        )
    )

    schedule = generate_monthly_schedule(
        start_date=config.investment.start_date,
        years=config.investment.years,
        amount=config.investment.contribution_amount,
    )

    target = simulate_strategy(
        strategy_id=config.strategy.id,
        label=config.strategy.label,
        ticker_weights={asset.ticker: asset.weight for asset in config.strategy.assets},
        schedule=schedule,
        price_table=price_table,
        years=config.investment.years,
    )

    comparisons = []
    for comparison in config.comparisons:
        if not comparison.enabled:
            continue
        comparison_schedule = generate_monthly_schedule(
            start_date=config.investment.start_date,
            years=config.investment.years,
            amount=comparison.monthly_contribution or config.investment.contribution_amount,
        )
        comparisons.append(
            simulate_strategy(
                strategy_id=comparison.id,
                label=comparison.label,
                ticker_weights={comparison.ticker: 1.0},
                schedule=comparison_schedule,
                price_table=price_table,
                years=config.investment.years,
            )
        )

    return ScenarioResult(
        config_summary=build_config_summary(config),
        target=target,
        comparisons=comparisons,
    )
