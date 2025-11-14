"""Generate synthetic e-commerce CSV datasets."""
from __future__ import annotations

import csv
import random
import uuid
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from faker import Faker

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SEED = 1337

faker = Faker()
Faker.seed(SEED)
rng = random.Random(SEED)


@dataclass
class Product:
    id: str
    name: str
    category: str
    price: float
    inventory_count: int


@dataclass
class Customer:
    id: str
    first_name: str
    last_name: str
    email: str
    city: str
    signup_date: date


def write_csv(path: Path, headers: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def build_customers(count: int = 75) -> list[Customer]:
    customers: list[Customer] = []
    for idx in range(1, count + 1):
        first = faker.first_name()
        last = faker.last_name()
        email = f"{first.lower()}.{last.lower()}@{faker.free_email_domain()}"
        signup_date = faker.date_between(start_date="-3y", end_date="-30d")
        customers.append(
            Customer(
                id=f"C{idx:04d}",
                first_name=first,
                last_name=last,
                email=email,
                city=faker.city(),
                signup_date=signup_date,
            )
        )
    return customers


def build_products(count: int = 60) -> list[Product]:
    categories = [
        "Electronics",
        "Home",
        "Fashion",
        "Groceries",
        "Sports",
        "Books",
        "Beauty",
    ]
    products: list[Product] = []
    for idx in range(1, count + 1):
        category = rng.choice(categories)
        name = f"{category} Item {idx:03d}"
        price = round(rng.uniform(5.0, 750.0), 2)
        inventory = rng.randint(10, 1000)
        products.append(
            Product(
                id=f"P{idx:04d}",
                name=name,
                category=category,
                price=price,
                inventory_count=inventory,
            )
        )
    return products


def build_orders(
    customers: list[Customer],
    products: list[Product],
    order_count: int = 180,
) -> tuple[list[dict[str, object]], list[dict[str, object]], list[dict[str, object]]]:
    orders: list[dict[str, object]] = []
    order_items: list[dict[str, object]] = []
    payments: list[dict[str, object]] = []

    statuses = ["processing", "fulfilled", "shipped", "cancelled", "refunded"]
    payment_methods = ["card", "upi", "netbanking", "wallet", "cod"]

    for order_idx in range(1, order_count + 1):
        customer = rng.choice(customers)
        order_date = faker.date_between(start_date=customer.signup_date, end_date="today")
        status = rng.choices(statuses, weights=[40, 30, 20, 5, 5], k=1)[0]

        order_id = f"O{order_idx:05d}"
        line_count = rng.randint(1, 4)
        subtotal = 0.0
        total_items = 0

        for _ in range(line_count):
            product = rng.choice(products)
            quantity = rng.randint(1, 4)
            line_price = round(product.price * quantity, 2)
            subtotal = round(subtotal + line_price, 2)
            total_items += quantity
            order_items.append(
                {
                    "id": str(uuid.uuid4()),
                    "order_id": order_id,
                    "product_id": product.id,
                    "quantity": quantity,
                    "unit_price": product.price,
                }
            )

        if status == "cancelled":
            amount = 0.0
        else:
            amount = subtotal

        payment_date = order_date
        if amount > 0 and rng.random() < 0.6:
            payment_date = faker.date_between_dates(
                date_start=order_date,
                date_end=order_date + timedelta(days=3),
            )

        payments.append(
            {
                "id": str(uuid.uuid4()),
                "order_id": order_id,
                "payment_method": rng.choice(payment_methods),
                "amount": amount,
                "payment_date": payment_date,
            }
        )

        orders.append(
            {
                "id": order_id,
                "customer_id": customer.id,
                "order_date": order_date,
                "status": status,
                "subtotal": subtotal,
                "items": total_items,
            }
        )

    return orders, order_items, payments


def dataset_summary(label: str, rows: list[dict[str, object]]) -> str:
    return f"{label}: {len(rows):>4} rows"


def main() -> None:
    customers = build_customers()
    products = build_products()
    orders, order_items, payments = build_orders(customers, products)

    datasets = {
        "customers": (
            ["id", "first_name", "last_name", "email", "city", "signup_date"],
            [
                {
                    **customer.__dict__,
                    "signup_date": customer.signup_date.isoformat(),
                }
                for customer in customers
            ],
        ),
        "products": (
            ["id", "name", "category", "price", "inventory_count"],
            [product.__dict__ for product in products],
        ),
        "orders": (
            ["id", "customer_id", "order_date", "status", "subtotal", "items"],
            orders,
        ),
        "order_items": (
            ["id", "order_id", "product_id", "quantity", "unit_price"],
            order_items,
        ),
        "payments": (
            ["id", "order_id", "payment_method", "amount", "payment_date"],
            payments,
        ),
    }

    for name, (headers, rows) in datasets.items():
        write_csv(DATA_DIR / f"{name}.csv", headers, rows)

    print("Synthetic e-commerce data generated:")
    for name, (_, rows) in datasets.items():
        print(" -", dataset_summary(name, rows))


if __name__ == "__main__":
    main()
