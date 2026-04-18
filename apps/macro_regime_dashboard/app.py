from __future__ import annotations

from pathlib import Path

import streamlit as st

from charts import line_chart, rates_panel
from data_access import load_dashboard_data
from definitions import FEATURE_DEFINITIONS


BASE_DIR = Path(__file__).resolve().parents[2]
st.set_page_config(page_title="Macro Regime Dashboard", layout="wide")


def main() -> None:
    st.title("Macro Regime Dashboard")
    st.caption("Feature-store powered monitoring for macro, risk, and quant workflows.")

    frame = load_dashboard_data(BASE_DIR)
    min_date, max_date = frame["date"].min().date(), frame["date"].max().date()
    selected_range = st.sidebar.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    if isinstance(selected_range, tuple) and len(selected_range) == 2:
        start_date, end_date = selected_range
        frame = frame[(frame["date"].dt.date >= start_date) & (frame["date"].dt.date <= end_date)]

    latest = frame.iloc[-1]
    card_columns = st.columns(4)
    card_columns[0].metric("Regime", latest["macro_regime"])
    card_columns[1].metric("Inflation YoY", f"{latest['cpi_yoy_pct']:.2f}%")
    card_columns[2].metric("Unemployment", f"{latest['unemployment_rate']:.2f}%")
    card_columns[3].metric("Term Spread", f"{latest['term_spread']:.2f}")

    left, right = st.columns(2)
    left.plotly_chart(line_chart(frame, ["cpi_yoy_pct"], "Inflation Trend"), use_container_width=True)
    right.plotly_chart(
        line_chart(frame, ["unemployment_rate"], "Unemployment Trend"),
        use_container_width=True,
    )

    left, right = st.columns(2)
    left.plotly_chart(rates_panel(frame), use_container_width=True)
    right.plotly_chart(
        line_chart(frame, ["spy_close", "qqq_close"], "ETF Trend Panel"),
        use_container_width=True,
    )

    left, right = st.columns(2)
    left.plotly_chart(
        line_chart(frame, ["spy_vol_21d", "qqq_vol_21d"], "Rolling Volatility"),
        use_container_width=True,
    )
    right.plotly_chart(
        line_chart(frame, ["spy_drawdown", "qqq_drawdown"], "Drawdown"),
        use_container_width=True,
    )

    st.subheader("Feature Definitions")
    for key, description in FEATURE_DEFINITIONS.items():
        st.markdown(f"- `{key}`: {description}")


if __name__ == "__main__":
    main()

