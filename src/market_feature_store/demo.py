from __future__ import annotations

import math

import pandas as pd

from market_feature_store.models import REQUIRED_SERIES


def generate_demo_data() -> pd.DataFrame:
    """Create deterministic offline data so the repo runs without network access."""
    monthly_dates = pd.date_range("2018-01-01", "2024-12-01", freq="MS")
    daily_dates = pd.date_range("2018-01-01", "2024-12-31", freq="B")

    rows: list[dict[str, object]] = []

    for i, date in enumerate(monthly_dates):
        rows.extend(
            [
                _row(date, "FEDFUNDS", "Federal Funds Rate", 1.25 + 0.06 * i, "demo", "monthly", "percent"),
                _row(date, "CPIAUCSL", "Consumer Price Index", 248 + 0.75 * i, "demo", "monthly", "index"),
                _row(date, "UNRATE", "Unemployment Rate", max(3.4, 5.6 - 0.02 * i + 0.3 * math.sin(i / 4)), "demo", "monthly", "percent"),
                _row(date, "TB3MS", "3-Month Treasury Bill Rate", 1.0 + 0.05 * i, "demo", "monthly", "percent"),
            ]
        )

    for i, date in enumerate(daily_dates):
        spy = 250 + 0.12 * i + 8 * math.sin(i / 35)
        qqq = 150 + 0.18 * i + 10 * math.sin(i / 28)
        treasury_10y = 2.1 + 0.002 * i + 0.25 * math.sin(i / 45)
        baa = treasury_10y + 1.7 + 0.15 * math.cos(i / 30)
        rows.extend(
            [
                _row(date, "GS10", "10-Year Treasury Yield", treasury_10y, "demo", "daily", "percent"),
                _row(date, "BAA", "Moody's BAA Corporate Bond Yield", baa, "demo", "daily", "percent"),
                _row(date, "SPY_CLOSE", "SPY ETF Close", spy, "demo", "daily", "usd"),
                _row(date, "QQQ_CLOSE", "QQQ ETF Close", qqq, "demo", "daily", "usd"),
            ]
        )

    frame = pd.DataFrame(rows)
    frame["ingested_at"] = pd.Timestamp("2025-01-01T00:00:00Z")
    present = sorted(frame["series_id"].unique().tolist())
    if present != sorted(REQUIRED_SERIES):
        raise ValueError("Demo data does not cover the full required series set.")
    return frame


def _row(
    date: pd.Timestamp,
    series_id: str,
    label: str,
    value: float,
    source: str,
    frequency: str,
    unit: str,
) -> dict[str, object]:
    return {
        "date": date,
        "series_id": series_id,
        "label": label,
        "value": round(value, 6),
        "source": source,
        "frequency": frequency,
        "unit": unit,
    }

