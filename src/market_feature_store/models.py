from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


PipelineMode = Literal["live", "demo"]

REQUIRED_COLUMNS = [
    "date",
    "series_id",
    "label",
    "value",
    "source",
    "frequency",
    "unit",
]

PRICE_SERIES = {"SPY_CLOSE", "QQQ_CLOSE"}
REQUIRED_SERIES = [
    "FEDFUNDS",
    "CPIAUCSL",
    "UNRATE",
    "GS10",
    "TB3MS",
    "BAA",
    "SPY_CLOSE",
    "QQQ_CLOSE",
]


@dataclass(frozen=True)
class PipelineRunSummary:
    mode: PipelineMode
    bronze_rows: int
    silver_rows: int
    gold_rows: int
    warehouse_path: str
    gold_csv_path: str

