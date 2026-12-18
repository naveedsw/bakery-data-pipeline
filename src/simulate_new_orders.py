"""Pretend the shop got new business: add new orders and change a few old ones.

Run this, then run load_incremental.py to see only the changes get loaded.
"""
import random
from datetime import datetime

import pandas as pd

SRC = "data/source"
now = datetime.now().replace(microsecond=0)

orders = pd.read_csv(f"{SRC}/orders.csv", parse_dates=["created_at", "updated_at"])
lines = pd.read_csv(f"{SRC}/order_lines.csv")
products = pd.read_csv(f"{SRC}/products.csv")

# 1. A few existing paid orders get cancelled (their updated_at changes)
paid_ids = orders.loc[orders["status"] == "paid", "order_id"].tolist()
to_cancel = random.sample(paid_ids, 5)
mask = orders["order_id"].isin(to_cancel)
orders.loc[mask, "status"] = "cancelled"
orders.loc[mask, "updated_at"] = now

# 2. New orders arrive
next_order = int(orders["order_id"].max()) + 1
next_line = int(lines["line_id"].max()) + 1
new_orders, new_lines = [], []
for order_id in range(next_order, next_order + 25):
    total = 0
    for _ in range(random.randint(1, 3)):
        p = products.sample(1).iloc[0]
        qty = random.randint(1, 2)
        total += p["price"] * qty
        new_lines.append({"line_id": next_line, "order_id": order_id,
                          "product_id": int(p["product_id"]), "quantity": qty,
                          "unit_price": float(p["price"])})
        next_line += 1
    new_orders.append({"order_id": order_id,
                       "customer_id": random.randint(1, 200),
                       "created_at": now, "updated_at": now,
                       "status": "paid", "order_total": round(total, 2)})

orders = pd.concat([orders, pd.DataFrame(new_orders)], ignore_index=True)
lines = pd.concat([lines, pd.DataFrame(new_lines)], ignore_index=True)
orders.to_csv(f"{SRC}/orders.csv", index=False)
lines.to_csv(f"{SRC}/order_lines.csv", index=False)

print(f"Added {len(new_orders)} new orders, cancelled {len(to_cancel)} old orders.")
print("Source orders now:", len(orders))
