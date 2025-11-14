"""Run analytical SQL queries against ecommerce.db."""
from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

from ingest_sqlite import DB_PATH, create_connection

ROOT = Path(__file__).resolve().parents[1]
QUERY_PATH = ROOT / "queries" / "top_customers.sql"

QUERY_TOP_CUSTOMERS = """
WITH order_totals AS (
    SELECT
        o.id AS order_id,
        o.customer_id,
        o.status,
        SUM(oi.quantity * oi.unit_price) AS revenue,
        SUM(oi.quantity) AS items
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.id
    GROUP BY o.id
)
SELECT
    c.id AS customer_id,
    c.first_name || ' ' || c.last_name AS customer,
    c.city,
    COUNT(DISTINCT o.id) AS orders,
    SUM(t.items) AS items,
    ROUND(SUM(t.revenue), 2) AS revenue,
    ROUND(SUM(t.revenue) / NULLIF(COUNT(DISTINCT o.id), 0), 2) AS avg_order_value,
    (
        SELECT pc.category
        FROM (
            SELECT p.category, SUM(oi2.quantity * oi2.unit_price) AS cat_revenue
            FROM order_items oi2
            JOIN orders o2 ON o2.id = oi2.order_id
            JOIN products p ON p.id = oi2.product_id
            WHERE o2.customer_id = c.id AND o2.status NOT IN ('cancelled', 'refunded')
            GROUP BY p.category
            ORDER BY cat_revenue DESC
            LIMIT 1
        ) AS pc
    ) AS top_category
FROM customers c
JOIN orders o ON o.customer_id = c.id
JOIN order_totals t ON t.order_id = o.id
WHERE o.status NOT IN ('cancelled', 'refunded')
GROUP BY c.id
ORDER BY revenue DESC
LIMIT 10;
"""

QUERY_CATEGORY_REVENUE = """
SELECT
    p.category,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN products p ON p.id = oi.product_id
WHERE o.status NOT IN ('cancelled', 'refunded')
GROUP BY p.category
ORDER BY revenue DESC;
"""


def write_query_file(path: Path, sql: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(sql.strip() + "\n", encoding="utf-8")


def format_table(headers: list[str], rows: Iterable[Sequence[str]]) -> str:
    string_rows = [[str(value) for value in row] for row in rows]
    header_row = [str(h) for h in headers]
    width_calc_rows = [header_row] + string_rows if string_rows else [header_row]
    widths = [
        max(len(row[i]) for row in width_calc_rows)
        for i in range(len(header_row))
    ]

    def format_row(row_values: Sequence[str]) -> str:
        return " | ".join(value.ljust(width) for value, width in zip(row_values, widths))

    line = "-+-".join("-" * width for width in widths)
    output = [format_row(header_row), line]
    output.extend(format_row(row) for row in string_rows)
    return "\n".join(output)


def fetch(conn, sql: str) -> tuple[list[str], list[tuple[object, ...]]]:
    cursor = conn.execute(sql)
    rows = cursor.fetchall()
    headers = [col[0] for col in cursor.description]
    return headers, [tuple(row) for row in rows]


def main() -> None:
    if not DB_PATH.exists():
        raise SystemExit("Database not found. Run scripts/ingest_sqlite.py first.")

    write_query_file(QUERY_PATH, QUERY_TOP_CUSTOMERS)

    conn = create_connection(DB_PATH)

    headers, rows = fetch(conn, QUERY_TOP_CUSTOMERS)
    formatted_top = [
        (
            row[0],
            row[1],
            row[2],
            str(row[3]),
            str(row[4]),
            f"{row[5]:,.2f}",
            f"{row[6]:,.2f}",
            row[7] or "-",
        )
        for row in rows
    ]
    print("Top customers by revenue")
    print(format_table(headers, formatted_top))

    headers, rows = fetch(conn, QUERY_CATEGORY_REVENUE)
    formatted_categories = [
        (
            row[0],
            f"{row[1]:,.2f}",
        )
        for row in rows
    ]
    print("\nRevenue by product category")
    print(format_table(headers, formatted_categories))

    conn.close()


if __name__ == "__main__":
    main()
