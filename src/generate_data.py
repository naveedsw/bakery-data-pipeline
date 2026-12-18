import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
from faker import Faker

fake = Faker("en_GB")      # UK-style names and addresses
Faker.seed(42)             # same seed = same data every run
random.seed(42)

OUT = Path("data/source")
OUT.mkdir(parents=True, exist_ok=True)

# 1. Customers
customers = []
for i in range(1, 201):
    customers.append({
        "customer_id": i,
        "name": fake.name(),
        "email": fake.unique.email(),
        "city": fake.city(),
        "country": "United Kingdom",
        "created_at": fake.date_time_between("-2y", "-30d"),
    })
pd.DataFrame(customers).to_csv(OUT / "customers.csv", index=False)

# 2. Products
products = [
    (1, "Birthday Cake", 45.0), (2, "Wedding Cake", 250.0),
    (3, "Cupcake Box (12)", 28.0), (4, "Cheesecake", 38.0),
    (5, "Brownie Box", 22.0), (6, "Custom Photo Cake", 60.0),
]
pd.DataFrame(products, columns=["product_id", "title", "price"]).to_csv(
    OUT / "products.csv", index=False)

# 3. Orders and order lines
orders, lines = [], []
line_id = 1
start = datetime.now() - timedelta(days=180)
for order_id in range(1, 1501):
    created = start + timedelta(minutes=random.randint(0, 180 * 24 * 60))
    status = random.choices(["paid", "cancelled"], weights=[95, 5])[0]
    total = 0
    for _ in range(random.randint(1, 3)):
        pid, title, price = random.choice(products)
        qty = random.randint(1, 2)
        total += price * qty
        lines.append({"line_id": line_id, "order_id": order_id,
                      "product_id": pid, "quantity": qty, "unit_price": price})
        line_id += 1
    orders.append({
        "order_id": order_id,
        "customer_id": random.randint(1, 200),
        "created_at": created,
        "updated_at": created,
        "status": status,
        "order_total": round(total, 2),
    })
pd.DataFrame(orders).to_csv(OUT / "orders.csv", index=False)
pd.DataFrame(lines).to_csv(OUT / "order_lines.csv", index=False)

print("Done. Files in", OUT.resolve())
