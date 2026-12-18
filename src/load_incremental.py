"""Stage 4: incremental (watermark) load for orders and order_lines.

1. Read the watermark: the newest updated_at we have already loaded.
2. Pick only source rows with updated_at > watermark.
3. Replace those orders in raw (delete old version, insert new version).
4. Move the watermark forward - only if everything above succeeded.
"""
import uuid
from datetime import datetime
from pathlib import Path

import duckdb

SOURCE = Path("data/source")
con = duckdb.connect("warehouse.duckdb")

con.execute("""
    CREATE TABLE IF NOT EXISTS raw.watermark (
        table_name  VARCHAR PRIMARY KEY,
        last_value  TIMESTAMP,
        last_run_at TIMESTAMP
    )
""")

# first run: start from the newest order we already have
row = con.execute(
    "SELECT last_value FROM raw.watermark WHERE table_name = 'orders'").fetchone()
if row is None:
    start = con.execute("SELECT MAX(updated_at) FROM raw.orders").fetchone()[0]
    con.execute(
        "INSERT INTO raw.watermark VALUES ('orders', ?, now())", [start])
    watermark = start
else:
    watermark = row[0]
print("Watermark before:", watermark)

batch_id = str(uuid.uuid4())[:8]
loaded_at = datetime.now().isoformat(timespec="seconds")
orders_csv = (SOURCE / "orders.csv").as_posix()
lines_csv = (SOURCE / "order_lines.csv").as_posix()

con.execute("BEGIN TRANSACTION")
try:
    # 1. what changed since the watermark?
    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE changed AS
        SELECT * FROM read_csv_auto('{orders_csv}')
        WHERE updated_at > TIMESTAMP '{watermark}'
    """)
    n = con.execute("SELECT COUNT(*) FROM changed").fetchone()[0]

    if n == 0:
        print("Nothing new. Nothing to load.")
    else:
        # 2. upsert orders: remove old versions, insert new versions
        con.execute(
            "DELETE FROM raw.orders WHERE order_id IN (SELECT order_id FROM changed)")
        con.execute(f"""
            INSERT INTO raw.orders
            SELECT *, TIMESTAMP '{loaded_at}', '{batch_id}', 'orders.csv' FROM changed
        """)
        # 3. lines for those orders: replace them too
        con.execute(
            "DELETE FROM raw.order_lines WHERE order_id IN (SELECT order_id FROM changed)")
        con.execute(f"""
            INSERT INTO raw.order_lines
            SELECT l.*, TIMESTAMP '{loaded_at}', '{batch_id}', 'order_lines.csv'
            FROM read_csv_auto('{lines_csv}') l
            WHERE l.order_id IN (SELECT order_id FROM changed)
        """)
        # 4. move the watermark forward
        con.execute("""
            UPDATE raw.watermark
            SET last_value = (SELECT MAX(updated_at) FROM changed), last_run_at = now()
            WHERE table_name = 'orders'
        """)
        print(f"Loaded {n} changed/new orders (batch {batch_id}).")
    con.execute("COMMIT")
except Exception:
    con.execute("ROLLBACK")   # watermark not moved, so the next run retries
    raise

print("Watermark after:",
      con.execute("SELECT last_value FROM raw.watermark WHERE table_name='orders'").fetchone()[0])
print("raw.orders:", con.execute(
    "SELECT COUNT(*) FROM raw.orders").fetchone()[0], "rows")
print("raw.order_lines:", con.execute(
    "SELECT COUNT(*) FROM raw.order_lines").fetchone()[0], "rows")
con.close()
