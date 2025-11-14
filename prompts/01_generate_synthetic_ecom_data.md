# Prompt 01 – Generate Synthetic E-commerce Data (5 files)

You are an expert Python engineer. Create a script called `scripts/generate_data.py` that:

1. Uses the `faker` library plus Python's `random`/`uuid` modules.
2. Produces five CSV files under a `data/` directory:
   - `customers.csv`: id, first_name, last_name, email, city, signup_date.
   - `products.csv`: id, name, category, price, inventory_count.
   - `orders.csv`: id, customer_id, order_date, status, subtotal.
   - `order_items.csv`: id, order_id, product_id, quantity, unit_price.
   - `payments.csv`: id, order_id, payment_method, amount, payment_date.
3. Ensures referential integrity (orders refer to valid customers, etc.).
4. Generates at least 50 customers, 40 products, 120 orders, and realistic quantities.
5. Writes UTF-8 CSV files with headers and deterministic random seed for reproducibility.
6. Prints a short summary (rows per file) when finished.

Make sure the script can be run multiple times and overwrites the existing CSV files.
