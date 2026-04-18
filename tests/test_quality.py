import pandas as pd
import pytest

from market_feature_store.exceptions import DataValidationError
from market_feature_store.quality import (
    run_silver_validations,
    validate_no_duplicate_keys,
)


def test_validate_no_duplicate_keys_raises_on_duplicates() -> None:
    frame = pd.DataFrame(
        {
            "date": ["2024-01-01", "2024-01-01"],
            "series_id": ["FEDFUNDS", "FEDFUNDS"],
            "label": ["Federal Funds Rate", "Federal Funds Rate"],
            "value": [5.2, 5.2],
            "source": ["demo", "demo"],
            "frequency": ["monthly", "monthly"],
            "unit": ["percent", "percent"],
        }
    )

    with pytest.raises(DataValidationError):
        validate_no_duplicate_keys(frame)


def test_run_silver_validations_rejects_non_positive_prices() -> None:
    frame = pd.DataFrame(
        {
            "date": ["2024-01-01"] * 8,
            "series_id": ["FEDFUNDS", "CPIAUCSL", "UNRATE", "GS10", "TB3MS", "BAA", "SPY_CLOSE", "QQQ_CLOSE"],
            "label": ["x"] * 8,
            "value": [5.0, 300.0, 4.0, 4.2, 5.1, 6.0, -1.0, 200.0],
            "source": ["demo"] * 8,
            "frequency": ["daily"] * 8,
            "unit": ["unit"] * 8,
        }
    )

    with pytest.raises(DataValidationError):
        run_silver_validations(frame, frame["series_id"].tolist())

