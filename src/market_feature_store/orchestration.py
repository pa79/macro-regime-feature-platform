from __future__ import annotations

import logging

from market_feature_store.config import AppConfig
from market_feature_store.models import PipelineRunSummary, PipelineMode
from market_feature_store.pipeline import run_pipeline


def run_daily_job(mode: PipelineMode, config: AppConfig, logger: logging.Logger) -> PipelineRunSummary:
    """Airflow-style orchestration entrypoint for a daily pipeline run."""
    logger.info("Daily job started.")
    summary = run_pipeline(mode, config, logger)
    logger.info("Daily job completed with %s gold rows.", summary.gold_rows)
    return summary

