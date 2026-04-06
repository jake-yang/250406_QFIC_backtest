from __future__ import annotations

import csv
from datetime import date
from pathlib import Path


def load_price_table(*, provider: str, path: str, tickers: list[str]) -> dict[date, dict[str, float]]:
    if provider != "csv":
        raise ValueError("Only csv provider is supported in v1")
    return _load_csv_table(path=path, tickers=tickers)


def _load_csv_table(*, path: str, tickers: list[str]) -> dict[date, dict[str, float]]:
    csv_path = Path(path)
    if not csv_path.exists():
        raise ValueError(f"Price data path does not exist: {path}")

    rows: dict[date, dict[str, float]] = {}
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        required_columns = {"date", "ticker", "close"}
        if not reader.fieldnames or not required_columns.issubset(set(reader.fieldnames)):
            raise ValueError("CSV data must include date,ticker,close columns")

        for row in reader:
            row_ticker = row["ticker"]
            if row_ticker not in tickers:
                continue
            row_date = date.fromisoformat(row["date"])
            rows.setdefault(row_date, {})
            rows[row_date][row_ticker] = float(row["close"])

    if not rows:
        raise ValueError("No ticker data found for requested scenario")

    for row_date, prices in rows.items():
        missing = [ticker for ticker in tickers if ticker not in prices]
        if missing:
            raise ValueError(
                f"Missing ticker data on {row_date.isoformat()}: {', '.join(sorted(missing))}"
            )

    return dict(sorted(rows.items()))
