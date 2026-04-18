from pathlib import Path

from market_feature_store.config import load_config
from market_feature_store.logging_utils import configure_logging
from market_feature_store.paths import CONFIG_DIR, LOG_DIR
from market_feature_store.pipeline import run_pipeline


def test_demo_pipeline_runs_end_to_end() -> None:
    logger = configure_logging(LOG_DIR / "test.log")
    config = load_config(CONFIG_DIR / "default_sources.yml")
    summary = run_pipeline("demo", config, logger)

    assert summary.bronze_rows > 0
    assert summary.silver_rows > 0
    assert summary.gold_rows > 0
    assert Path(summary.gold_csv_path).exists()
    assert Path(summary.warehouse_path).exists()

