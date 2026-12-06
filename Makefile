# One command rebuilds everything: `make all`
# Uses the virtual environment in .venv (see README for setup).
PY   := .venv/bin/python
DBT  := ../.venv/bin/dbt

.PHONY: all setup data warehouse dbt analysis rfm stats model charts bi test docs clean

all: data warehouse dbt analysis rfm stats model charts bi test

setup:
	uv venv -p 3.12 .venv
	uv pip install -p .venv -r requirements.txt

data:
	$(PY) scripts/download_data.py

warehouse:
	$(PY) scripts/load_raw.py

dbt:
	cd dbt && $(DBT) build --profiles-dir .

analysis:
	$(PY) scripts/run_analysis.py

rfm:
	$(PY) scripts/run_rfm.py

stats:
	$(PY) scripts/run_stats.py

model:
	$(PY) scripts/train_model.py

charts:
	$(PY) scripts/make_charts.py

bi:
	$(PY) scripts/export_bi.py

test:
	.venv/bin/pytest -q

docs:
	cd dbt && $(DBT) docs generate --profiles-dir . && $(DBT) docs serve --profiles-dir .

clean:
	rm -f warehouse/olist.duckdb
	rm -rf dbt/target dbt/logs
