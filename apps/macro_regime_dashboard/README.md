# Macro Regime Dashboard

Streamlit dashboard built on top of the `macro_market_features` gold layer from the feature store. It is designed for macro researchers, portfolio analysts, and recruiters reviewing an end-to-end project.

## What It Shows

- Inflation trend (`cpi_yoy_pct`)
- Unemployment trend
- Rates and yield curve
- ETF price trend
- Rolling 21-day volatility
- Drawdown
- Rule-based regime summary cards

## Run Locally

```bash
python -m market_feature_store.cli run --mode demo
streamlit run apps/macro_regime_dashboard/app.py
```

## Inputs

The app reads one of these, in order:

1. `data/gold/macro_market_features.parquet`
2. `examples/macro_market_features_demo.csv`

## Deployment

For Streamlit Community Cloud or similar:

- point the app entry to `apps/macro_regime_dashboard/app.py`
- install dependencies from the root `requirements.txt`
- run the demo pipeline during setup if live API access is not available

