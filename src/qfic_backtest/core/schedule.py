from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True, slots=True)
class ContributionEvent:
    scheduled_date: date
    amount: float


def generate_monthly_schedule(start_date: date, years: int, amount: float) -> list[ContributionEvent]:
    total_periods = years * 12
    current_year = start_date.year
    current_month = start_date.month
    day = start_date.day
    events: list[ContributionEvent] = []

    for period in range(total_periods):
        month = current_month + period
        year = current_year + (month - 1) // 12
        normalized_month = ((month - 1) % 12) + 1
        normalized_day = min(day, monthrange(year, normalized_month)[1])
        events.append(
            ContributionEvent(
                scheduled_date=date(year, normalized_month, normalized_day),
                amount=amount,
            )
        )
    return events
