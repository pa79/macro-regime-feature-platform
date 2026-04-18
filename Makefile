PYTHON := .venv/bin/python
PIP := .venv/bin/pip

.PHONY: venv install test demo live dashboard clean

venv:
	python3 -m venv .venv

install: venv
	$(PIP) install -r requirements.txt -e .

test:
	$(PYTHON) -m pytest

demo:
	$(PYTHON) -m market_feature_store.cli run --mode demo

live:
	$(PYTHON) -m market_feature_store.cli run --mode live

dashboard:
	$(PYTHON) -m streamlit run apps/macro_regime_dashboard/app.py

clean:
	rm -rf .pytest_cache

