# Macro Regime Feature Platform

Production-style Python repository that builds an analysis-ready macro and market feature store and ships a lightweight analyst dashboard on top of the gold layer. The project is designed to signal the ability to build real data pipelines, not just exploratory notebooks.

It covers the full workflow:

- API ingestion from public macro and market data sources
- bronze / silver / gold data modeling
- DuckDB-backed storage and SQL transformations
- validation, logging, and CLI orchestration
- deterministic demo mode for reproducibility
- Streamlit dashboard for analyst consumption
- tests and CI for portfolio-ready engineering hygiene

## Why This Project Matters

Research, risk, and quant teams routinely need a clean macro feature layer before they can build forecasts, monitor regimes, or explain portfolio moves. In practice, the hard part is not a single model. It is the repeatable pipeline that:

- pulls data from multiple external sources
- standardizes inconsistent schemas
- validates quality and coverage
- materializes reusable features for downstream users

This repository demonstrates that workflow with a realistic public-data stack.

## Business Use Cases

- Macro regime monitoring for investment committees
- Risk dashboards for multi-asset or ETF portfolios
- Feature generation for forecasting and signal research
- Analysis-ready datasets for econometric modeling

## Architecture

```text
            +------------------+          +------------------+
            |   FRED API       |          |   Stooq API      |
            +---------+--------+          +---------+--------+
                      |                             |
                      +-------------+---------------+
                                    |
                             Extract / Normalize
                                    |
                          bronze.market_observations
                                    |
                         Validation / Deduplication
                                    |
                          silver.market_observations
                                    |
                       DuckDB SQL + pandas features
                                    |
                           gold.macro_market_features
                                    |
                  +-----------------+------------------+
                  |                                    |
            Export parquet/csv                  Streamlit dashboard
```

## Repository Layout

```text
macro-market-feature-store/
├── .github/workflows/ci.yml
├── apps/
│   └── macro_regime_dashboard/
│       ├── README.md
│       ├── app.py
│       ├── charts.py
│       ├── data_access.py
│       └── definitions.py
├── config/
│   └── default_sources.yml
├── data/
│   ├── gold/
│   ├── processed/
│   └── raw/
├── examples/
│   ├── dashboard_overview.png
│   ├── macro_market_features_demo.csv
│   └── pipeline_run_summary.json
├── logs/
├── scripts/
│   └── generate_demo_assets.py
├── sql/
│   └── bronze_to_wide.sql
├── src/market_feature_store/
│   ├── __init__.py
│   ├── cli.py
│   ├── config.py
│   ├── demo.py
│   ├── exceptions.py
│   ├── http.py
│   ├── logging_utils.py
│   ├── models.py
│   ├── orchestration.py
│   ├── paths.py
│   ├── pipeline.py
│   ├── quality.py
│   ├── sources.py
│   └── storage.py
├── tests/
│   ├── test_dashboard_data.py
│   ├── test_demo_pipeline.py
│   ├── test_quality.py
│   └── test_sources.py
├── .gitignore
├── Makefile
├── pyproject.toml
└── requirements.txt
```

## Data Sources

- FRED CSV endpoint for macro and rate series
- Stooq CSV endpoint for daily ETF prices
- Deterministic local demo generator for offline runs and recruiter reproducibility

Default tracked series:

- `FEDFUNDS`: effective federal funds rate
- `CPIAUCSL`: consumer price index
- `UNRATE`: unemployment rate
- `GS10`: 10-year Treasury yield
- `TB3MS`: 3-month Treasury bill rate
- `BAA`: Moody's BAA corporate bond yield
- `SPY_CLOSE`: SPY close price
- `QQQ_CLOSE`: QQQ close price

## Data Model

### Bronze / Silver schema

| Column | Type | Description |
|---|---|---|
| `date` | date | observation date |
| `series_id` | string | canonical feature-store series identifier |
| `label` | string | human-readable series name |
| `value` | float | numeric observation |
| `source` | string | source system (`fred`, `stooq`, `demo`) |
| `frequency` | string | source cadence |
| `unit` | string | unit metadata |
| `ingested_at` | timestamp | pipeline ingestion timestamp |

### Gold schema

| Column | Description |
|---|---|
| `date` | aligned daily feature timestamp |
| `fed_funds` | policy rate proxy |
| `cpi_index` | CPI level |
| `unemployment_rate` | unemployment rate |
| `treasury_10y` | 10Y Treasury yield |
| `treasury_3m` | 3M Treasury bill yield |
| `baa_yield` | BAA corporate yield |
| `term_spread` | 10Y minus 3M |
| `credit_spread` | BAA minus 10Y |
| `cpi_yoy_pct` | inflation YoY |
| `spy_close`, `qqq_close` | ETF close prices |
| `spy_log_return_1d`, `qqq_log_return_1d` | daily log returns |
| `spy_vol_21d`, `qqq_vol_21d` | rolling realized volatility |
| `spy_drawdown`, `qqq_drawdown` | drawdown from trailing max |
| `macro_regime` | simple rule-based regime classification |

## Pipeline Workflow

```bash
make install
make demo
make dashboard
```

Or run subcommands directly:

```bash
python -m market_feature_store.cli extract --mode live
python -m market_feature_store.cli transform
python -m market_feature_store.cli gold
python -m market_feature_store.cli run --mode demo
python -m streamlit run apps/macro_regime_dashboard/app.py
```

## Reproducibility

The repository supports two modes:

- `live`: fetches current data from external APIs
- `demo`: generates deterministic local data so the full pipeline and dashboard run without network access

That makes the repo stable for recruiters, CI, and portfolio review.

## Validation and Reliability

The pipeline enforces:

- required-column checks
- required-series coverage
- duplicate key detection on `date + series_id`
- null coverage thresholds
- non-negative price checks for ETF series
- row-count and artifact manifest logging

Errors are raised with explicit pipeline-stage context and written to a rotating log file.

## Dashboard

The Streamlit app in `apps/macro_regime_dashboard` reads the gold layer and exposes:

- inflation trend
- unemployment trend
- rates and yield curve
- ETF trend panel
- rolling volatility
- drawdown
- regime summary cards

See [apps/macro_regime_dashboard/README.md](apps/macro_regime_dashboard/README.md).

## Sample Outputs

Committed demo artifacts are included for portfolio review:

- [examples/macro_market_features_demo.csv](examples/macro_market_features_demo.csv)
- [examples/pipeline_run_summary.json](examples/pipeline_run_summary.json)
- [examples/dashboard_overview.png](examples/dashboard_overview.png)

## Screenshots

![Dashboard overview](examples/dashboard_overview.png)

## Local Development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -e .
pytest
python -m market_feature_store.cli run --mode demo
streamlit run apps/macro_regime_dashboard/app.py
```

## CI

GitHub Actions runs tests on every push and pull request. The workflow installs dependencies and executes `pytest`.

## Resume-Style Project Bullets

- Built a Python and DuckDB macro-market feature store that ingests public API data, validates quality, and materializes analysis-ready gold features for risk and quant workflows.
- Designed a reproducible bronze/silver/gold pipeline with CLI orchestration, deterministic demo mode, automated tests, and CI for portfolio-grade reliability.
- Shipped a Streamlit dashboard on top of the feature store to monitor inflation, labor, rates, ETF performance, rolling volatility, drawdown, and regime state.

## Suggested GitHub Name and Description

Recommended repo name:

- `macro-regime-feature-platform`

Recommended GitHub description:

- `Production-style Python + DuckDB pipeline for macro and market feature engineering with a Streamlit regime dashboard.`

