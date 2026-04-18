from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from market_feature_store.paths import DEMO_SCREENSHOT_PATH, GOLD_CSV_PATH


def main() -> None:
    frame = pd.read_csv(GOLD_CSV_PATH)
    frame["date"] = pd.to_datetime(frame["date"])
    tail = frame.tail(260)

    plt.style.use("seaborn-v0_8-whitegrid")
    figure, axes = plt.subplots(2, 2, figsize=(12, 8))

    axes[0, 0].plot(tail["date"], tail["cpi_yoy_pct"], color="#b22222")
    axes[0, 0].set_title("Inflation")

    axes[0, 1].plot(tail["date"], tail["term_spread"], color="#1f77b4")
    axes[0, 1].set_title("Term Spread")

    axes[1, 0].plot(tail["date"], tail["spy_close"], color="#2ca02c")
    axes[1, 0].set_title("SPY")

    axes[1, 1].plot(tail["date"], tail["spy_drawdown"], color="#9467bd")
    axes[1, 1].set_title("SPY Drawdown")

    for axis in axes.flat:
        axis.tick_params(axis="x", rotation=30)

    figure.tight_layout()
    Path(DEMO_SCREENSHOT_PATH).parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(DEMO_SCREENSHOT_PATH, dpi=140)


if __name__ == "__main__":
    main()
