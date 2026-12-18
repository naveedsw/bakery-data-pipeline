"""Stage 3: load the source CSV files into the DuckDB 'raw' schema.

Raw layer rule: keep the data exactly as it arrived, and only add
tracking columns (when it was loaded, which batch, which file).
"""
import uuid
from datetime import datetime
from pathlib import Path

import duckdb

SOURCE = Path("data/source")
DB_FILE = "warehouse.duckdb"

# one raw table per CSV file
TABLES = {
    "customers": "customers.csv",
    "products": "products.csv",
    "orders": "orders.csv",
    "order_lines": "order_lines.csv",
}

batch_id = str(uuid.uuid4())[:8]
loaded_at = datetime.now().isoformat(timespec="seconds")

con = duckdb.connect(DB_FILE)
con.execute("CREATE SCHEMA IF NOT EXISTS raw")

for table, filename in TABLES.items():
    path = (SOURCE / filename).as_posix()
    # Full reload for now: drop and recreate. Stage 4 makes this incremental.
    con.execute(f"DROP TABLE IF EXISTS raw.{table}")
    con.execute(f"""
        CREATE TABLE raw.{table} AS
        SELECT *,
               TIMESTAMP '{loaded_at}' AS _ingested_at,
               '{batch_id}'            AS _batch_id,
               '{filename}'            AS _source_file
        FROM read_csv_auto('{path}')
    """)
    count = con.execute(f"SELECT COUNT(*) FROM raw.{table}").fetchone()[0]
    print(f"raw.{table}: {count} rows")

con.close()
print("Done. Batch", batch_id, "->", DB_FILE)
