from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class FredSeriesConfig:
    id: str
    label: str
    frequency: str
    unit: str


@dataclass(frozen=True)
class StooqSeriesConfig:
    symbol: str
    series_id: str
    label: str
    frequency: str
    unit: str


@dataclass(frozen=True)
class AppConfig:
    fred_base_url: str
    fred_series: list[FredSeriesConfig]
    stooq_base_url: str
    stooq_series: list[StooqSeriesConfig]

    @property
    def required_series(self) -> list[str]:
        return [series.id for series in self.fred_series] + [
            series.series_id for series in self.stooq_series
        ]


def load_config(path: str | Path) -> AppConfig:
    config_path = Path(path)
    raw = yaml.safe_load(config_path.read_text())
    sources = raw["sources"]
    return AppConfig(
        fred_base_url=sources["fred"]["base_url"],
        fred_series=[FredSeriesConfig(**item) for item in sources["fred"]["series"]],
        stooq_base_url=sources["stooq"]["base_url"],
        stooq_series=[StooqSeriesConfig(**item) for item in sources["stooq"]["series"]],
    )

