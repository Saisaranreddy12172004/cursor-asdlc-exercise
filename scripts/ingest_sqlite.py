"""Load synthetic CSV files into an SQLite database."""
from __future__ import annotations

import csv
import sqlite3
from pathlib import Path
from typing import Callable, Iterable

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = ROOT / "ecommerce.db"

TABLE_ORDER = ["customers", "products", "orders", "order_items", "payments"]

SCHEMAS: dict[str, str] = {
    "customers": """
        CREATE TABLE customers (
            id TEXT PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            city TEXT,
            signup_date TEXT
        );
    """,
    "products": """
        CREATE TABLE products (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price REAL NOT NULL,
            inventory_count INTEGER NOT NULL
        );
    """,
    "orders": """
        CREATE TABLE orders (
            id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL REFERENCES customers(id),
            order_date TEXT NOT NULL,
            status TEXT NOT NULL,
            subtotal REAL NOT NULL,
            items INTEGER NOT NULL
        );
    """,
    "order_items": """
        CREATE TABLE order_items (
            id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL REFERENCES orders(id),
            product_id TEXT NOT NULL REFERENCES products(id),
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL
        );
    """,
    "payments": """
        CREATE TABLE payments (
            id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL REFERENCES orders(id),
            payment_method TEXT NOT NULL,
            amount REAL NOT NULL,
            payment_date TEXT
        );
    """,
}

CASTS: dict[str, dict[str, Callable[[str], object]]] = {
    "products": {"price": float, "inventory_count": int},
    "orders": {"subtotal": float, "items": int},
    "order_items": {"quantity": int, "unit_price": float},
    "payments": {"amount": float},
}


def create_connection(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def drop_tables(conn: sqlite3.Connection) -> None:
    with conn:
        for table in reversed(TABLE_ORDER):
            conn.execute(f"DROP TABLE IF EXISTS {table};")


def create_tables(conn: sqlite3.Connection) -> None:
    with conn:
        for table in TABLE_ORDER:
            conn.executescript(SCHEMAS[table])


def cast_row(table: str, row: dict[str, str]) -> dict[str, object]:
    casts = CASTS.get(table, {})
    for column, caster in casts.items():
        value = row.get(column)
        row[column] = caster(value) if value not in (None, "") else None
    return row


def read_csv_rows(table: str) -> list[dict[str, object]]:
    csv_path = DATA_DIR / f"{table}.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing CSV file: {csv_path}")

    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = [cast_row(table, dict(row)) for row in reader]
    return rows


def insert_rows(conn: sqlite3.Connection, table: str, rows: Iterable[dict[str, object]]) -> int:
    rows = list(rows)
    if not rows:
        return 0

    columns = list(rows[0].keys())
    placeholders = ",".join(["?"] * len(columns))
    sql = f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders});"

    values = [[row[col] for col in columns] for row in rows]
    with conn:
        conn.executemany(sql, values)
    return len(rows)


def load_all(conn: sqlite3.Connection) -> None:
    for table in TABLE_ORDER:
        rows = read_csv_rows(table)
        count = insert_rows(conn, table, rows)
        print(f"Loaded {count:4} rows into {table}.")


def main() -> None:
    if not DATA_DIR.exists():
        raise SystemExit("Run scripts/generate_data.py before ingesting into SQLite.")

    conn = create_connection(DB_PATH)
    drop_tables(conn)
    create_tables(conn)
    load_all(conn)
    conn.close()
    print(f"SQLite database ready at {DB_PATH}")


if __name__ == "__main__":
    main()
