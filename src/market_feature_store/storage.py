from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from market_feature_store.exceptions import StorageError
from market_feature_store.paths import WAREHOUSE_PATH


def connect_database(database_path: Path = WAREHOUSE_PATH) -> duckdb.DuckDBPyConnection:
    return duckdb.connect(database=str(database_path))


def persist_table(
    frame: pd.DataFrame,
    table_name: str,
    database_path: Path = WAREHOUSE_PATH,
) -> None:
    try:
        connection = connect_database(database_path)
        connection.register("frame_view", frame)
        connection.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM frame_view")
        connection.close()
    except Exception as exc:
        raise StorageError(f"Failed to persist table {table_name}") from exc

