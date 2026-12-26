# Data Observability & Pipeline Reliability Platform

Project 4 of 10 data projects. Synthetic daily batches checked for freshness, null rate, duplicate keys, schema drift, and row-count anomalies vs a 7-day baseline, with injected incidents the checks must catch. Outputs: `output/check_results.csv`, `output/dashboard.html`, SQLite `output/observability.db`. Run: `python3 src/pipeline.py` · Tests: `pytest -q`
