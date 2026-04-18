from __future__ import annotations

from pathlib import Path

import pandas as pd


def load_dashboard_data(base_dir: Path) -> pd.DataFrame:
    parquet_path = base_dir / "data" / "gold" / "macro_market_features.parquet"
    fallback_csv = base_dir / "examples" / "macro_market_features_demo.csv"

    if parquet_path.exists():
        frame = pd.read_parquet(parquet_path)
    elif fallback_csv.exists():
        frame = pd.read_csv(fallback_csv)
    else:
        raise FileNotFoundError(
            "No feature-store output found. Run the demo pipeline first."
        )

    frame["date"] = pd.to_datetime(frame["date"])
    return frame.sort_values("date")

