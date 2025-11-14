# Prompt 03 – SQL Join Query & Report

Create a Python script named `scripts/run_query.py` that:

1. Opens the `ecommerce.db` database using the helper from `ingest_sqlite.py`.
2. Runs an SQL query that joins customers → orders → order_items → products and aggregates total revenue per customer and per product category.
3. Returns the top 10 customers ordered by revenue plus their total orders and average order value.
4. Prints the results in a readable table (use `textwrap` or manual formatting, no external deps).
5. Also writes the SQL statement to `queries/top_customers.sql` for easy reuse.
6. Exits with a helpful error message if the database or tables are missing.

Sample output columns: `customer`, `city`, `orders`, `items`, `revenue`, `avg_order_value`.
