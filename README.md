# Cursor A-SDLC Exercise

This repository implements the "Develop with Cursor" exercise shown during the Diligent session. It contains:

- human-readable prompts that can be pasted into Cursor/LLMs
- Python scripts that actually perform each requested step
- a sample SQL query that joins multiple tables and prints a report

## Structure

- `prompts/01_generate_synthetic_ecom_data.md` – prompt to create synthetic data files.
- `prompts/02_ingest_into_sqlite.md` – prompt to create a loader that builds/loads `ecommerce.db`.
- `prompts/03_join_query.md` – prompt to build a SQL join/report script.
- `scripts/generate_data.py` – uses Faker to create five CSV files under `data/`.
- `scripts/ingest_sqlite.py` – creates `ecommerce.db` and loads the CSV files.
- `scripts/run_query.py` – executes the multi-table join and prints a small report.

## Quickstart

```bash
python -m venv .venv
. .venv/Scripts/Activate.ps1
pip install -r requirements.txt
python scripts/generate_data.py
python scripts/ingest_sqlite.py
python scripts/run_query.py
```

All scripts run on Python 3.10+. The database file is written to `ecommerce.db` in the project root.
