from __future__ import annotations

import argparse
import sys

import pandas as pd

from market_feature_store.config import load_config
from market_feature_store.exceptions import PipelineError
from market_feature_store.logging_utils import configure_logging
from market_feature_store.orchestration import run_daily_job
from market_feature_store.paths import (
    BRONZE_PARQUET_PATH,
    CONFIG_DIR,
    GOLD_CSV_PATH,
    LOG_DIR,
    SILVER_PARQUET_PATH,
    ensure_project_directories,
)
from market_feature_store.pipeline import build_gold_features, extract_data, transform_to_silver


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Macro regime feature platform CLI."
    )
    parser.add_argument(
        "--config",
        default=str(CONFIG_DIR / "default_sources.yml"),
        help="Path to the YAML source configuration.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logger verbosity.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    extract = subparsers.add_parser("extract", help="Fetch or generate bronze data.")
    extract.add_argument("--mode", default="demo", choices=["demo", "live"])

    subparsers.add_parser("transform", help="Build silver layer from bronze parquet.")
    subparsers.add_parser("gold", help="Build gold layer from silver parquet.")

    run = subparsers.add_parser("run", help="Run the full pipeline.")
    run.add_argument("--mode", default="demo", choices=["demo", "live"])
    return parser


def main() -> None:
    args = build_parser().parse_args()
    ensure_project_directories()
    logger = configure_logging(LOG_DIR / "pipeline.log", log_level=args.log_level)
    config = load_config(args.config)

    try:
        if args.command == "extract":
            extract_data(args.mode, config, logger)
        elif args.command == "transform":
            bronze = pd.read_parquet(BRONZE_PARQUET_PATH)
            transform_to_silver(bronze, config, logger)
        elif args.command == "gold":
            silver = pd.read_parquet(SILVER_PARQUET_PATH)
            build_gold_features(silver, logger)
        elif args.command == "run":
            summary = run_daily_job(args.mode, config, logger)
            logger.info("Run complete. Gold CSV: %s", GOLD_CSV_PATH)
            logger.info("Summary: %s", summary)
        else:
            raise PipelineError(f"Unknown command: {args.command}")
    except Exception as exc:
        logger.exception("Pipeline command failed.")
        if isinstance(exc, PipelineError):
            raise SystemExit(1) from exc
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()

