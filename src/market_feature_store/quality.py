from __future__ import annotations

import pandas as pd

from market_feature_store.exceptions import DataValidationError
from market_feature_store.models import PRICE_SERIES, REQUIRED_COLUMNS


def validate_required_columns(frame: pd.DataFrame) -> None:
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise DataValidationError(f"Missing required columns: {missing}")


def validate_non_empty(frame: pd.DataFrame) -> None:
    if frame.empty:
        raise DataValidationError("Dataset is empty.")


def validate_required_series(frame: pd.DataFrame, required_series: list[str]) -> None:
    available = set(frame["series_id"].dropna().unique())
    missing = sorted(set(required_series) - available)
    if missing:
        raise DataValidationError(f"Missing required series: {missing}")


def validate_no_duplicate_keys(frame: pd.DataFrame) -> None:
    duplicate_mask = frame.duplicated(subset=["date", "series_id"], keep=False)
    if duplicate_mask.any():
        sample = frame.loc[duplicate_mask, ["date", "series_id"]].head(5).to_dict("records")
        raise DataValidationError(f"Duplicate date/series_id keys found: {sample}")


def validate_value_coverage(frame: pd.DataFrame, threshold: float = 0.7) -> None:
    coverage = 1.0 - frame["value"].isna().mean()
    if coverage < threshold:
        raise DataValidationError(
            f"Coverage below threshold. Observed={coverage:.2%}, threshold={threshold:.2%}"
        )


def validate_non_negative_prices(frame: pd.DataFrame) -> None:
    mask = frame["series_id"].isin(PRICE_SERIES) & (frame["value"] <= 0)
    if mask.any():
        bad_rows = frame.loc[mask, ["date", "series_id", "value"]].head(5).to_dict("records")
        raise DataValidationError(f"Non-positive price values found: {bad_rows}")


def run_silver_validations(frame: pd.DataFrame, required_series: list[str]) -> None:
    validate_required_columns(frame)
    validate_non_empty(frame)
    validate_required_series(frame, required_series)
    validate_no_duplicate_keys(frame)
    validate_value_coverage(frame)
    validate_non_negative_prices(frame)

