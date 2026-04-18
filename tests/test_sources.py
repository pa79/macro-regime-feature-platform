from unittest.mock import Mock

from requests import Session

from market_feature_store.config import FredSeriesConfig, StooqSeriesConfig
from market_feature_store.sources import FredClient, StooqClient


def test_fred_client_parses_series() -> None:
    session = Session()
    session.get = Mock(return_value=_response("DATE,FEDFUNDS\n2024-01-01,5.33\n"))
    client = FredClient(session, "https://example.com/{series_id}")
    frame = client.fetch_series(
        FredSeriesConfig(id="FEDFUNDS", label="Federal Funds Rate", frequency="monthly", unit="percent")
    )
    assert frame.loc[0, "series_id"] == "FEDFUNDS"
    assert float(frame.loc[0, "value"]) == 5.33


def test_stooq_client_parses_close_prices() -> None:
    session = Session()
    session.get = Mock(return_value=_response("Date,Open,High,Low,Close,Volume\n2024-01-02,1,1,1,500.1,10\n"))
    client = StooqClient(session, "https://example.com/{symbol}")
    frame = client.fetch_series(
        StooqSeriesConfig(symbol="spy.us", series_id="SPY_CLOSE", label="SPY", frequency="daily", unit="usd")
    )
    assert frame.loc[0, "series_id"] == "SPY_CLOSE"
    assert float(frame.loc[0, "value"]) == 500.1


def _response(text: str):
    response = Mock()
    response.text = text
    response.raise_for_status = Mock()
    return response

