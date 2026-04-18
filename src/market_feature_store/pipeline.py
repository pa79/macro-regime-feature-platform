from __future__ import annotations

import json
import logging

import duckdb
import numpy as np
import pandas as pd

from market_feature_store.config import AppConfig
from market_feature_store.demo import generate_demo_data
from market_feature_store.http import build_session
from market_feature_store.models import PipelineMode, PipelineRunSummary
from market_feature_store.paths import (
    BRONZE_PARQUET_PATH,
    DEMO_GOLD_PREVIEW_PATH,
    GOLD_CSV_PATH,
    GOLD_PARQUET_PATH,
    RUN_SUMMARY_PATH,
    SILVER_PARQUET_PATH,
    SQL_DIR,
    WAREHOUSE_PATH,
    ensure_project_directories,
)
from market_feature_store.quality import run_silver_validations, validate_non_empty
from market_feature_store.sources import FredClient, StooqClient
from market_feature_store.storage import connect_database, persist_table


def extract_data(mode: PipelineMode, config: AppConfig, logger: logging.Logger) -> pd.DataFrame:
    ensure_project_directories()
    logger.info("Starting extraction in %s mode.", mode)

    if mode == "demo":
        extracted = generate_demo_data()
    else:
        session = build_session()
        fred_client = FredClient(session, config.fred_base_url)
        stooq_client = StooqClient(session, config.stooq_base_url)
        frames: list[pd.DataFrame] = []

        for series in config.fred_series:
            logger.info("Fetching FRED series: %s", series.id)
            frames.append(fred_client.fetch_series(series))

        for series in config.stooq_series:
            logger.info("Fetching Stooq symbol: %s", series.symbol)
            frames.append(stooq_client.fetch_series(series))

        extracted = pd.concat(frames, ignore_index=True)
        extracted["ingested_at"] = pd.Timestamp.utcnow()

    validate_non_empty(extracted)
    extracted.to_parquet(BRONZE_PARQUET_PATH, index=False)
    persist_table(extracted, "bronze_market_observations")
    logger.info("Bronze layer written to %s", BRONZE_PARQUET_PATH)
    return extracted


def transform_to_silver(raw_frame: pd.DataFrame, config: AppConfig, logger: logging.Logger) -> pd.DataFrame:
    ensure_project_directories()
    logger.info("Transforming bronze data into silver layer.")
    frame = raw_frame.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    frame = frame.dropna(subset=["date"]).sort_values(["series_id", "date"])
    frame = frame.drop_duplicates(subset=["date", "series_id"], keep="last")

    run_silver_validations(frame, config.required_series)
    frame.to_parquet(SILVER_PARQUET_PATH, index=False)
    persist_table(frame, "silver_market_observations")
    logger.info("Silver layer written to %s", SILVER_PARQUET_PATH)
    return frame


def build_gold_features(silver_frame: pd.DataFrame, logger: logging.Logger) -> pd.DataFrame:
    ensure_project_directories()
    logger.info("Building gold feature layer.")

    connection = connect_database()
    connection.register("silver_market_observations", silver_frame)
    wide_sql = (SQL_DIR / "bronze_to_wide.sql").read_text()
    wide_frame = connection.execute(wide_sql).fetchdf()
    connection.close()

    gold_frame = _feature_engineering(wide_frame)
    gold_frame.to_parquet(GOLD_PARQUET_PATH, index=False)
    gold_frame.to_csv(GOLD_CSV_PATH, index=False)
    persist_table(gold_frame, "gold_macro_market_features")
    logger.info("Gold layer written to %s and %s", GOLD_PARQUET_PATH, GOLD_CSV_PATH)
    return gold_frame


def run_pipeline(mode: PipelineMode, config: AppConfig, logger: logging.Logger) -> PipelineRunSummary:
    bronze = extract_data(mode, config, logger)
    silver = transform_to_silver(bronze, config, logger)
    gold = build_gold_features(silver, logger)

    summary = PipelineRunSummary(
        mode=mode,
        bronze_rows=len(bronze),
        silver_rows=len(silver),
        gold_rows=len(gold),
        warehouse_path=str(WAREHOUSE_PATH),
        gold_csv_path=str(GOLD_CSV_PATH),
    )
    RUN_SUMMARY_PATH.write_text(json.dumps(summary.__dict__, indent=2))
    gold.tail(120).to_csv(DEMO_GOLD_PREVIEW_PATH, index=False)
    logger.info("Run summary written to %s", RUN_SUMMARY_PATH)
    return summary


def _feature_engineering(wide_frame: pd.DataFrame) -> pd.DataFrame:
    frame = wide_frame.copy()
    frame["date"] = pd.to_datetime(frame["date"])
    frame = frame.sort_values("date").set_index("date")
    frame = frame.ffill()

    frame["term_spread"] = frame["treasury_10y"] - frame["treasury_3m"]
    frame["credit_spread"] = frame["baa_yield"] - frame["treasury_10y"]
    frame["cpi_yoy_pct"] = frame["cpi_index"].pct_change(252) * 100
    frame["spy_log_return_1d"] = np.log(frame["spy_close"] / frame["spy_close"].shift(1))
    frame["qqq_log_return_1d"] = np.log(frame["qqq_close"] / frame["qqq_close"].shift(1))
    frame["spy_vol_21d"] = frame["spy_log_return_1d"].rolling(21).std() * np.sqrt(252)
    frame["qqq_vol_21d"] = frame["qqq_log_return_1d"].rolling(21).std() * np.sqrt(252)
    frame["spy_drawdown"] = frame["spy_close"] / frame["spy_close"].cummax() - 1.0
    frame["qqq_drawdown"] = frame["qqq_close"] / frame["qqq_close"].cummax() - 1.0
    frame["macro_regime"] = frame.apply(_classify_regime, axis=1)

    return frame.reset_index()


def _classify_regime(row: pd.Series) -> str:
    inflation = row.get("cpi_yoy_pct")
    unemployment = row.get("unemployment_rate")
    term_spread = row.get("term_spread")

    if pd.notna(inflation) and inflation > 3 and pd.notna(term_spread) and term_spread < 0:
        return "Inflationary Stress"
    if pd.notna(unemployment) and unemployment > 5:
        return "Labor Market Deterioration"
    if pd.notna(inflation) and inflation < 2 and pd.notna(term_spread) and term_spread > 0:
        return "Disinflationary Expansion"
    return "Mixed Regime"

