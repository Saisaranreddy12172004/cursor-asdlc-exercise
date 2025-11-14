# Prompt 02 – Ingest CSV Files into SQLite

Create a Python script named `scripts/ingest_sqlite.py` that:

1. Uses only stdlib modules (`sqlite3`, `csv`, `pathlib`).
2. Reads the five CSV files under `data/` generated earlier.
3. Creates/overwrites an `ecommerce.db` SQLite database at the project root.
4. Builds tables: customers, products, orders, order_items, payments with appropriate column types and primary/foreign keys.
5. Loads the CSV rows into their respective tables. Use transactions and truncate/replace existing rows.
6. Validates row counts vs. CSV files and prints a short success message per table.
7. Can be re-run safely (drops tables if they already exist before recreating them).

Also include a helper function `create_connection(db_path: Path) -> sqlite3.Connection` for reuse.
