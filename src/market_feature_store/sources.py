from __future__ import annotations

from io import StringIO

import pandas as pd
from requests import Session

from market_feature_store.config import FredSeriesConfig, StooqSeriesConfig
from market_feature_store.exceptions import DataFetchError


class FredClient:
    """Client for fetching FRED series from the CSV endpoint."""

    def __init__(self, session: Session, base_url: str) -> None:
        self.session = session
        self.base_url = base_url

    def fetch_series(self, series: FredSeriesConfig) -> pd.DataFrame:
        url = self.base_url.format(series_id=series.id)
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
        except Exception as exc:
            raise DataFetchError(f"Failed to fetch FRED series {series.id}") from exc

        frame = pd.read_csv(StringIO(response.text))
        frame.columns = [column.lower() for column in frame.columns]
        frame = frame.rename(columns={series.id.lower(): "value"})
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
        frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
        frame["series_id"] = series.id
        frame["label"] = series.label
        frame["source"] = "fred"
        frame["frequency"] = series.frequency
        frame["unit"] = series.unit
        return frame[["date", "series_id", "label", "value", "source", "frequency", "unit"]]


class StooqClient:
    """Client for fetching ETF price history from Stooq."""

    def __init__(self, session: Session, base_url: str) -> None:
        self.session = session
        self.base_url = base_url

    def fetch_series(self, series: StooqSeriesConfig) -> pd.DataFrame:
        url = self.base_url.format(symbol=series.symbol)
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
        except Exception as exc:
            raise DataFetchError(f"Failed to fetch Stooq symbol {series.symbol}") from exc

        frame = pd.read_csv(StringIO(response.text))
        frame.columns = [column.lower() for column in frame.columns]
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
        frame["value"] = pd.to_numeric(frame["close"], errors="coerce")
        frame["series_id"] = series.series_id
        frame["label"] = series.label
        frame["source"] = "stooq"
        frame["frequency"] = series.frequency
        frame["unit"] = series.unit
        return frame[["date", "series_id", "label", "value", "source", "frequency", "unit"]]

