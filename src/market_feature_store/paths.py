from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT_DIR / "config"
DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
GOLD_DIR = DATA_DIR / "gold"
LOG_DIR = ROOT_DIR / "logs"
SQL_DIR = ROOT_DIR / "sql"
WAREHOUSE_DIR = ROOT_DIR / "warehouse"
EXAMPLES_DIR = ROOT_DIR / "examples"

BRONZE_PARQUET_PATH = RAW_DIR / "market_observations_bronze.parquet"
SILVER_PARQUET_PATH = PROCESSED_DIR / "market_observations_silver.parquet"
GOLD_PARQUET_PATH = GOLD_DIR / "macro_market_features.parquet"
GOLD_CSV_PATH = GOLD_DIR / "macro_market_features.csv"
WAREHOUSE_PATH = WAREHOUSE_DIR / "macro_market_feature_store.duckdb"
RUN_SUMMARY_PATH = EXAMPLES_DIR / "pipeline_run_summary.json"
DEMO_GOLD_PREVIEW_PATH = EXAMPLES_DIR / "macro_market_features_demo.csv"
DEMO_SCREENSHOT_PATH = EXAMPLES_DIR / "dashboard_overview.png"


def ensure_project_directories() -> None:
    for directory in (
        RAW_DIR,
        PROCESSED_DIR,
        GOLD_DIR,
        LOG_DIR,
        WAREHOUSE_DIR,
        EXAMPLES_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)

