from __future__ import annotations

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd


def line_chart(frame: pd.DataFrame, y_columns: list[str], title: str) -> go.Figure:
    figure = go.Figure()
    for column in y_columns:
        figure.add_trace(go.Scatter(x=frame["date"], y=frame[column], mode="lines", name=column))
    figure.update_layout(
        title=title,
        template="plotly_white",
        height=360,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return figure


def rates_panel(frame: pd.DataFrame) -> go.Figure:
    figure = make_subplots(specs=[[{"secondary_y": True}]])
    figure.add_trace(
        go.Scatter(x=frame["date"], y=frame["treasury_10y"], name="10Y Treasury"),
        secondary_y=False,
    )
    figure.add_trace(
        go.Scatter(x=frame["date"], y=frame["treasury_3m"], name="3M Treasury"),
        secondary_y=False,
    )
    figure.add_trace(
        go.Scatter(x=frame["date"], y=frame["term_spread"], name="Term Spread"),
        secondary_y=True,
    )
    figure.update_layout(
        title="Rates and Yield Curve",
        template="plotly_white",
        height=360,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return figure

