# Macro Regime Feature Platform

Production-style Python and DuckDB repository for building an analysis-ready macro and market feature store and exposing it through a lightweight dashboard.

This project demonstrates how to move from external data sources to validated features that can support forecasting, risk monitoring, and portfolio analysis.

## Why This Matters

Risk and investment teams do not work directly from raw macro releases and market price files. They need a repeatable pipeline that ingests source data, standardizes it, validates quality, and publishes reusable features for downstream models and dashboards.

This repository focuses on that layer.

## Use Cases

- Risk modeling: term spread, credit spread, volatility, and drawdown features for monitoring portfolio stress
- Portfolio analysis: macro regime views for ETF and multi-asset positioning
- Forecasting: analysis-ready inputs for growth, inflation, and market return models
- Research workflows: clean feature tables for econometric and time-series modeling

## What The System Does

- pulls macro and market data from public APIs
- stores bronze, silver, and gold layers
- applies validation checks on structure, coverage, duplicates, and price integrity
- persists outputs in DuckDB and flat files
- exposes a reproducible CLI workflow
- ships a Streamlit dashboard for analyst consumption
- supports deterministic demo mode when live APIs are unavailable

## Architecture

```text
FRED + Stooq APIs
        |
   extract / normalize
        |
bronze.market_observations
        |
validation + deduplication
        |
silver.market_observations
        |
DuckDB SQL + feature engineering
        |
gold.macro_market_features
        |
 dashboard + downstream modeling
```

## Key Features

- Macro series: policy rate, CPI, unemployment, Treasury rates, corporate yields
- Market series: SPY and QQQ prices
- Derived features: inflation, term spread, credit spread, log returns, rolling volatility, drawdown, regime label

## Repository Layout

```text
macro-regime-feature-platform/
├── apps/macro_regime_dashboard/
├── config/
├── data/
├── examples/
├── scripts/
├── sql/
├── src/market_feature_store/
├── tests/
├── .github/workflows/ci.yml
├── Makefile
├── pyproject.toml
└── requirements.txt
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -e .
pytest
python -m market_feature_store.cli run --mode demo
streamlit run apps/macro_regime_dashboard/app.py
```

## CLI Workflow

```bash
python -m market_feature_store.cli extract --mode live
python -m market_feature_store.cli transform
python -m market_feature_store.cli gold
python -m market_feature_store.cli run --mode demo
```

## Data Model

### Bronze / Silver schema

| Column | Type | Description |
|---|---|---|
| `date` | date | observation date |
| `series_id` | string | canonical series name |
| `label` | string | human-readable series label |
| `value` | float | numeric observation |
| `source` | string | source system |
| `frequency` | string | observation frequency |
| `unit` | string | unit metadata |
| `ingested_at` | timestamp | ingestion timestamp |

### Gold schema

| Column | Description |
|---|---|
| `fed_funds` | policy rate proxy |
| `cpi_yoy_pct` | year-over-year inflation |
| `unemployment_rate` | labor market slack proxy |
| `term_spread` | 10Y minus 3M Treasury spread |
| `credit_spread` | BAA minus 10Y spread |
| `spy_vol_21d`, `qqq_vol_21d` | rolling annualized realized volatility |
| `spy_drawdown`, `qqq_drawdown` | drawdown from trailing peak |
| `macro_regime` | rule-based macro regime label |

## Reliability

The pipeline includes:

- required-column and required-series checks
- duplicate key detection
- null coverage thresholds
- non-positive price validation for ETF series
- logging, exception handling, and CI-backed tests
- demo mode for offline reproducibility

## Dashboard

The Streamlit app exposes:

- inflation trend
- unemployment trend
- rates and yield curve
- ETF trend panel
- rolling volatility
- drawdown
- regime summary cards

## Sample Outputs

- `examples/macro_market_features_demo.csv`
- `examples/pipeline_run_summary.json`
- `examples/dashboard_overview.png`

## Screenshots

![Dashboard overview](examples/dashboard_overview.png)

## Resume-Style Summary

Built a production-style macro and market feature platform using Python, SQL, and DuckDB to ingest public data, generate validated gold-layer features, and power a dashboard for regime monitoring and risk analysis.
